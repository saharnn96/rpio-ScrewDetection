"""Check deployment wiring against the AADL interfaces."""
import ast
import inspect
import json
import re
from pathlib import Path

import yaml

from Realization.ManagingSystem.Bindings import events, guards, roles, services
from Realization.ManagingSystem.Bindings.wiring import build_wiring
from Resources.config import load_config

ROOT = Path(__file__).resolve().parents[1]


def model_packages():
    model = json.loads((ROOT / "models/aadl/model.aadl.json").read_text())
    return {package["name"]: package for package in model["packages"]}


def node_interfaces(packages):
    for role in ("Monitor", "Analysis", "Plan", "Legitimate", "Execute"):
        name = "Adaptation_" + ("Analyse" if role == "Analysis" else role)
        yield role, packages[name]["public_types"][name]["features"].values()
    yield "RobotBridge", packages["Managed_Platform"]["public_types"]["RobotBridge"]["features"].values()


def test_transition_links_reach_the_refinement_annex_and_python_callback():
    packages = model_packages()
    process = packages["Adaptation"]["public_implementations"]["Adaptation.impl"]
    for instance, part in process["subcomponents"].items():
        if not part["component_implementation"]:
            continue
        name = part["component_type"].split("::")[-1]
        machine = packages[name]["public_implementations"][name + ".impl"]["behavior"]
        trace = json.loads((ROOT / "models/aadl" / f"{name}.trace.json").read_text())
        assert trace["instance"] == instance and trace["initial"] == machine["initial_state"]
        assert (ROOT / trace["roboarch"]).stem == name.removeprefix("Adaptation_")
        assert (ROOT / trace["roboarch"]).is_file()
        chart = (ROOT / trace["robochart"]).read_text()
        assert chart.split() == (ROOT / trace["refinement"]).read_text().split()
        annex = (ROOT / "models/aadl" / trace["aadl_file"]).read_text()
        elements = trace["elements"]
        assert len(elements) == len(machine["transitions"])
        for i, transition in enumerate(machine["transitions"]):
            edge = elements[f"{name}.impl.t{i}"]
            start, end = edge["from"], edge["to"]
            assert (start, end) == (transition["source"], transition["destination"])
            assert re.search(rf"transition t{i}\s*{{\s*from {start}\s+to {end}\b", chart)
            assert re.search(rf"\bt{i}: {start} -\[.*?\]-> {end}\b", annex)
            guard = transition["guard"] or {}
            assert edge.get("triggers", []) == guard.get("dispatch_events", [])
            assert edge.get("guard") == ("else" if guard.get("$type") == "ElseGuard" else guard.get("condition"))
            assert edge.get("publications", []) == [a["port"] for a in transition["actions"]]

        source, = {edge["source"] for edge in elements.values()}
        callback, = {edge["callback"] for edge in elements.values()}
        role, method = callback.split(".")
        assert source == f"src/Realization/ManagingSystem/Nodes/{role}/{role}.py"
        assert Path(inspect.getfile(getattr(roles, role))).resolve() == (ROOT / source).resolve()
        module = ast.parse((ROOT / source).read_text())
        cls, = [c for c in module.body if isinstance(c, ast.ClassDef) and c.name == role]
        fn, = [f for f in cls.body if isinstance(f, ast.FunctionDef) and f.name == method]
        calls = [c for c in ast.walk(fn) if isinstance(c, ast.Call)]
        published = {getattr(events, c.args[1].attr) for c in calls if ast.unparse(c.func) == "corr.emit"}
        assert published == {event for edge in elements.values() for event in edge.get("publications", [])}
        decisions = {edge["decision"] for edge in elements.values() if "decision" in edge}
        assert {c.func.attr for c in calls if ast.unparse(c.func).startswith("guards.")} == decisions
        assert all(callable(getattr(guards, decision)) for decision in decisions)


def test_event_and_knowledge_ports_match_deployment_configuration():
    config = load_config()
    for role, features in node_interfaces(model_packages()):
        section = config[role + "_Config"]
        for direction, access in (("in", "read_"), ("out", "write_")):
            ports = [f for f in features if f["$type"] == "Port" and f["direction"] == direction]
            events = section["event" + direction.title()]["properties"] or []
            knowledge = section["knowledge" + direction.title()]["properties"] or []
            actual = {"event": [], "data": []}
            for entry in events:
                prop = entry["property"]
                assert prop["name"] == prop["topic"] and prop["class"] == "-"
                assert prop["type"] == "event"
                actual["event"].append((prop["name"], None))
            for entry in knowledge:
                prop = entry["property"]
                assert prop["name"] == prop["class"]
                assert prop["topic"] == "/" + "_".join(re.findall("[A-Z][a-z]*", prop["name"])).lower()
                assert prop["type"] == "data"
                actual["data"].append((access + prop["name"], "messages::" + prop["class"]))
            expected = {"event": [], "data": []}
            for port in ports:
                expected[port["port_category"]].append((port["name"], port["data_type"]))
            assert actual == expected, (role, direction)


def test_generated_wiring_is_loop_free():
    source = (ROOT / "src/Realization/ManagingSystem/Bindings/wiring.py").read_text()
    loops = (ast.For, ast.AsyncFor, ast.While, ast.comprehension)
    assert not any(isinstance(node, loops) for node in ast.walk(ast.parse(source)))


def test_deployment_settings_and_generated_wiring_are_separate():
    settings = yaml.safe_load((ROOT / "src/Realization/ManagingSystem/config.yaml").read_text())
    wiring = build_wiring()
    assert set(wiring) == {role + "_Config" for role, _ in node_interfaces(model_packages())}
    for node, groups in wiring.items():
        assert set(groups) == {"knowledgeIn", "knowledgeOut", "eventIn", "eventOut"}
        assert groups.keys().isdisjoint(settings["Node_Defaults"])
        assert groups.keys().isdisjoint(settings.get(node, {}))
        for group in groups.values():
            for entry in group["properties"] or []:
                assert entry["property"]["QoS"] == 10


def test_generated_qos_overrides_are_scoped_to_node_and_direction():
    wiring = build_wiring({
        "default": 3,
        "Analysis_Config": {"knowledgeIn": {"EntropyHistory": 7}},
        "Monitor_Config": {"eventOut": {events.OBSERVATION_RECORDED: 5}},
    })

    def levels(node, group):
        ports = wiring[node][group]["properties"]
        return {entry["property"]["name"]: entry["property"]["QoS"] for entry in ports}

    assert levels("Analysis_Config", "knowledgeIn")["EntropyHistory"] == 7
    assert levels("Analysis_Config", "knowledgeOut")["EntropyHistory"] == 3
    assert levels("Legitimate_Config", "knowledgeIn")["EntropyHistory"] == 3
    assert levels("Monitor_Config", "eventOut")[events.OBSERVATION_RECORDED] == 5
    assert levels("Analysis_Config", "eventIn")[events.OBSERVATION_RECORDED] == 3
    assert wiring["Monitor_Config"]["knowledgeIn"]["properties"] is None


def test_every_generated_port_uses_its_own_qos_override():
    expected = build_wiring()
    qos = {"default": -1}
    level = 0
    for node, groups in expected.items():
        qos[node] = {}
        for group, ports in groups.items():
            qos[node][group] = {}
            for entry in ports["properties"] or []:
                port = entry["property"]
                qos[node][group][port["name"]] = level
                port["QoS"] = level
                level += 1
    assert build_wiring(qos) == expected


def test_shared_event_has_independent_properties_per_node_and_deployment():
    wiring = build_wiring()
    output = wiring["Monitor_Config"]["eventOut"]["properties"][0]["property"]
    receiver = wiring["Analysis_Config"]["eventIn"]["properties"][0]["property"]
    expected = output.copy()
    custom = build_wiring({"default": 0})
    assert custom["Monitor_Config"]["eventOut"]["properties"][0]["property"] == expected | {"QoS": 0}
    output.update(topic="custom", QoS=0)
    assert receiver == expected
    assert build_wiring()["Monitor_Config"]["eventOut"]["properties"][0]["property"] == expected


def test_fast_and_portable_yaml_loaders_agree(monkeypatch):
    config = load_config()
    monkeypatch.setattr("Resources.config.SafeLoader", yaml.SafeLoader)
    assert load_config() == config


def test_nodes_have_independent_deployment_settings():
    config = load_config()
    assert "Node_Defaults" not in config
    expected = load_config()
    config["Monitor_Config"]["Knowledge_Config"]["db"] = 123
    config["Monitor_Config"]["Logger_Config"]["redis"]["channel"] = "custom"
    config["Monitor_Config"]["eventIn"]["properties"][0]["property"].pop("QoS")
    config["Monitor_Config"]["knowledgeOut"]["properties"].clear()
    assert config["Monitor_Config"]["eventIn"] != expected["Monitor_Config"]["eventIn"]
    assert expected["Monitor_Config"]["knowledgeOut"]["properties"]
    for role, _ in node_interfaces(model_packages()):
        if role != "Monitor":
            assert config[role + "_Config"] == expected[role + "_Config"]
    assert load_config() == expected


def test_rpio_node_settings_override_defaults_but_respect_deployment(tmp_path, monkeypatch):
    settings = yaml.safe_load((ROOT / "src/Realization/ManagingSystem/config.yaml").read_text())
    settings["Monitor_Config"] = {"Logger_Config": {"log_level": "WARNING"}}
    (tmp_path / "config.yaml").write_text(yaml.safe_dump(settings))
    folder = tmp_path / "Monitor"
    folder.mkdir()
    (folder / "config.yaml").write_text(yaml.safe_dump({
        "Logger_Config": {"log_level": "DEBUG", "redis": {"channel": "custom"}},
    }))
    monkeypatch.setattr("Resources.config.files", lambda package: tmp_path)
    config = load_config()
    logger = config["Monitor_Config"]["Logger_Config"]
    assert logger["log_level"] == "WARNING"
    assert logger["redis"]["channel"] == "custom"
    assert config["Analysis_Config"]["Logger_Config"]["redis"]["channel"] == "Analysis:logs"


def test_deployment_overrides_apply_only_to_selected_nodes_and_ports(tmp_path, monkeypatch):
    settings = yaml.safe_load((ROOT / "src/Realization/ManagingSystem/config.yaml").read_text())
    settings["QoS_Config"] = {
        "default": 5,
        "Monitor_Config": {"eventIn": {"sensor_data_received": 7}},
        "RobotBridge_Config": {"knowledgeIn": {"FrameRef": 9}},
    }
    settings["Monitor_Config"] = {"Message_Manager_Config": {"port": 6789}}
    settings["RobotBridge_Config"] = {"Logger_Config": {"redis": {"channel": "pendant"}}}
    (tmp_path / "config.yaml").write_text(yaml.safe_dump(settings))
    # Only deployment settings are available as resources. Ports come from Python.
    monkeypatch.setattr("Resources.config.files", lambda package: tmp_path)
    config = load_config()
    defaults = settings["Node_Defaults"]
    assert config["Monitor_Config"]["Message_Manager_Config"] == {
        **defaults["Message_Manager_Config"], "port": 6789}
    assert config["Monitor_Config"]["eventIn"]["properties"][0]["property"]["QoS"] == 7
    bridge = config["RobotBridge_Config"]
    assert bridge["Message_Manager_Config"] == defaults["Message_Manager_Config"]
    assert bridge["Logger_Config"]["redis"] == {**defaults["Logger_Config"]["redis"], "channel": "pendant"}
    assert config["Monitor_Config"]["Logger_Config"]["redis"]["channel"] == "Monitor:logs"
    assert bridge["eventOut"]["properties"][0]["property"]["QoS"] == 5
    assert {p["property"]["name"]: p["property"]["QoS"] for p in bridge["knowledgeIn"]["properties"]} == {
        "Detections": 5, "FrameRef": 9}


def test_managing_nodes_use_their_modelled_core_services():
    packages = model_packages()
    core = packages["Managed_Platform"]["public_types"]["ScrewDetectionCore"]
    provided = {f["name"] for f in core["features"].values()
                if f["$type"] == "SubprogramAccess" and f["direction"] == "provides"}
    assert services.OPERATIONS == provided
    for role, features in node_interfaces(packages):
        if role == "RobotBridge":
            module = ROOT / "src/Resources/bridge.py"
        else:
            module = ROOT / "src/Realization/ManagingSystem/Nodes" / role / f"{role}.py"
        required = {f["name"] for f in features
                    if f["$type"] == "SubprogramAccess" and f["direction"] == "requires"}
        used = set()
        for call in ast.walk(ast.parse(module.read_text())):
            if isinstance(call, ast.Call) and ast.unparse(call.func) == "self.services.call":
                operation = call.args[0]
                assert isinstance(operation, ast.Attribute) and ast.unparse(operation.value) == "services"
                used.add(getattr(services, operation.attr))
        assert used == required, role
        assert required <= provided, role
