"""Load the packaged deployment settings."""
from importlib.resources import files

import yaml
from mergedeep import merge

from Realization.ManagingSystem.Bindings.wiring import build_wiring

SafeLoader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


def load_config(package="Realization.ManagingSystem"):
    """Read a fresh configuration for the managing or managed system."""
    path = files(package).joinpath("config.yaml")
    try:
        config = yaml.load(path.read_text(encoding="utf-8"), Loader=SafeLoader) or {}
    except FileNotFoundError:
        return {}
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        print(f"({package}/config.yaml not loaded: {exc})")
        return {}

    if package != "Realization.ManagingSystem":
        return config

    defaults = config.pop("Node_Defaults", {})
    nodes = files("Realization.ManagingSystem.Nodes")
    wiring = build_wiring(config.pop("QoS_Config", {}))
    for node, groups in wiring.items():
        role = node.removesuffix("_Config")
        path = nodes.joinpath(role, "config.yaml")
        overrides = yaml.safe_load(path.read_text(encoding="utf-8")) if path.is_file() else {}
        settings = merge({}, defaults, overrides or {}, config.get(node, {}))
        redis = settings.get("Logger_Config", {}).get("redis", {})
        if "channel" in redis:
            redis["channel"] = redis["channel"].replace("{node}", role)

        config[node] = settings | groups
    return config
