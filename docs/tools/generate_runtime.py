"""Generate rpclpy callback bindings and YAML wiring from the AADL deployment."""
import ast
import re
from textwrap import indent

import yaml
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


def decisions(machine, guard_names):
    """Compile decision states into uniquely named functions in guards.py."""
    variables = [v.name for v in machine.variables]
    states = dict.fromkeys(t.source for t in machine.transitions
                           if isinstance(t.guard, ElseGuard) or getattr(t.guard, "condition", None))
    lines = []
    for state in states:
        exits = [t for t in machine.transitions if t.source == state]
        fallback, = [t for t in exits if isinstance(t.guard, ElseGuard)]
        method = re.sub(r"(?<!^)(?=[A-Z])", "_", state).lower()
        if method in guard_names:
            raise ValueError(f"Duplicate generated guard: {method}")
        guard_names.add(method)
        lines.extend(["", "", f"def {method}(*, {', '.join(variables)}):"])
        for t in [*(t for t in exits if t is not fallback), fallback]:
            if t.actions:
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
    return lines


class WiringDumper(yaml.SafeDumper):
    """Keep property lists indented under their YAML keys."""

    def increase_indent(self, flow=False, indentless=False):
        return super().increase_indent(flow, indentless=False)


def port_wiring(features, section):
    """Translate node-side AADL ports to rpclpy properties, retaining deployed QoS."""
    groups = {}
    for category, prefix in (("data", "knowledge"), ("event", "event")):
        for direction in ("in", "out"):
            key = prefix + direction.title()
            previous = section.get(key, {}).get("properties") or []
            qos = {p["property"]["name"]: p["property"].get("QoS", 10) for p in previous}
            entries = []
            for port in features.values():
                if not isinstance(port, Port) or (port.port_category, port.direction) != (category, direction):
                    continue
                if category == "data":
                    name = str(port.data_type).split("::")[-1]
                    topic = "/" + re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()
                else:
                    name = topic = port.name
                entries.append({"property": {
                    "type": category, "name": name, "class": name if category == "data" else "-",
                    "topic": topic, "QoS": qos.get(name, 10),
                }})
            groups[key] = {"properties": entries or None}
    return groups


def render_config(text, interfaces):
    """Replace only marked port declarations, keeping deployment settings verbatim."""
    config = yaml.safe_load(text)
    for role, features in interfaces.items():
        key = f"{role}_Config"
        start = f"  # BEGIN generated wiring: {key}\n"
        end = "  # END generated wiring\n"
        before, marker, rest = text.partition(start)
        _, closing, after = rest.partition(end)
        if not marker or not closing or start in after:
            raise ValueError(f"Expected one generated wiring block for {key}")
        wiring = port_wiring(features, config[key])
        config[key].update(wiring)
        block = yaml.dump(wiring, Dumper=WiringDumper, sort_keys=False)
        text = before + marker + indent(block, "  ") + closing + after
    if yaml.safe_load(text) != config:
        raise ValueError("Check wiring markers: regeneration would alter deployment settings")
    return text


def render_runtime(packages):
    by_name = {package.name: package for package in packages}
    process = by_name["Adaptation"].public_implementations["Adaptation.impl"]
    header = '"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""'
    files = {}
    interfaces = {}
    input_roles = set()
    bindings = []
    guards = [header, "from maplek.bindings import events"]
    guard_names = set()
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
        interfaces[role] = features
        events.update(dispatch)
        events.update(sends)
        guards.extend(decisions(machine, guard_names))
        bindings.extend([
            f'        if only in (None, "{role}"):',
            f'            node = {role}(section(ROLE_CONFIG_KEYS["{role}"]), **node_options)',
            "            nodes.append(node)",
        ])
        for event, (_, method) in dispatch.items():
            sources = [c.source for c in process.connections if c.kind == "port"
                       and c.destination.component == instance and c.destination.feature == event]
            if {source.feature for source in sources} != {event}:
                raise ValueError(f"Expected a matching rpclpy topic for {instance}.{event}")
            if any(source.component is None for source in sources):
                input_roles.add(role)
            bindings.append(f"            subscribe(events.{event.upper()}, node.{method})")
    files["guards.py"] = "\n".join(guards) + "\n"
    files["events.py"] = "\n".join([
        header, "", *(f'{event.upper()} = "{event}"' for event in sorted(events)), "",
    ])
    platform = by_name["Managed_Platform"]
    hardware = platform.public_implementations["Managed_Platform.impl"]
    bridge = hardware.subcomponents["bridge"].component_type
    core = platform.public_types["ScrewDetectionCore"]
    operations = sorted(name for name, feature in core.features.items()
                        if isinstance(feature, SubprogramAccess) and feature.direction == "provides")
    files["services.py"] = "\n".join([
        header, "", *(f'{name.upper()} = "{name}"' for name in operations),
        "", "OPERATIONS = frozenset({", *(f"    {name.upper()}," for name in operations),
        "})", "",
    ])
    files["__init__.py"] = header + "\n"
    if len(input_roles) != 1:
        raise ValueError(f"Expected one role receiving external events, got {sorted(input_roles)}")
    input_role, = input_roles
    roles = tuple(interfaces)
    files["roles.py"] = "\n".join([
        header, "from uuid import uuid4", "",
        "from maplek.bindings import events",
        *(f"from maplek.{role.lower()} import {role}" for role in roles),
        "from maplek.runtime import shutdown_nodes, subscribe",
        "",
        f"ROLES = {roles!r}",
        'ROLE_CONFIG_KEYS = {role: f"{role}_Config" for role in ROLES}',
        f'INPUT_CONFIG_KEY = ROLE_CONFIG_KEYS["{input_role}"]',
        f'BRIDGE_CONFIG_KEY = "{bridge}_Config"',
        f'ADAPTATION_CONFIG_KEY = "{process.type_name}_Config"',
        "", "",
        "def build_roles(config, *, only=None, run_id=None, **node_options):",
        '    """Construct and wire the roles configured for this process, in model order."""',
        "    if run_id is None:", "        run_id = uuid4().hex", "",
        "    def section(key):",
        '        config[key] = {**(config.get(key) or {}), "run_id": run_id}',
        "        return config[key]", "",
        "    section(BRIDGE_CONFIG_KEY)",
        "    nodes = []", "    try:",
        *bindings,
        "    except BaseException:",
        "        shutdown_nodes(nodes)", "        raise", "    return nodes", "",
    ])
    interfaces[bridge] = platform.public_types[bridge].features
    return files, interfaces
