"""Generate Python bindings and rpclpy wiring from the AADL deployment."""
import ast
from collections import defaultdict
import json
import re

from robotransform.aadl.model import ElseGuard, Port, Send, SubprogramAccess
from trace_journal import model_digest

# AADL entry state -> handwritten rpclpy node and callback in src/maplek/.
# The model supplies the triggers, publications, instances and their order.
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
    (role, method), = set(dispatch.values())
    return role, method, dispatch.keys(), sends


def snake_case(name):
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()


def transition_trace(classifier, instance, machine, role, method):
    """Keep AADL transition identities alongside the callback chosen for dispatch."""
    elements = {}
    for i, t in enumerate(machine.transitions):
        entry = {"source": f"src/maplek/{role.lower()}.py", "callback": f"{role}.{method}",
                 "from": t.source, "to": t.destination}
        if t.guard and t.guard.dispatch_events:
            entry["triggers"] = list(t.guard.dispatch_events)
        elif t.guard:
            entry["guard"] = "else" if isinstance(t.guard, ElseGuard) else t.guard.condition
            entry["decision"] = snake_case(t.source)
        if t.actions:
            entry["publications"] = [action.port for action in t.actions]
        elements[f"{classifier}.impl.t{i}"] = entry
    component = classifier.removeprefix("Adaptation_")
    trace = {
        "schema_version": 3, "aadl_file": f"{classifier}.aadl", "package": classifier,
        "instance": instance, "initial": machine.initial_state,
        "roboarch": f"models/roboarch/components/{component}.rac",
        "refinement": f"models/roboarch/components/{classifier}.rct",
        "robochart": f"models/robochart/{classifier}.rct",
        "elements": elements,
    }
    return json.dumps(trace, indent=2) + "\n"


def remaining_condition(condition, failed):
    """After an early return for P, a later 'not P and Q' only needs Q."""
    if isinstance(condition, ast.BoolOp) and isinstance(condition.op, ast.And):
        first, *rest = condition.values
        if (isinstance(first, ast.UnaryOp) and isinstance(first.op, ast.Not)
                and ast.dump(first.operand) in failed):
            return rest[0] if len(rest) == 1 else ast.BoolOp(op=ast.And(), values=rest)
    return condition


def decisions(machine, guard_names):
    """Compile decision states into uniquely named functions in guards.py."""
    variables = [v.name for v in machine.variables]
    states = dict.fromkeys(t.source for t in machine.transitions
                           if isinstance(t.guard, ElseGuard) or getattr(t.guard, "condition", None))
    lines = []
    for state in states:
        exits = [t for t in machine.transitions if t.source == state]
        fallback, = [t for t in exits if isinstance(t.guard, ElseGuard)]
        method = snake_case(state)
        if method in guard_names:
            raise ValueError(f"Duplicate generated guard: {method}")
        guard_names.add(method)
        lines.extend(["", "", f"def {method}(*, {', '.join(variables)}):"])
        failed = set()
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
            condition = remaining_condition(tree.body, failed)
            lines.extend([f"    if {ast.unparse(condition)}:", f"        return {result}"])
            failed.add(ast.dump(tree.body))
    return lines


PORT_GROUPS = ("knowledgeIn", "knowledgeOut", "eventIn", "eventOut")


def port_wiring(features, definitions):
    """Group a node's ports and share identical definitions across nodes."""
    groups = {group: [] for group in PORT_GROUPS}
    for port in features.values():
        if not isinstance(port, Port):
            continue
        if port.port_category == "data":
            prefix = "knowledge"
            name = str(port.data_type).split("::")[-1]
            topic = snake_case(name)
            symbol = "_" + topic.upper()
            entry = repr({"type": "data", "name": name, "class": name, "topic": "/" + topic})
        elif port.port_category == "event":
            prefix = "event"
            symbol = "_" + port.name.upper()
            event = f"events.{port.name.upper()}"
            entry = f"{{'type': 'event', 'name': {event}, 'class': '-', 'topic': {event}}}"
        else:
            raise ValueError(f"Unsupported port category: {port.port_category}")
        if definitions.setdefault(symbol, entry) != entry:
            raise ValueError(f"Conflicting port definitions for {symbol}")
        groups[prefix + port.direction.title()].append(symbol)
    return groups


def property_builders(max_ports):
    """Emit straight-line constructors so a group visits only its own ports."""
    builders = []
    for size in range(1, max_ports + 1):
        name = f"_ports_{size}"
        builders.append(name)
        args = [f"t{i + 1}" for i in range(size)]
        yield ""
        yield ""
        yield f'def {name}(port, {", ".join(args)}):'
        yield '    return [' + ", ".join(f"port({arg})" for arg in args) + "]"
    yield ""
    yield ""
    yield f'_BUILDERS = ({", ".join(["None", *builders])},)'


def render_wiring(header, wiring):
    """Emit the complete rpclpy layout with deployment-specific QoS lookups."""
    definitions = {}
    max_ports = 0
    body = []
    for role, features in wiring.items():
        groups = port_wiring(features, definitions)
        body.extend(["", "    (", f'        add_node("{role}_Config")'])
        for group, ports in groups.items():
            max_ports = max(max_ports, len(ports))
            args = [f'"{group}"', *ports]
            call = f'        .group({", ".join(args)})'
            if len(call) <= 96:
                body.append(call)
            else:
                body.append("        .group(")
                body.extend(f"            {arg}," for arg in args)
                body.append("        )")
        body.append("    )")

    return "\n".join([
        header, "from maplek.bindings import events", "",
        "# Shared rpclpy properties. Each deployment adds QoS to a fresh copy.",
        *(f"{symbol} = {entry}" for symbol, entry in sorted(definitions.items())),
        *property_builders(max_ports),
        "", "",
        "class _Ports:",
        "    def __init__(self, settings, default):",
        "        self.settings = settings",
        "        self.default = default",
        "        self.groups = {}",
        "",
        "    def group(self, name, *templates):",
        "        count = len(templates)",
        "        if count >= len(_BUILDERS):",
        '            raise ValueError(f"{name} has {count} ports, expected at most {len(_BUILDERS) - 1}")',
        "        overrides = self.settings.get(name) or {}",
        "",
        "        def port(template):",
        '            level = overrides.get(template["name"], self.default)',
        '            return {"property": {**template, "QoS": level}}',
        "",
        "        properties = _BUILDERS[count](port, *templates) if count else None",
        '        self.groups[name] = {"properties": properties}',
        "        return self",
        "", "",
        "def build_wiring(qos=None):",
        '    """Build fresh rpclpy port groups with this deployment\'s QoS settings."""',
        "    qos = qos or {}",
        '    default = qos.get("default", 10)',
        "    wiring = {}",
        "",
        "    def add_node(key):",
        "        ports = _Ports(qos.get(key, {}), default)",
        "        wiring[key] = ports.groups",
        "        return ports",
        *body, "", "    return wiring", "",
    ])


def render_runtime(packages):
    by_name = {package.name: package for package in packages}
    process = by_name["Adaptation"].public_implementations["Adaptation.impl"]
    header = '"""Generated from AADL by docs/tools/check_robochart.py --write-python. Do not edit."""'
    files = {}
    traces = {}
    wiring = {}
    input_roles = set()
    bindings = []
    guards = [header, "from maplek.bindings import events"]
    guard_names = set()
    system = by_name["ScrewDetection"].public_types["ScrewDetection"]
    events = {name for name, feature in system.features.items()
              if isinstance(feature, Port) and feature.port_category == "event"}
    publishers = defaultdict(list)
    for edge in process.connections:
        if edge.kind == "port":
            publishers[edge.destination.component, edge.destination.feature].append(edge.source)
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
        role, method, dispatch, sends = callbacks(machine, features, classifier)
        traces[f"{classifier}.trace.json"] = transition_trace(classifier, instance, machine, role, method)
        wiring[role] = features
        events.update(dispatch)
        events.update(sends)
        guards.extend(decisions(machine, guard_names))
        bindings.extend([
            f'        if only in (None, "{role}"):',
            f'            node = {role}(section(ROLE_CONFIG_KEYS["{role}"]), **node_options)',
            "            nodes.append(node)",
        ])
        for event in dispatch:
            sources = publishers[instance, event]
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
        "", "OPERATIONS = frozenset((", *(f"    {name.upper()}," for name in operations),
        "))", "",
    ])
    files["__init__.py"] = header + "\n"
    if len(input_roles) != 1:
        raise ValueError(f"Expected one role receiving external events, got {sorted(input_roles)}")
    input_role, = input_roles
    roles = tuple(wiring)
    files["roles.py"] = "\n".join([
        header, "from uuid import uuid4", "",
        "from maplek.bindings import events",
        "from maplek.runtime import shutdown_nodes, subscribe",
        "", "# Handwritten rpclpy nodes in model order.",
        *(f"from maplek.{role.lower()} import {role}" for role in roles),
        "",
        f"ROLES = {roles!r}",
        f'MODEL_SHA256 = "{model_digest(traces)}"',
        'ROLE_CONFIG_KEYS = {role: f"{role}_Config" for role in ROLES}',
        f'INPUT_CONFIG_KEY = ROLE_CONFIG_KEYS["{input_role}"]',
        f'BRIDGE_CONFIG_KEY = "{bridge}_Config"',
        f'ADAPTATION_CONFIG_KEY = "{process.type_name}_Config"',
        "", "",
        "def build_roles(config, *, only=None, run_id=None, **node_options):",
        '    """Bind the selected nodes to their modelled triggers before build_nodes starts them."""',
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
    wiring[bridge] = platform.public_types[bridge].features
    files["wiring.py"] = render_wiring(header, wiring)
    return files, traces
