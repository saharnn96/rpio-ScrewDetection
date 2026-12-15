"""The observed MAPLE-K loop on the classic reference journal (rpio_observation).

One real simulation trial (the sensor, the five nodes and the simulated
managed system) feeds many checks of the journal it dumps: record shapes,
external version references, the journal vocabulary, the application values against
``Realization/ManagingSystem/observation_schema.json``, and agreement between the memory
and the Redis deployment. A real Redis server is used when
``SD_TEST_REDIS=host:port`` names one; those tests are skipped, saying so,
otherwise.

Run: python -m pytest tests/test_observation_trials.py
"""
import collections
import copy
import json
import math
import os
import pathlib
import re
import sys
import tempfile
import types
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from Realization.ManagedSystem.Nodes.ScrewDetectionCore.services import CoreServer
from docs.tools.simulator_coverage import run_case
from docs.tools.trace_journal import trace_records, trace_trial
from Realization.ManagingSystem.Messages import messages as m  # noqa: E402
from Realization.ManagingSystem.observation_trial import (  # noqa: E402
    ObservedTrial, TrialFailed, TrialRecord, driver_config, fresh_namespace, ordered_records, trial_config)
from rpio_observation import dump  # noqa: E402
from Resources import simulation  # noqa: E402
from Resources.config import load_config

SCHEMA = json.loads((ROOT / "src" / "Realization" / "ManagingSystem" / "observation_schema.json").read_text())
KNOWLEDGE = {cls.name: cls for cls in vars(m).values()
             if isinstance(cls, type) and hasattr(cls, "name")}
REDIS = os.environ.get("SD_TEST_REDIS")


def fits(value, declared):
    """Whether a JSON value has the DSRV type ``declared`` of the schema."""
    declared = declared.strip()
    if declared == "Any":
        return True
    if declared.startswith("Option<"):
        return value is None or fits(value, declared[7:-1])
    if declared.startswith("List<"):
        return isinstance(value, list) and all(fits(v, declared[5:-1]) for v in value)
    kinds = {"Str": str, "Bool": bool, "Int": int, "Float": (int, float)}
    if declared in ("Int", "Float") and isinstance(value, bool):
        return False
    return isinstance(value, kinds[declared])


def load(path):
    return [json.loads(line) for line in pathlib.Path(path).read_text().splitlines()]


def resolved_values(record):
    """Every inline Resolved of a record (Knowledge, Write, Read, evidence, outcome)."""
    found = []

    def walk(node):
        if isinstance(node, dict):
            if set(node) >= {"ref", "value", "written_by"}:
                found.append(node)
            for child in node.values():
                walk(child)
        elif isinstance(node, list):
            for child in node:
                walk(child)
    walk(record["payload"])
    return found


def step(record):
    return record["payload"]["step"] if record["$tag"] == "Phase" else None


def shape(records):
    """The deployment-independent sequence of what was journalled."""
    out = []
    for r in records:
        s = step(r)
        if s is None:
            out.append(("Knowledge", r["payload"]["version"]["ref"]["key"]))
            continue
        p = s["payload"]
        detail = p.get("name") or p.get("key") or p.get("service") or ""
        if s["$tag"] == "End":
            detail = outcome_path(p["outcome"])
        out.append((r["payload"]["activation"]["role"], s["$tag"], detail))
    return out


def outcome_path(outcome):
    path = [outcome["$tag"]]
    while isinstance(outcome.get("payload"), dict) and "$tag" in outcome["payload"]:
        outcome = outcome["payload"]
        path.append(outcome["$tag"])
    return "/".join(path)


def plain(value):
    if isinstance(value, dict):
        if value.get("$tag") == "None":
            return None
        if value.get("$tag") == "Some":
            return plain(value["payload"])
        return {k: plain(v) for k, v in value.items()}
    if isinstance(value, list):
        return [plain(v) for v in value]
    return value


def references(record):
    k = record["payload"]["knowledge"]
    return [] if k["$tag"] == "Nothing" else [k["payload"]] if k["$tag"] == "One" else k["payload"]


def violations(records, trial):
    """Check complete captures independently of producer and checker code."""
    bad, versions = [], {}
    epoch = trial.epoch
    if not records or records[0]["$tag"] != "Knowledge":
        return ["missing initial Knowledge"]
    last_time, last_write = 0.0, 0
    starts, ends, emissions, published = {}, set(), collections.defaultdict(int), set()
    applied = set()
    def key(ref):
        return tuple(ref[f] for f in ("store_epoch", "global_write_sequence", "key"))
    for n, r in enumerate(records, 1):
        payload = r["payload"]
        if r["schema_version"] != 2 or "position" in r:
            bad.append(f"{n}: not a native reference journal record")
        timestamp = payload["arrival"]["journal_time"]
        if not math.isfinite(timestamp) or timestamp <= 0:
            bad.append(f"{n}: invalid journal_time")
        if trial.journal_clock != "redis.server.time" and timestamp < last_time:
            bad.append(f"{n}: journal_time went backwards")
        last_time = payload["arrival"]["journal_time"]
        if r["$tag"] == "Knowledge":
            version, ref = payload["version"], payload["version"]["ref"]
            if ref["store_epoch"] != epoch or ref["global_write_sequence"] != last_write + 1:
                bad.append(f"{n}: invalid independent write order")
            last_write = ref["global_write_sequence"]
            versions[key(ref)] = version
            value = version["value"]
            if value["$tag"] != ref["key"]:
                bad.append(f"{n}: mistyped version")
            decoded = plain(value["payload"])
            for field, type_ in SCHEMA["knowledge"][ref["key"]].items():
                if field not in decoded or not fits(decoded[field], type_):
                    bad.append(f"{n}: {ref['key']}.{field} does not fit {type_}")
            continue
        s = step(r)
        if s is None:
            bad.append(f"{n}: incomplete activation")
            continue
        activation = payload["activation"]
        aid = (activation["run_id"], activation["activation_id"])
        if s["$tag"] == "Start":
            if aid in starts:
                bad.append(f"{n}: activation reused")
            starts[aid] = activation
            cause = activation["caused_by"]
            if cause["$tag"] == "Some" and (activation["run_id"], cause["payload"]["activation_id"], cause["payload"]["ordinal"]) not in published:
                bad.append(f"{n}: unknown causal publication")
        elif aid not in starts or aid in ends:
            bad.append(f"{n}: step outside its activation")
        if s["$tag"] == "End":
            ends.add(aid)
            outcome = s["payload"]["outcome"]
            cause = activation["caused_by"].get("payload", {})
            delivery = (activation["run_id"], cause.get("activation_id"), cause.get("ordinal"))
            if outcome_path(outcome) == "Executed/Applied" and cause:
                applied.add(delivery)
            # The journal encodes every string reason as Failed, including NotApplied.
            duplicate = (delivery in applied and outcome_path(outcome) == "Executed/NotApplied"
                         and outcome["payload"]["payload"]["reason"] ==
                         {"$tag": "Failed", "payload": "duplicate acknowledged attempt"})
            if "Failed" in json.dumps(outcome) and not duplicate:
                bad.append(f"{n}: failed outcome")
        for ref in references(r):
            if key(ref) not in versions:
                bad.append(f"{n}: unresolved exact version reference")
        if s["$tag"] == "Event":
            emissions[aid] += 1
            emission = s["payload"]["emission"]
            if emission != {"activation_id":aid[1], "ordinal":emissions[aid]}:
                bad.append(f"{n}: invalid emission ordinal/owner")
            published.add((aid[0], aid[1], emissions[aid]))
    bad += [f"activation {k} has no End" for k in starts if k not in ends]
    return bad


def run_simulation(directory, redis=None, ticks=24):
    host, port = (redis or "").rpartition(":")[::2]
    record = simulation.observed_main(
        str(directory), ticks, {"host": host, "port": int(port), "db": 0} if redis else None)
    return record, load(pathlib.Path(directory) / record.journal_file)


class SchemaTests(unittest.TestCase):
    def test_every_knowledge_class_is_declared_with_its_fields(self):
        self.assertEqual(SCHEMA["schema_version"], 2)
        self.assertEqual(set(SCHEMA["knowledge"]), set(KNOWLEDGE))
        for key, cls in KNOWLEDGE.items():
            fields = vars(cls())
            declared = SCHEMA["knowledge"][key]
            self.assertLessEqual(set(declared), set(fields), key)
            for field, type_ in declared.items():
                if field in fields and fields[field] is not None:
                    self.assertTrue(fits(fields[field], type_), f"{key}.{field}")

    def test_none_replaces_the_minus_one_sentinels_of_option_fields(self):
        self.assertEqual(m.Detections().model_id, -1)   # declared Int
        self.assertIsNone(m.EntropyHistory().model_id)
        self.assertIsNone(m.ActionCommand().effect_model_id)

    def test_observation_config_is_a_template_without_bounds(self):
        config = load_config()
        self.assertEqual(config["Observation_Config"], {"loop": ["screw_detection"]})
        trial = trial_config(config, namespace="ns")
        observation = trial["Plan_Config"]["Observation_Config"]
        self.assertEqual({k:v for k,v in observation.items() if k != "codec"},
                         {"loop": ["screw_detection"], "namespace": "ns"})
        from Realization.ManagingSystem.observation_codec import ClassicCodec
        self.assertIsInstance(observation["codec"], ClassicCodec)
        with self.assertRaises(ValueError):
            trial_config({"Observation_Config": {"limits": {}}}, namespace="ns")


class MemoryTrialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.record, cls.records = run_simulation(cls.directory.name)

    @classmethod
    def tearDownClass(cls):
        cls.directory.cleanup()

    def test_journal_is_valid(self):
        self.assertEqual(violations(self.records, self.record), [])

    def test_redis_order_preserves_setup_and_exact_writes_despite_clock_steps(self):
        records = copy.deepcopy(self.records)
        for i, record in enumerate(records):
            record["payload"]["arrival"]["journal_time"] = 100 if i < 5 else 50
        knowledge = [r for r in records if r["$tag"] == "Knowledge"]
        phases = [r for r in records if r["$tag"] == "Phase"]
        self.assertEqual(list(ordered_records(knowledge, phases)), records)
        with self.assertRaisesRegex(ValueError, "Write reference"):
            list(ordered_records(knowledge[:-1], phases))
        with self.assertRaisesRegex(ValueError, "without a Write"):
            list(ordered_records(knowledge, []))

    def test_simulation_transition_coverage(self):
        trial = pathlib.Path(self.directory.name) / "simulation.trial.json"
        report = trace_trial(trial)
        lines = [n for group in report["setup_lines"].values() for n in group]
        for activation in report["activations"].values():
            lines.extend(activation["lines"])
        self.assertEqual(sorted(lines), list(range(1, len(self.records) + 1)))
        self.assertEqual({name for name, count in report["coverage"].items() if not count}, {
            "Adaptation_Plan.impl.t1", "Adaptation_Plan.impl.t3",
            "Adaptation_Legitimate.impl.t2", "Adaptation_Legitimate.impl.t3",
            "Adaptation_Execute.impl.t1",
        })

    def test_trace_rejects_unmodelled_access_and_publication(self):
        for kind, field, value in [("Read", "key", "Unknown"), ("Event", "name", "unexpected")]:
            records = copy.deepcopy(self.records)
            item = next(step(r) for r in records if step(r) and step(r)["$tag"] == kind)
            item["payload"][field] = value
            with self.assertRaises(ValueError):
                trace_records(records, self.record.epoch)

    def test_trace_rejects_reordered_publications(self):
        records = copy.deepcopy(self.records)
        events = [step(r)["payload"] for r in records if step(r) and step(r)["$tag"] == "Event"
                  and r["payload"]["activation"]["role"] == "Analysis"]
        first, second = events[:2]
        first["name"], second["name"] = second["name"], first["name"]
        with self.assertRaisesRegex(ValueError, "no Analysis path"):
            trace_records(records, self.record.epoch)

    def test_trace_rejects_different_model_or_journal(self):
        directory = pathlib.Path(self.directory.name)
        original = json.loads((directory / "simulation.trial.json").read_text())
        altered = directory / "altered.trial.json"
        for field in ("model_sha256", "sha256"):
            altered.write_text(json.dumps({**original, field: "changed"}))
            with self.assertRaises(ValueError):
                trace_trial(altered)

    def test_trial_record_matches_the_file(self):
        import hashlib
        path = pathlib.Path(self.directory.name)
        data = (path / self.record.journal_file).read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), self.record.sha256)
        self.assertEqual(len(self.records), self.record.record_count)
        loaded = TrialRecord.load(path / "simulation.trial.json")
        self.assertEqual(loaded.sha256, self.record.sha256)

    def test_setup_writes_come_first_as_knowledge_records(self):
        keys = [r["payload"]["version"]["ref"]["key"] for r in self.records[:5]]
        self.assertEqual(keys, ["ActiveModel", "EntropyHistory", "RunningAvgEntropy",
                                "InPlanning", "ReplanningCounter"])
        for r in self.records[:5]:
            self.assertEqual(r["$tag"], "Knowledge")
            self.assertEqual(r["payload"]["version"]["written_by"],
                             {"$tag": "Node", "payload": {"name": "Monitor", "run_id": self.record.epoch}})

    def test_the_whole_loop_ran_including_one_adaptation_episode(self):
        ends = collections.Counter(outcome_path(step(r)["payload"]["outcome"])
                                   for r in self.records if step(r) and step(r)["$tag"] == "End")
        self.assertEqual(ends["Monitored"], 24)
        self.assertEqual(ends["Analysed/Anomaly"], 1)
        for outcome in ("Planned/Generated", "Legitimised/Accepted", "Executed/Applied"):
            self.assertEqual(ends[outcome], 1, outcome)
        self.assertEqual(ends["Analysed/Nominal"] + 1, 24)

    def test_events_cite_exactly_the_evidence_they_pass(self):
        events = {}
        for r in self.records:
            s = step(r)
            if s and s["$tag"] == "Event":
                events.setdefault(s["payload"]["name"], set()).add(tuple(sorted({"FrameRef":"frame", "Detections":"result", "ActiveModel":"active", "EntropyHistory":"history", "RunningAvgEntropy":"average", "ReplanningCounter":"counter", "CandidateModel":"plan", "LegitResult":"result", "ActionCommand":"command"}[ref["key"]] for ref in references(r))))
        self.assertEqual(events["observation_recorded"], {("frame",)})
        self.assertEqual(events["detection_completed"], {("active", "frame", "result")})
        self.assertEqual(events["anomaly_detected"], {("average", "counter", "history")})
        self.assertEqual(events["plan_generated"], {("active", "plan")})
        self.assertEqual(events["plan_validated"], {("counter", "plan", "result")})
        self.assertEqual(events["plan_executed"], {("active", "command", "plan")})

    def test_causes_are_recorded_for_the_loop_but_not_the_sensor(self):
        starts = [r for r in self.records if step(r) and step(r)["$tag"] == "Start"]
        for r in starts:
            topic = step(r)["payload"]["trigger"]["$tag"]
            cause = r["payload"]["activation"]["caused_by"]
            self.assertEqual(cause["$tag"] == "None", topic == "SensorDataReceived", topic)
            self.assertEqual(r["payload"]["activation"]["loop"], ["screw_detection"])
            self.assertEqual(r["payload"]["activation"]["role"],
                             r["payload"]["activation"]["producer"])

    def test_provenance_and_rpclpy_stamps_are_not_recorded_in_messages(self):
        for r in self.records:
            s = step(r)
            if s and s["$tag"] in ("Start", "Event"):
                message = s["payload"]["payload"]["message"] if s["$tag"] == "Event" else s["payload"]["trigger"].get("payload", {})
                for stamp in ("observation_epoch", "activation_id", "sequence_no",
                              "uid", "timestamp"):
                    self.assertNotIn(stamp, message)

    def test_services_are_paired(self):
        open_ = collections.Counter()
        for r in self.records:
            s = step(r)
            if s and s["$tag"] in ("ServiceStarted", "ServiceCompleted"):
                key = (r["payload"]["activation"]["activation_id"], s["payload"]["service"],
                       s["payload"]["request_id"])
                open_[key] += 1 if s["$tag"] == "ServiceStarted" else -1
        self.assertEqual({k: v for k, v in open_.items() if v}, {})


@unittest.skipUnless(REDIS, "SD_TEST_REDIS=host:port names no Redis server")
class RedisTrialTests(unittest.TestCase):
    def test_redis_journal_is_valid_and_has_the_memory_records(self):
        with tempfile.TemporaryDirectory() as memory, tempfile.TemporaryDirectory() as redis:
            local_record, local = run_simulation(memory)
            record, remote = run_simulation(redis, REDIS)
            self.assertEqual(violations(remote, record), [])
            self.assertEqual(record.journal_clock, "redis.server.time")
            self.assertEqual(local_record.journal_clock, "python:time.time_ns")
            self.assertEqual(collections.Counter(shape(remote)), collections.Counter(shape(local)))
            self.assertEqual(trace_trial(pathlib.Path(redis) / "simulation.trial.json")["coverage"],
                             trace_trial(pathlib.Path(memory) / "simulation.trial.json")["coverage"])
            self.assertEqual(len(remote), record.record_count)


class ScenarioTests(unittest.TestCase):
    def run_scenario(self, case):
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory)
            trial = run_case(path, case)
            records = load(path / trial.journal_file)
            report = trace_trial(path / f"{case}.trial.json")
            self.assertEqual(violations(records, trial), [])
            return trial, records, report

    def test_no_candidate_transition(self):
        _, _, report = self.run_scenario("no_candidate")
        hits = report["coverage"]
        self.assertEqual(hits["Adaptation_Plan.impl.t3"], 1)
        self.assertEqual(hits["Adaptation_Execute.impl.t0"], 0)

    def test_rejection_retry_and_budget_transitions(self):
        _, _, report = self.run_scenario("retry")
        hits = report["coverage"]
        self.assertEqual(hits["Adaptation_Legitimate.impl.t2"], 1)
        self.assertEqual(hits["Adaptation_Plan.impl.t1"], 1)
        self.assertEqual(hits["Adaptation_Legitimate.impl.t3"], 1)
        self.assertEqual(hits["Adaptation_Execute.impl.t0"], 0)

    def test_acknowledged_validation_is_not_applied_twice(self):
        trial, records, report = self.run_scenario("redelivery")
        self.assertEqual(trial.scenario["final_model"], 2)
        hits = report["coverage"]
        self.assertEqual([hits[f"Adaptation_Execute.impl.t{i}"] for i in range(4)], [2, 1, 1, 1])
        activations = report["activations"]
        replay, = [a for a in activations.values() if "redelivery_of" in a]
        self.assertEqual(activations[replay["redelivery_of"]]["outcome"], "Executed/Applied")
        self.assertEqual(replay["outcome"], "Executed/NotApplied")
        self.assertEqual(replay["publications"], [])
        self.assertEqual(replay["services"], [])
        with self.assertRaisesRegex(ValueError, "duplicate cause"):
            trace_records(records, trial.epoch)
        trigger = step(records[replay["lines"][0] - 1])["payload"]["trigger"]
        trigger["payload"]["message"]["attempt_id"]["payload"] = "unrelated"
        with self.assertRaisesRegex(ValueError, "same validation"):
            trace_records(records, trial.epoch, redelivery=trial.scenario["redelivery"])


class Failing:
    """A managed system whose detector raises."""

    def __init__(self):
        self.detector = types.SimpleNamespace(model_id=1)

    def get_tcp_pose(self):
        return {"x": 0.0}

    def capture(self, task):
        return {"frame_path": "f.jpg", "timestamp": "t", "brightness": 1.0}

    def resolve_model_id(self, task, model):
        return model

    def is_adaptive(self, task):
        return True

    def detect(self, path, model):
        raise RuntimeError("scripted detector failure")


class FailureTests(unittest.TestCase):
    def test_a_failing_callback_fails_the_trial_and_is_journalled(self):
        template = load_config()
        config = trial_config(template, namespace=fresh_namespace("failure"))
        with tempfile.TemporaryDirectory() as directory:
            trial = ObservedTrial.open(config, directory, "failing")
            server = CoreServer(config["Monitor_Config"], Failing()).start()
            self.addCleanup(server.shutdown)
            trial.build()
            sensor = simulation.SensorPublisher(driver_config(config), verbose=False)
            sensor.start()
            try:
                sensor.emit(detection_type="pc_screen", tcp_pose={"x": 0.0})
            except RuntimeError:
                pass        # a synchronous bus lets the callback's error reach the sender
            finally:
                sensor.shutdown()
            self.assertIn(("Analysis", "observation failed"), trial.failures())
            with self.assertRaises(TrialFailed):
                trial.finish()
            self.assertFalse((pathlib.Path(directory) / "failing.jsonl").exists())
            records = [json.loads(line) for line in
                       self.journal_of(trial).splitlines()]
        aborted = [r for r in records if step(r) and step(r)["$tag"] == "End"
                   and step(r)["payload"]["outcome"]["$tag"] == "Aborted"]
        # The synchronous bus nests Analysis in the Monitor's publication, so the
        # exception unwinds both activations; each ends Aborted.
        self.assertEqual({r["payload"]["activation"]["role"] for r in aborted},
                         {"Monitor", "Analysis"})
        for r in aborted:
            self.assertEqual(r["payload"]["step"]["payload"]["outcome"]["payload"],
                             {"reason": {"$tag": "Failed", "payload": "callback_exception"}})

    @staticmethod
    def journal_of(trial):
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / "j.jsonl"
            dump(trial.memory, trial.namespace, path)
            return path.read_text()


if __name__ == "__main__":
    unittest.main()
