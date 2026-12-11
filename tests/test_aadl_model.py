"""Check the reverse-engineered event interface against the deployment wiring."""
import ast
import json
from importlib import import_module
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]


def test_callback_event_ports_match_deployment_configuration():
    config = yaml.safe_load((ROOT / "src/maplek/config.yaml").read_text())
    model = json.loads((ROOT / "models/aadl/model.aadl.json").read_text())
    packages = {package["name"]: package for package in model["packages"]}
    for role in ("Monitor", "Analysis", "Plan", "Legitimate", "Execute"):
        name = "Adaptation_" + ("Analyse" if role == "Analysis" else role)
        features = packages[name]["public_types"][name]["features"].values()
        for direction, section in (("in", "eventIn"), ("out", "eventOut")):
            ports = {f["name"] for f in features
                     if f.get("port_category") == "event" and f["direction"] == direction}
            entries = config[role + "_Config"][section]["properties"]
            assert ports == {item["property"]["topic"] for item in entries}, (role, direction)


def test_managing_nodes_use_their_modelled_core_services():
    model = json.loads((ROOT / "models/aadl/model.aadl.json").read_text())
    packages = {package["name"]: package for package in model["packages"]}
    for role in ("Monitor", "Analysis", "Plan", "Legitimate", "Execute", "RobotBridge"):
        if role == "RobotBridge":
            features = packages["Managed_Platform"]["public_types"][role]["features"].values()
            module = ROOT / "src/screw_app/bridge.py"
            bindings = import_module("maplek.bindings.pendant")
        else:
            name = "Adaptation_" + ("Analyse" if role == "Analysis" else role)
            features = packages[name]["public_types"][name]["features"].values()
            module = ROOT / "src/maplek" / (role.lower() + ".py")
            bindings = import_module("maplek.bindings." + role.lower())
        required = {f["name"] for f in features
                    if f["$type"] == "SubprogramAccess" and f["direction"] == "requires"}
        used = set()
        for call in ast.walk(ast.parse(module.read_text())):
            if isinstance(call, ast.Call) and ast.unparse(call.func) == "self.services.call":
                operation = call.args[0]
                assert isinstance(operation, ast.Attribute) and ast.unparse(operation.value) == "ports"
                used.add(getattr(bindings, operation.attr))
        assert used == required, role
