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


def machine(name, declarations, initial, transitions):
    states = dict.fromkeys([initial, *(state for row in transitions for state in row[:2])])
    lines = [*declarations, "initial start", *(f"state {s} {{}}" for s in states),
             f"transition initialise {{ from start to {initial} }}"]
    for index, (a, b, trigger, sends, *note) in enumerate(transitions):
        if note:
            lines.append("// Python branch: " + note[0])
        lines.extend([f"transition t{index} {{", f"    from {a}", f"    to {b}"])
        if trigger:
            lines.append("    trigger " + trigger)
        if sends:
            lines.append("    action " + "; ".join(sends))
        lines.append("}")
    return package(name, ["Types"], "stm " + name, lines)


def read_callback(path):
    model = ET.parse(path).getroot()
    if model.tag != "callback":
        raise ValueError(f"{path}: expected a callback model")
    config = {"initial": model.attrib["initial"]}
    fields = {"event": "events", "read": "reads", "write": "writes", "service": "services"}
    for field in fields.values():
        config[field] = []
    transitions = config["transitions"] = []
    for element in model:
        if element.tag in fields:
            config[fields[element.tag]].append(element.attrib["name"])
        elif element.tag == "transition":
            sends = []
            row = [element.attrib["from"], element.attrib["to"], element.get("on", ""), sends]
            for action in element:
                if action.tag == "publish":
                    sends.append(action.attrib["event"])
                elif action.tag == "branch" and len(row) == 4 and action.text:
                    row.append(action.text)
                else:
                    raise ValueError(f"{path}: unexpected transition element {action.tag}")
            transitions.append(row)
        else:
            raise ValueError(f"{path}: unexpected callback element {element.tag}")
    return config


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
    roles = {}
    for part in ("Monitor", "Analyse", "Plan", "Legitimate", "Execute"):
        roles[part] = read_callback(components / f"{part}.callback.xml")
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
        if name in services or name in adapters:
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
    for role, config in roles.items():
        name = layer + "_" + role
        machines.append(name)
        instance = role.lower() + "_node"
        instances.append(f"sref {instance} = {name}")
        transitions = config["transitions"]
        triggers = {t[2] for t in transitions if t[2]}
        sends = {event for t in transitions for event in t[3]}
        if set(config["events"]) != triggers | sends:
            raise ValueError(f"Event declarations disagree with transitions in {name}")
        decl = []
        for event in config["events"]:
            decl.append("event " + event)
            if event in triggers:
                consumers[event].append(instance)
            if event in sends:
                publications.append((instance, event))
        for mode, keys in [("read", config.get("reads", [])), ("write", config.get("writes", []))]:
            expanded = []
            for key in keys:
                if key.startswith("@"):
                    interface = types.find(f"interfaces[@name='{layer}_{key[1:]}_events']")
                    if interface is None:
                        raise ValueError(f"Missing native Knowledge group {key}")
                    for field in interface.findall("events/type"):
                        expanded.append(element_ref(types, field.attrib["ref"]).attrib["name"])
                else:
                    expanded.append(key)
            for key in expanded:
                if key not in records:
                    raise ValueError(f"Unknown Knowledge record {key}")
                port = mode + "_" + key
                store = role + "_" + port
                decl.append(f"event {port} : {key}")
                knowledge.append(f"event {store} : {key}")
                a, b = f"{instance} on {port}", f"knowledge on {store}"
                wiring.append(f"connection {b} to {a}" if mode == "read" else f"connection {a} to {b}")
        for op in config["services"]:
            if "Service_" + op not in services:
                raise ValueError(f"Platform does not provide {op}")
            decl.append("requires Service_" + op)
        packages[name] = machine(name, decl, config["initial"], transitions)
    store = layer + "_Knowledge"
    packages[store] = machine(store, knowledge, "Available", [])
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
                               [*provided, *("requires " + a for a in adapters)])
    for a in adapters:
        packages[a + "Adapter"] = package(a + "Adapter", ["Types"], "controller " + a, ["provides " + a])
    packages["Hardware"] = package("Hardware", ["Core", *(a + "Adapter" for a in adapters)], "module Hardware",
                                   ["robotic platform " + robot + " {}", "cref core = ScrewDetectionCore",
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
