"""Link a completed simulator journal to the checked-in AADL callback traces."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
AADL = ROOT / "models/aadl"


def model_digest(traces):
    """Fingerprint the source models and transition links, independent of checkout path and CRLF."""
    digest = hashlib.sha256()
    sources = {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8")
               for p in (ROOT / "models").rglob("*") if p.suffix in {".rac", ".rct", ".aadl"}}
    sources["models/aadl/model.aadl.json"] = (AADL / "model.aadl.json").read_text(encoding="utf-8")
    for name, text in sorted({**sources, **traces}.items()):
        digest.update(f"{name}\0{text}\0".encode())
    return digest.hexdigest()


def callback_paths(trace):
    """Index complete dispatch-to-idle paths by trigger and ordered publications."""
    paths = {}
    initial = trace["initial"]

    def follow(state, trigger, events, path):
        if path and state == initial:
            key = (trigger, events)
            if key in paths:
                raise ValueError(f"Indistinguishable callback paths: {paths[key]} and {path}")
            paths[key] = path
            return
        for name, edge in trace["elements"].items():
            if edge["from"] != state:
                continue
            if name in path:
                raise ValueError(f"Cycle within a callback at {name}")
            for topic in edge.get("triggers", [trigger]):
                follow(edge["to"], topic, events + tuple(edge.get("publications", [])), path + [name])

    follow(initial, None, (), [])
    if {t for path in paths.values() for t in path} != trace["elements"].keys():
        raise ValueError(f"Unreachable transitions in {trace['package']}")
    return paths


def event_routes(process, roles):
    """Resolve rpclpy publishers and subscribers from the AADL connections."""
    routes = {}
    for edge in process["connections"]:
        source, target = edge["source"], edge["destination"]
        if edge["kind"] != "port" or "knowledge" in (source["component"], target["component"]):
            continue
        if target["feature"] != source["feature"]:
            raise ValueError(f"Different topics on {edge['name']}")
        sender = roles[source["component"]] if source["component"] else None
        receivers = routes.setdefault((sender, source["feature"]), set())
        if target["component"]:
            receivers.add(roles[target["component"]])
    return routes


def check_redelivery(records, original, replay):
    """Prove that the second delivery read the first swap's acknowledgement and did no work."""
    first = [records[n - 1]["payload"] for n in original["lines"]]
    second = [records[n - 1]["payload"] for n in replay["lines"]]
    if (original["outcome"] != "Executed/Applied" or replay["outcome"] != "Executed/NotApplied"
            or first[0]["step"] != second[0]["step"]):
        raise ValueError("Expected the same validation after a successful swap")
    if [p.get("step", {}).get("$tag") for p in second] != ["Start", "Read", "Read", "Read", "End"]:
        raise ValueError("Unexpected activity on validation redelivery")
    reads = {p["step"]["payload"]["key"]: p["knowledge"]["payload"] for p in second[1:-1]}
    verdict = next(p["knowledge"]["payload"] for p in first
                   if p.get("step", {}).get("$tag") == "Read" and p["step"]["payload"]["key"] == "LegitResult")
    applied = first[-1]["step"]["payload"]["outcome"]["payload"]["payload"]
    command, = [p["version"] for p in first if p.get("version", {}).get("ref") == applied["effect"]]
    acknowledgement = command["value"]["payload"]
    attempt = first[0]["step"]["payload"]["trigger"]["payload"]["message"]["attempt_id"]
    if (reads != {"LegitResult": verdict, "CandidateModel": applied["plan"], "ActionCommand": applied["effect"]}
            or not acknowledgement["effect_acknowledged"] or not acknowledgement["attempt_id"]
            or attempt != {"$tag": "Some", "payload": acknowledgement["attempt_id"]}):
        raise ValueError("Redelivery did not read the acknowledged attempt")


def trace_records(records, epoch, *, redelivery=None):
    """Match interleaved activations by identity, never by adjacency or wall time."""
    packages = {p["name"]: p for p in json.loads((AADL / "model.aadl.json").read_text())["packages"]}
    paths, features, callbacks, traces, roles = {}, {}, {}, {}, {}
    fields = {name: {f["name"] for f in record["data_fields"]}
              for name, record in packages["messages"]["public_types"].items() if record["data_fields"]}
    for file in sorted(AADL.glob("*.trace.json")):
        trace = json.loads(file.read_text())
        classifier = trace["package"]
        callback, = {edge["callback"] for edge in trace["elements"].values()}
        role = callback.split(".")[0]
        roles[trace["instance"]] = role
        callbacks[role] = callback
        traces[role] = file.relative_to(ROOT).as_posix()
        paths[role] = callback_paths(trace)
        features[role] = packages[classifier]["public_types"][classifier]["features"]

    coverage = Counter({t: 0 for choices in paths.values() for path in choices.values() for t in path})
    pending, activations, setup = {}, {}, {}
    original = replay = None
    routes = event_routes(packages["Adaptation"]["public_implementations"]["Adaptation.impl"], roles)

    for line, record in enumerate(records, 1):
        payload = record["payload"]
        if record["$tag"] == "Knowledge":
            version = payload["version"]
            key = version["ref"]["key"]
            value = version["value"]
            if value["$tag"] != key or fields.get(key) != value["payload"].keys():
                raise ValueError(f"Line {line}: Knowledge record differs from messages::{key}")
            writer = version["written_by"]
            owner = writer["payload"]
            if owner["run_id"] != epoch or version["ref"]["store_epoch"] != epoch:
                raise ValueError(f"Line {line}: foreign Knowledge version")
            if writer["$tag"] == "Node":
                role = owner["name"]
                setup.setdefault(role, []).append(line)
            elif writer["$tag"] == "Activation":
                activation = activations[owner["activation_id"]]
                role = activation["role"]
                activation["lines"].append(line)
            else:
                raise ValueError(f"Line {line}: unknown Knowledge writer")
            access = "write_" + key
            if access not in features[role]:
                raise ValueError(f"Line {line}: undeclared {role}.{access}")
            continue

        if record["$tag"] != "Phase":
            raise ValueError(f"Line {line}: incomplete activation")
        actor, step = payload["activation"], payload["step"]
        role, aid = actor["role"], actor["activation_id"]
        kind, data = step["$tag"], step["payload"]
        if actor["run_id"] != epoch or role not in paths:
            raise ValueError(f"Line {line}: unknown activation owner")
        if kind == "Start":
            cause = actor["caused_by"]
            if cause["$tag"] == "Some":
                emission = cause["payload"]
                key = (emission["activation_id"], emission["ordinal"], role)
                if key in pending:
                    topic = pending.pop(key)
                    if emission == redelivery:
                        original = aid
                elif (emission == redelivery and original and not replay
                      and activations[original]["role"] == role
                      and activations[original].get("outcome") == "Executed/Applied"):
                    topic = activations[original]["trigger"]
                    replay = aid
                else:
                    raise ValueError(f"Line {line}: missing or duplicate cause for {role}")
            elif cause["$tag"] == "None":
                topic, = [name for (sender, name), targets in routes.items() if not sender and role in targets]
            else:
                raise ValueError(f"Line {line}: unknown cause")
            if aid in activations or data["trigger"]["$tag"] != topic.title().replace("_", ""):
                raise ValueError(f"Line {line}: unexpected dispatch for {role} on {topic}")
            activations[aid] = {"role": role, "callback": callbacks[role], "trigger": topic,
                                "lines": [], "publications": [], "services": []}
        activation = activations.get(aid)
        if not activation or role != activation["role"] or "transitions" in activation:
            raise ValueError(f"Line {line}: step outside {role} activation")
        activation["lines"].append(line)
        if kind in ("Read", "Write"):
            access = kind.lower() + "_" + data["key"]
            if access not in features[role]:
                raise ValueError(f"Line {line}: undeclared {role}.{access}")
        elif kind == "ServiceStarted":
            activation["services"].append(data["service"])
        elif kind == "Event":
            topic = data["name"]
            activation["publications"].append(topic)
            ordinal = len(activation["publications"])
            if data["emission"] != {"activation_id": aid, "ordinal": ordinal}:
                raise ValueError(f"Line {line}: invalid emission identity")
            if (role, topic) not in routes:
                raise ValueError(f"Line {line}: unconnected publication {role}.{topic}")
            for target in routes[role, topic]:
                pending[aid, ordinal, target] = topic
        elif kind == "End":
            key = activation["trigger"], tuple(activation["publications"])
            if key not in paths[role]:
                raise ValueError(f"Line {line}: no {role} path for {key}")
            activation["transitions"] = paths[role][key]
            outcome = data["outcome"]
            tags = []
            while isinstance(outcome, dict) and "$tag" in outcome:
                tags.append(outcome["$tag"])
                outcome = outcome.get("payload")
            activation["outcome"] = "/".join(tags)
            coverage.update(activation["transitions"])
        elif kind not in ("Start", "ServiceCompleted"):
            raise ValueError(f"Line {line}: unknown phase {kind}")
    if pending or not activations or any("transitions" not in a for a in activations.values()):
        raise ValueError("Incomplete callback trace or undelivered internal publication")
    if redelivery is not None:
        if not replay:
            raise ValueError("Missing validation redelivery")
        check_redelivery(records, activations[original], activations[replay])
        activations[replay]["redelivery_of"] = original
    return {"traces": traces, "coverage": dict(coverage), "setup_lines": setup, "activations": activations}


def trace_trial(path):
    trial = json.loads(path.read_text())
    fingerprint = model_digest({p.name: p.read_text(encoding="utf-8") for p in AADL.glob("*.trace.json")})
    if trial.get("model_sha256") != fingerprint:
        raise ValueError("Missing or different model fingerprint. Use the models from this trial.")
    journal = path.with_name(trial["journal_file"]).read_bytes()
    if hashlib.sha256(journal).hexdigest() != trial["sha256"]:
        raise ValueError("Journal checksum mismatch")
    records = [json.loads(line) for line in journal.splitlines()]
    if len(records) != trial["record_count"]:
        raise ValueError("Journal record count mismatch")
    scenario = trial["scenario"]
    redelivery = scenario["redelivery"] if scenario.get("name") == "redelivery" else None
    return {"trial": path.name, "sha256": trial["sha256"], "model_sha256": fingerprint,
            **trace_records(records, trial["epoch"], redelivery=redelivery)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trial", type=Path)
    args = parser.parse_args()
    report = trace_trial(args.trial)
    output = args.trial.with_suffix("").with_suffix(".trace.json")
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    missed = [name for name, hits in report["coverage"].items() if not hits]
    print(f"{output}: {len(report['activations'])} activations. Unobserved transitions: {missed}")
