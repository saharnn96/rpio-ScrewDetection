"""Check deployment wiring against the AADL interfaces."""
import ast
import json
import re
from pathlib import Path

import yaml

from maplek.bindings import services

ROOT = Path(__file__).resolve().parents[1]


def model_packages():
    model = json.loads((ROOT / "models/aadl/model.aadl.json").read_text())
    return {package["name"]: package for package in model["packages"]}


def node_interfaces(packages):
    for role in ("Monitor", "Analysis", "Plan", "Legitimate", "Execute"):
        name = "Adaptation_" + ("Analyse" if role == "Analysis" else role)
        yield role, packages[name]["public_types"][name]["features"].values()
    yield "RobotBridge", packages["Managed_Platform"]["public_types"]["RobotBridge"]["features"].values()


def test_event_and_knowledge_ports_match_deployment_configuration():
    config = yaml.safe_load((ROOT / "src/maplek/config.yaml").read_text())
    for role, features in node_interfaces(model_packages()):
        section = config[role + "_Config"]
        for direction, access in (("in", "read_"), ("out", "write_")):
            ports = [f for f in features if f["$type"] == "Port" and f["direction"] == direction]
            events = section["event" + direction.title()]["properties"] or []
            knowledge = section["knowledge" + direction.title()]["properties"] or []
            actual = []
            for entry in events:
                prop = entry["property"]
                assert prop["name"] == prop["topic"] and prop["class"] == "-"
                actual.append((prop["type"], prop["name"], None))
            for entry in knowledge:
                prop = entry["property"]
                assert prop["name"] == prop["class"]
                assert prop["topic"] == "/" + "_".join(re.findall("[A-Z][a-z]*", prop["name"])).lower()
                actual.append((prop["type"], access + prop["name"], "messages::" + prop["class"]))
            expected = [(p["port_category"], p["name"], p["data_type"]) for p in ports]
            assert sorted(actual) == sorted(expected), (role, direction)


def test_managing_nodes_use_their_modelled_core_services():
    packages = model_packages()
    core = packages["Managed_Platform"]["public_types"]["ScrewDetectionCore"]
    provided = {f["name"] for f in core["features"].values()
                if f["$type"] == "SubprogramAccess" and f["direction"] == "provides"}
    assert services.OPERATIONS == provided
    for role, features in node_interfaces(packages):
        if role == "RobotBridge":
            module = ROOT / "src/screw_app/bridge.py"
        else:
            module = ROOT / "src/maplek" / (role.lower() + ".py")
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
