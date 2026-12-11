"""Generate rpclpy callback bindings from the deployed Adaptation process."""
from robotransform.aadl.model import Port, Send

# Implementation bindings for the five entry states. The model supplies
# the dispatch ports, publications, component instances and their order.
CALLBACKS = {
    "CaptureFrame": ("Monitor", "monitor"),
    "DetectFrame": ("Analysis", "analysis"),
    "SelectCandidate": ("Plan", "planner"),
    "RescoreWindow": ("Legitimate", "legitimizer"),
    "CheckAuthorization": ("Execute", "executer"),
}


def callbacks(machine, features, machine_name):
    dispatch = {}
    sends = set()
    for transition in machine.transitions:
        guard = transition.guard
        if guard and guard.dispatch_events:
            if transition.source != machine.initial_state or guard.condition:
                raise ValueError(f"Unsupported dispatch guard in {machine_name}")
            role, method = CALLBACKS[transition.destination]
            for event in guard.dispatch_events:
                if event in dispatch:
                    raise ValueError(f"Ambiguous dispatch for {machine_name}.{event}")
                dispatch[event] = (role, method)
        for action in transition.actions:
            if not isinstance(action, Send) or action.value is not None:
                raise ValueError(f"Unsupported action in {machine_name}: {action}")
            sends.add(action.port)
    inputs = {n for n, f in features.items() if isinstance(f, Port)
              and f.port_category == "event" and f.direction == "in"}
    outputs = {n for n, f in features.items() if isinstance(f, Port)
               and f.port_category == "event" and f.direction == "out"}
    if inputs != dispatch.keys() or outputs != sends:
        raise ValueError(f"Annex and event interface disagree for {machine_name}")
    role, = {role for role, _ in dispatch.values()}
    return role, dispatch, sends


def render_runtime(packages):
    by_name = {package.name: package for package in packages}
    process = by_name["Adaptation"].public_implementations["Adaptation.impl"]
    header = [
        '"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""',
        "from functools import partialmethod",
        "",
        "from ..correlation import emit",
        "from ..runtime import MapleNode",
    ]
    files = {}
    roles = []
    for instance, part in process.subcomponents.items():
        package_name, classifier = part.component_type.split("::")
        if part.component_implementation is None:
            if classifier != "Adaptation_Knowledge":
                raise ValueError(f"No runtime implementation for {classifier}")
            continue
        package = by_name[package_name]
        machine = package.public_implementations[
            f"{classifier}.{part.component_implementation}"
        ].behavior
        features = package.public_types[classifier].features
        role, dispatch, sends = callbacks(machine, features, classifier)
        roles.append(role)
        lines = header.copy()
        lines.extend(["", "", f"class {role}(MapleNode):",
                      "    def register_callbacks(self):"])
        for event, (_, method) in dispatch.items():
            sources = {c.source.feature for c in process.connections if c.kind == "port"
                       and c.destination.component == instance and c.destination.feature == event}
            if sources != {event}:
                raise ValueError(f"Expected a matching rpclpy topic for {instance}.{event}")
            lines.append(f'        self.register_event_callback(event_key="{event}", callback=self.{method})')
        lines.append("")
        for event in sorted(sends):
            lines.append(f'    {event} = partialmethod(emit, "{event}")')
        files[f"{role.lower()}.py"] = "\n".join(lines) + "\n"
    imports = [f"    from ..{role.lower()} import {role}" for role in roles]
    files["__init__.py"] = "\n".join([
        header[0], "", "", "def node_types():", *imports, "", "    return " + ", ".join(roles), "",
    ])
    return files
