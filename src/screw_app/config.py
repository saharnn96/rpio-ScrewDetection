"""Load the packaged deployment settings."""
from importlib.resources import files

import yaml


def load_config(package="maplek"):
    """Read a fresh configuration for the managing or managed system."""
    path = files(package).joinpath("config.yaml")
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except FileNotFoundError:
        return {}
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        print(f"({package}/config.yaml not loaded: {exc})")
        return {}
