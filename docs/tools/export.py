"""Export the checked MAPLE-K implementation in RPIO's component layout."""
import argparse
import ast
import json
from pathlib import Path

import yaml

from docs.tools.trace_journal import AADL, ROOT, model_digest
from Realization.ManagingSystem.Bindings.roles import MODEL_SHA256, ROLE_CONFIG_KEYS, ROLES
from Resources.config import load_config


def node_source(source, subscriptions):
    """Add standalone callback registration to the RPIO node."""
    lines = source.splitlines()
    imports = max(item.end_lineno for item in ast.parse(source).body
                  if isinstance(item, (ast.Import, ast.ImportFrom)))
    lines.insert(imports, "from Realization.ManagingSystem.runtime import subscribe")
    lines.extend(["", "    def register_callbacks(self):"])
    for event, method in subscriptions.items():
        lines.append(f"        subscribe(events.{event.upper()}, self.{method})")
    return "\n".join(lines) + "\n"


def export_rpio(output):
    traces = {p.name: p.read_text(encoding="utf-8") for p in AADL.glob("*.trace.json")}
    if model_digest(traces) != MODEL_SHA256:
        raise ValueError("Regenerate and check the AADL bindings before exporting.")
    config = load_config()
    modules = {}
    for text in traces.values():
        handlers = [e for e in json.loads(text)["elements"].values() if e.get("triggers")]
        role, = {e["callback"].split(".")[0] for e in handlers}
        path, = {e["source"] for e in handlers}
        source = ROOT / path
        subscriptions = {event: e["callback"].split(".")[1]
                         for e in handlers for event in e["triggers"]}
        modules[role] = node_source(source.read_text(encoding="utf-8"), subscriptions)
    if set(modules) != set(ROLES):
        raise ValueError("Transition traces do not match the deployed roles.")
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise FileExistsError(f"Choose an empty export directory: {output}")
    nodes = output / "Realization/ManagingSystem/Nodes"
    resources = output / "Resources"
    resources.mkdir()
    nodes.mkdir(parents=True)
    # Keep installed managed services and deployment helpers importable.
    for package in (resources, nodes.parent.parent, nodes.parent):
        (package / "__init__.py").write_text(
            "from pkgutil import extend_path\n__path__ = extend_path(__path__, __name__)\n",
            encoding="utf-8")
    (nodes / "__init__.py").touch()
    imports = []
    for role in ROLES:
        folder = nodes / role
        folder.mkdir(parents=True)
        (folder / f"{role}.py").write_text(modules[role], encoding="utf-8")
        settings = config.pop(ROLE_CONFIG_KEYS[role])
        (folder / "config.yaml").write_text(yaml.safe_dump(settings, sort_keys=False), encoding="utf-8")
        imports.append(f"from Realization.ManagingSystem.Nodes.{role}.{role} import {role}")
    (nodes.parent / "config.yaml").write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
    template = Path(__file__).with_name("rpio_main.py.template").read_text(encoding="utf-8")
    main = template.replace("# NODE_IMPORTS", "\n".join(imports)).replace("NODE_TYPES", ", ".join(ROLES))
    (resources / "main.py").write_text(main, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rpio", type=Path, required=True, metavar="DIRECTORY")
    export_rpio(parser.parse_args().rpio)
