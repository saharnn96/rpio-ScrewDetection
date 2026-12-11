"""Generate rpclpy callback bindings from the deployed Adaptation process."""
import ast
import re

from robotransform.aadl.model import ElseGuard, Port, Send, SubprogramAccess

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


def decisions(machine):
    """Compile the guarded exits of each decision state into a callback method."""
    variables = [v.name for v in machine.variables]
    states = dict.fromkeys(t.source for t in machine.transitions
                           if isinstance(t.guard, ElseGuard) or getattr(t.guard, "condition", None))
    lines = []
    for state in states:
        exits = [t for t in machine.transitions if t.source == state]
        fallback, = [t for t in exits if isinstance(t.guard, ElseGuard)]
        method = re.sub(r"(?<!^)(?=[A-Z])", "_", state).lower()
        lines.extend(["", "    @staticmethod", f"    def {method}(*, {', '.join(variables)}):"])
        for t in [*(t for t in exits if t is not fallback), fallback]:
            result = t.actions[0].port if t.actions else t.destination
            if t is fallback:
                lines.append(f"        return {result!r}")
                continue
            expr = t.guard.condition.replace("/\\", " and ").replace("\\/", " or ")
            tree = ast.parse(expr.strip(), mode="eval")
            for node in ast.walk(tree):
                if not isinstance(node, (ast.Expression, ast.BoolOp, ast.And, ast.Or, ast.UnaryOp,
                                         ast.Not, ast.Compare, ast.Lt, ast.LtE, ast.Gt, ast.GtE,
                                         ast.Name, ast.Load, ast.Constant)):
                    raise ValueError(f"Unsupported guard in {state}: {expr}")
                if isinstance(node, ast.Name) and node.id not in variables:
                    raise ValueError(f"Unknown guard input: {node.id}")
            lines.extend([f"        if {ast.unparse(tree)}:", f"            return {result!r}"])
    return lines


def render_runtime(packages):
    by_name = {package.name: package for package in packages}
    process = by_name["Adaptation"].public_implementations["Adaptation.impl"]
    header = [
        '"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""',
        "from functools import partialmethod",
        "",
        "from maplek.correlation import emit",
        "from maplek.runtime import MapleNode",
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
        lines.append("")
        for name, feature in features.items():
            if isinstance(feature, SubprogramAccess) and feature.direction == "requires":
                lines.append(f'    request_{name} = partialmethod(MapleNode.call_service, "{name}")')
        lines.extend(decisions(machine))
        files[f"{role.lower()}.py"] = "\n".join(lines) + "\n"
    platform = by_name["Managed_Platform"]
    bridge = platform.public_types["RobotBridge"]
    lines = [header[0], header[1], "", header[-1], "", "", "class Pendant(MapleNode):"]
    for name, feature in bridge.features.items():
        if isinstance(feature, SubprogramAccess) and feature.direction == "requires":
            lines.append(f'    request_{name} = partialmethod(MapleNode.call_service, "{name}")')
    files["pendant.py"] = "\n".join(lines) + "\n"
    core = platform.public_types["ScrewDetectionCore"]
    operations = sorted(name for name, feature in core.features.items()
                        if isinstance(feature, SubprogramAccess) and feature.direction == "provides")
    files["services.py"] = "\n".join([header[0], "", "OPERATIONS = frozenset({",
                                      *(f'    "{name}",' for name in operations), "})", ""])
    imports = [f"    from maplek.{role.lower()} import {role}" for role in roles]
    files["__init__.py"] = "\n".join([
        header[0], "", "", "def node_types():", *imports, "", "    return " + ", ".join(roles), "",
    ])
    return files
