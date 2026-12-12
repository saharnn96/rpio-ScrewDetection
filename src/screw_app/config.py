"""Load the packaged deployment settings."""
from importlib.resources import files

import yaml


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
        qos = config.pop("QoS_Config", {})
        default = qos.get("default", 10)
        for node, groups in yaml.safe_load(wiring.read_text(encoding="utf-8")).items():
            for group, ports in groups.items():
                overrides = qos.get(node, {}).get(group, {})
                for entry in ports["properties"] or []:
                    port = entry["property"]
                    port["QoS"] = overrides.get(port["name"], default)
            config[node].update(groups)
    return config
