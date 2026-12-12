"""Load the packaged deployment settings."""
from importlib.resources import files

import yaml
from mergedeep import merge

from maplek.bindings.wiring import build_wiring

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

    defaults = config.pop("Node_Defaults", {})
    wiring = build_wiring(config.pop("QoS_Config", {}))
    for node, groups in wiring.items():
        settings = merge({}, defaults, config.get(node, {}))
        redis = settings.get("Logger_Config", {}).get("redis", {})
        if "channel" in redis:
            redis["channel"] = redis["channel"].replace("{node}", node.removesuffix("_Config"))

        config[node] = settings | groups
    return config
