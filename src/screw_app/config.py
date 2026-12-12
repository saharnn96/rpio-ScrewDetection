"""Load the packaged deployment settings."""
from copy import deepcopy
from importlib.resources import files

import yaml


def _apply_overrides(settings, overrides):
    """Keep inherited siblings when a node overrides a nested setting."""
    for key, value in overrides.items():
        if isinstance(value, dict) and isinstance(settings.get(key), dict):
            _apply_overrides(settings[key], value)
        else:
            settings[key] = deepcopy(value)


def load_config(package="maplek"):
    """Read a fresh configuration for the managing or managed system."""
    path = files(package).joinpath("config.yaml")
    try:
        config = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except FileNotFoundError:
        return {}
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        print(f"({package}/config.yaml not loaded: {exc})")
        return {}

    if package == "maplek":
        wiring = files("maplek.bindings").joinpath("wiring.yaml")
        defaults = config.pop("Node_Defaults", {})
        qos = config.pop("QoS_Config", {})
        default = qos.get("default", 10)
        for node, groups in yaml.safe_load(wiring.read_text(encoding="utf-8")).items():
            settings = deepcopy(defaults)
            _apply_overrides(settings, config.get(node, {}))
            redis = settings.get("Logger_Config", {}).get("redis", {})
            if "channel" in redis:
                redis["channel"] = redis["channel"].replace("{node}", node.removesuffix("_Config"))

            for group, ports in groups.items():
                overrides = qos.get(node, {}).get(group, {})
                for entry in ports["properties"] or []:
                    port = entry["property"]
                    port["QoS"] = overrides.get(port["name"], default)
            config[node] = settings | groups
    return config
