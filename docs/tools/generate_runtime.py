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
    uses_events = False
    for state in states:
        exits = [t for t in machine.transitions if t.source == state]
        fallback, = [t for t in exits if isinstance(t.guard, ElseGuard)]
        method = re.sub(r"(?<!^)(?=[A-Z])", "_", state).lower()
        lines.extend(["", "", f"def {method}(*, {', '.join(variables)}):"])
        for t in [*(t for t in exits if t is not fallback), fallback]:
            if t.actions:
                uses_events = True
                result = f"events.{t.actions[0].port.upper()}"
            else:
                result = repr(t.destination)
            if t is fallback:
                lines.append(f"    return {result}")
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
            lines.extend([f"    if {ast.unparse(tree)}:", f"        return {result}"])
    return lines, uses_events


def service_constants(features):
    return [f'{name.upper()} = "{name}"' for name, feature in features.items()
            if isinstance(feature, SubprogramAccess) and feature.direction == "requires"]


def render_runtime(packages):
    by_name = {package.name: package for package in packages}
    process = by_name["Adaptation"].public_implementations["Adaptation.impl"]
    header = '"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""'
    files = {}
    roles = []
    bindings = []
    system = by_name["ScrewDetection"].public_types["ScrewDetection"]
    events = {name for name, feature in system.features.items()
              if isinstance(feature, Port) and feature.port_category == "event"}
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
        events.update(dispatch)
        events.update(sends)
        guards, uses_events = decisions(machine)
        lines = [header]
        if uses_events:
            lines.append("from maplek.bindings import events")
        lines.extend(["", *service_constants(features), *guards])
        bindings.extend([
            f'        if only in (None, "{role}"):',
            f'            node = {role}(section("{role}_Config"), **node_options)',
            "            nodes.append(node)",
        ])
        for event, (_, method) in dispatch.items():
            sources = {c.source.feature for c in process.connections if c.kind == "port"
                       and c.destination.component == instance and c.destination.feature == event}
            if sources != {event}:
                raise ValueError(f"Expected a matching rpclpy topic for {instance}.{event}")
            bindings.append(f"            subscribe(events.{event.upper()}, node.{method})")
        files[f"{role.lower()}.py"] = "\n".join(lines) + "\n"
    files["events.py"] = "\n".join([
        header, "", *(f'{event.upper()} = "{event}"' for event in sorted(events)), "",
    ])
    platform = by_name["Managed_Platform"]
    bridge = platform.public_types["RobotBridge"]
    lines = [header, "", *service_constants(bridge.features)]
    files["pendant.py"] = "\n".join(lines) + "\n"
    core = platform.public_types["ScrewDetectionCore"]
    operations = sorted(name for name, feature in core.features.items()
                        if isinstance(feature, SubprogramAccess) and feature.direction == "provides")
    files["services.py"] = "\n".join([header, "", "OPERATIONS = frozenset({",
                                      *(f'    "{name}",' for name in operations), "})", ""])
    files["__init__.py"] = header + "\n"
    files["roles.py"] = "\n".join([
        header, "from uuid import uuid4", "",
        "from maplek.bindings import events",
        *(f"from maplek.{role.lower()} import {role}" for role in roles),
        "from maplek.runtime import shutdown_nodes, subscribe",
        "", "",
        "def build_roles(config, *, only=None, run_id=None, **node_options):",
        '    """Construct and wire the roles configured for this process, in model order."""',
        "    if run_id is None:", "        run_id = uuid4().hex", "",
        "    def section(key):",
        '        config[key] = {**(config.get(key) or {}), "run_id": run_id}',
        "        return config[key]", "",
        '    section("RobotBridge_Config")',
        "    nodes = []", "    try:",
        *bindings,
        "    except BaseException:",
        "        shutdown_nodes(nodes)", "        raise", "    return nodes", "",
    ])
    return files
