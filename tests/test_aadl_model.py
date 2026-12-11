"""Check the reverse-engineered event interface against the deployment wiring."""
import json
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]


def test_callback_event_ports_match_deployment_configuration():
    config = yaml.safe_load((ROOT / "src/managing_system/config.yaml").read_text())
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
