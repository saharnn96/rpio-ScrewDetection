"""Load the packaged deployment settings."""
from importlib.resources import files

import yaml
from mergedeep import merge

SafeLoader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


def load_config(package="maplek"):
    """Read a fresh configuration for the managing or managed system."""
    path = files(package).joinpath("config.yaml")
    try:
        config = yaml.load(path.read_text(encoding="utf-8"), Loader=SafeLoader) or {}
    except FileNotFoundError:
        return {}
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        print(f"({package}/config.yaml not loaded: {exc})")
        return {}

    if package != "maplek":
        return config

    wiring = files("maplek.bindings").joinpath("wiring.yaml")
    defaults = config.pop("Node_Defaults", {})
    qos = config.pop("QoS_Config", {})
    default_qos = qos.get("default", 10)
    for node, groups in yaml.load(wiring.read_text(encoding="utf-8"), Loader=SafeLoader).items():
        settings = merge({}, defaults, config.get(node, {}))
        redis = settings.get("Logger_Config", {}).get("redis", {})
        if "channel" in redis:
            redis["channel"] = redis["channel"].replace("{node}", node.removesuffix("_Config"))

        for group, ports in groups.items():
            overrides = qos.get(node, {}).get(group, {})
            for entry in ports["properties"] or []:
                port = entry["property"]
                port["QoS"] = overrides.get(port["name"], default_qos)
        config[node] = settings | groups
    return config
