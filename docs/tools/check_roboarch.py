"""Run native RoboArch MAPLE-K generation and check the deployed RoboChart refinement."""
import argparse
from collections import defaultdict
import difflib
import os
from pathlib import Path
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from robotransform.robochart.parser import parse_robochart
from robotransform.robochart.convert import generate_aadl_model

ROOT = Path(__file__).resolve().parents[2]
ARCH = ROOT / "models/roboarch"


def native_export(installation, source, output):
    plugins = installation / "plugins"
    with tempfile.TemporaryDirectory() as temp:
        rules = Path(temp)
        for pattern, prefix in [("circus.robocalc.roboarch.epsilon_*.jar", "erules/"),
                                ("circus.robocalc.robochart.textual_*.jar", "lib/robochart/")]:
            jar, = plugins.glob(pattern)
            with ZipFile(jar) as archive:
                archive.extractall(rules, [n for n in archive.namelist() if n.startswith(prefix)])
        jars = [str(p.resolve()) for p in sorted(plugins.glob("*.jar"))
                if ".source_" not in p.name and not p.name.startswith(
                    ("org.antlr.runtime_4", "org.eclipse.jdt.core.compiler.batch"))]
        # An argument file keeps the Eclipse classpath within OS command-line limits.
        argfile = rules / "java.args"
        argfile.write_text('-cp\n"' + os.pathsep.join(jars).replace("\\", "/") + '"\n')
        output.mkdir(parents=True, exist_ok=True)
        subprocess.run(["java", "@" + str(argfile), str(Path(__file__).with_name("ExportRoboArch.java")),
                        str(source), str(rules), str(output)], check=True)


def element_ref(root, fragment):
    """Resolve the containment indexes used by EMF in this export."""
    for tag, index in re.findall(r"@(\w+)\.(\d+)", fragment):
        root = root.findall(tag)[int(index)]
    return root


def package(name, imports, declaration, lines):
    return "\n".join([f"package {name}", "", *(f"import {n}::*" for n in imports),
                      "", declaration + " {", *("    " + line for line in lines), "}", ""])


def refine(native, components):
    types = ET.parse(native / "Types.xmi").getroot()
    top = ET.parse(native / "ScrewDetection.xmi").find(".//modules")
    controller = ET.parse(native / "Adaptation.xmi").find("controllers")
    system = top.get("name")
    layer = controller.get("name")
    nodes = top.findall("nodes")
    platform = next(n for n in nodes if n.find("ref") is None)
    robot = platform.get("name")
    packages = {}

    def service_name(ref):
        return element_ref(types, ref.attrib["href"]).attrib["name"]

    services = [service_name(e) for e in platform.findall("pInterfaces")]
    roles = ("Monitor", "Analyse", "Plan", "Legitimate", "Execute")
    parts = {s.find("ref").attrib["href"].split(".xmi")[0] for s in controller.findall("machines")}
    if parts != {f"{layer}_{r}" for r in [*roles, "Knowledge"]}:
        raise ValueError(f"Native MAPLE-K machine set differs: {sorted(parts)}")

    records = {t.attrib["name"] for t in types.findall("types")}
    definitions = []
    for t in types.findall("types"):
        name = t.attrib["name"]
        if not t.findall("fields"):
            definitions.append("type " + name)
            continue
        definitions.append("record " + name + " {")
        for field in t.findall("fields"):
            ref = field.find("type")
            target = (element_ref(types, ref.attrib["ref"]).attrib["name"] if "ref" in ref.attrib
                      else ref.find("ref").attrib["href"].split("/")[-1])
            definitions.append(f'    {field.attrib["name"]} : {target}')
        definitions.append("}")
    adapters = ["Camera", "RobotTelemetry", "Detector"]
    for interface in types.findall("interfaces"):
        name = interface.attrib["name"]
        if name in services or name in adapters or name == "PendantServices":
            definitions.extend(["interface " + name + " {",
                                *(f'    {op.attrib["name"]}()' for op in interface.findall("operations")), "}"])
    packages["Types"] = "package Types\n\n" + "\n".join(definitions) + "\n"

    edges = []
    boundary = []
    for edge in top.findall("connections"):
        if edge.get("async") != "true":
            raise ValueError("The deployment expects asynchronous platform connections")
        ends = []
        for side in ("from", "to"):
            part = element_ref(top, edge.attrib[side].split("/@modules.0")[-1])
            href = edge.find("e" + side).attrib["href"]
            owner = types if href.startswith("Types.") else controller
            fragment = href.split("/@controllers.0")[-1]
            event = element_ref(owner, fragment).attrib["name"]
            ends.append(("adapt" if part is not platform else robot, event))
        (a, source), (b, dest) = ends
        edges.append(f"connection {a} on {source} to {b} on {dest} (_async)")
        boundary.append(source if a == robot else dest)
    provided = ["provides " + s for s in services]
    events = ["event " + e for e in boundary]
    packages[system] = package(system, ["Types", layer], "module " + system,
                               ["cref adapt = " + layer, "robotic platform " + robot + " {",
                                *("    " + x for x in provided + events), "}", *edges])

    knowledge = []
    wiring = []
    consumers = defaultdict(list)
    publications = []
    instances = []
    machines = []
    # Native role declarations constrain the more detailed callback refinements.
    datasets = {"Monitor": "RecordedData", "Analyse": "AnalysisResults",
                "Plan": "PlanData", "Legitimate": "VerificationInfo"}
    for role in roles:
        name = layer + "_" + role
        machines.append(name)
        instance = role.lower() + "_node"
        instances.append(f"sref {instance} = {name}")
        path = components / (name + ".rct")
        model = parse_robochart(path)
        chart, = model.machines
        if str(chart.name) != name or str(model.name) != name:
            raise ValueError(f"{path}: expected state machine {name}")
        converted = generate_aadl_model(model)[0]
        behavior = converted.public_implementations[name + ".impl"].behavior
        # AADL numbers the non-initial transitions in declaration order.
        labels = ["initialise", *(f"t{i}" for i in range(len(behavior.transitions)))]
        if [t.name for t in chart.transitions] != labels:
            raise ValueError(f"{path}: transition names must match the AADL trace IDs {labels}")
        triggers = {event for t in behavior.transitions if t.guard for event in t.guard.dispatch_events}
        sends = {action.port for t in behavior.transitions for action in t.actions}
        events_used = {str(e.name) for e in chart.events if e.type is None}
        if events_used != triggers | sends:
            raise ValueError(f"Event declarations disagree with transitions in {name}")
        if role in datasets:
            interface = f"{layer}_{datasets[role]}_events"
            declared = {element_ref(types, ref.attrib["ref"]).attrib["name"]
                        for ref in types.findall(f"interfaces[@name='{interface}']/events/type")}
            writes = {str(e.type) for e in chart.events if str(e.name).startswith("write_")}
            if not declared or not declared <= writes:
                raise ValueError(f"{name}: native data disagree with writes: {declared - writes}")
            if role == "Monitor":
                processed = ET.parse(native / f"{name}.xmi").find("machines/events[@name='processedData']/type/ref")
                if element_ref(types, processed.attrib["href"]).attrib["name"] not in declared:
                    raise ValueError(f"{name}: processed data are missing from recorded data")
        for owner, interface, ports in (("Monitor", "Inputs", triggers), ("Execute", "Outputs", sends)):
            if role == owner:
                native_ports = types.findall(f"interfaces[@name='{layer}_{interface}']/events")
                if {e.attrib["name"] for e in native_ports} != ports:
                    raise ValueError(f"{name}: native {interface} disagree with callback")
        for event in chart.events:
            topic = str(event.name)
            if topic in triggers:
                consumers[topic].append(instance)
            if topic in sends:
                publications.append((instance, topic))
        for event in chart.events:
            if event.type is None:
                continue
            port, key = str(event.name), str(event.type)
            mode = port.split("_", 1)[0]
            if mode not in ("read", "write") or key not in records or port != f"{mode}_{key}":
                raise ValueError(f"{name}: unknown Knowledge access {port} : {key}")
            store = role + "_" + port
            knowledge.append(f"event {store} : {key}")
            a, b = f"{instance} on {port}", f"knowledge on {store}"
            wiring.append(f"connection {b} to {a}" if mode == "read" else f"connection {a} to {b}")
        for interface in chart.requires:
            if str(interface) not in services:
                raise ValueError(f"Platform does not provide {interface}")
        packages[name] = path.read_text()
    store = layer + "_Knowledge"
    packages[store] = package(store, ["Types"], "stm " + store,
                              [*knowledge, "initial start", "state Available {}",
                               "transition initialise { from start to Available }"])
    for event in controller.findall("events"):
        name = event.attrib["name"]
        if name in consumers:
            publications.append((layer, name))
        else:
            consumers[name].append(layer)
    for sender, event in publications:
        if not consumers[event]:
            raise ValueError(f"Unconnected publication {event}")
        wiring.extend(f"connection {sender} on {event} to {target} on {event}" for target in consumers[event])
    packages[layer] = package(layer, ["Types", *machines, store], "controller " + layer,
                              [*("requires " + s for s in services), *events, "sref knowledge = " + store,
                               *instances, *wiring])
    packages["Core"] = package("Core", ["Types"], "controller ScrewDetectionCore",
                               [*provided, "provides PendantServices", *("requires " + a for a in adapters)])
    for a in adapters:
        packages[a + "Adapter"] = package(a + "Adapter", ["Types"], "controller " + a, ["provides " + a])
    pendant = ["requires PendantServices"]
    for event in types.find("interfaces[@name='PendantEvents']").findall("events"):
        declaration = "event " + event.attrib["name"]
        ref = event.find("type")
        if ref is not None:
            declaration += " : " + element_ref(types, ref.attrib["ref"]).attrib["name"]
        pendant.append(declaration)
    packages["Pendant"] = package("Pendant", ["Types"], "controller RobotBridge", pendant)
    packages["Hardware"] = package("Hardware", ["Core", "Pendant", *(a + "Adapter" for a in adapters)], "module Hardware",
                                   ["robotic platform " + robot + " {}", "cref core = ScrewDetectionCore", "cref bridge = RobotBridge",
                                    *(f"cref {a.lower()}_adapter = {a}" for a in adapters)])
    return packages


def tokens(text):
    return re.findall(r'//[^\n]*|"(?:\\.|[^"\\])*"|::|->|\w+|[^\w\s]', text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--robotool", required=True, type=Path, help="Extracted RoboTool installation")
    args = parser.parse_args()
    output = ROOT / "build/roboarch"
    native = output / "native"
    output.mkdir(parents=True, exist_ok=True)
    native_export(args.robotool, ARCH / "ScrewDetection.rac", native)
    packages = refine(native, ARCH / "components")
    refined = output / "robochart"
    refined.mkdir(exist_ok=True)
    reference = ROOT / "models/robochart"
    if set(packages) != {p.stem for p in reference.glob("*.rct")}:
        raise ValueError("Generated and reference package sets differ")
    for name, text in packages.items():
        target = refined / (name + ".rct")
        target.write_text(text, encoding="utf-8", newline="\n")
        expected = tokens((reference / target.name).read_text())
        actual = tokens(text)
        if actual != expected:
            difference = difflib.unified_diff(expected, actual, fromfile="reference", tofile="generated")
            raise ValueError(name + "\n" + "\n".join(difference))
    print(f"Verified all {len(packages)} refined RoboChart packages in {refined}")


if __name__ == "__main__":
    main()
