"""Export the RoboChart models and apply the screw-detection deployment conventions."""
import argparse
import difflib
import json
from pathlib import Path

from generate_runtime import render_runtime
from robotransform.aadl import model as aadl
from robotransform.aadl.io import dumps_aadl, load_aadl, load_aadl_bundle, render_aadl_bundle
from robotransform.aadl.text import read_package
from robotransform.output import write_generated_files
from robotransform.robochart.convert import generate_aadl_bundle


ROOT = Path(__file__).resolve().parents[2]
MODELS = ROOT / "models"


def export(root, directory):
    write_generated_files(directory, generate_aadl_bundle(root))
    packages, _ = load_aadl_bundle(directory)
    return {package.name: package for package in packages}


def endpoint(component, feature):
    return aadl.ConnectionEndpoint(feature, component)


def connect(implementation, source, destination, kind):
    name = f"{source.to_aadl()}_to_{destination.to_aadl()}".replace(".", "_")
    implementation.connections.append(aadl.Connection(name, source, destination, kind=kind))


def bind_hardware(platform, hardware, system):
    package = aadl.AADLPackage(platform.name)
    package.with_packages.append("messages")
    package.public_types[platform.name] = platform
    implementation = aadl.ComponentImplementation(platform.name + ".impl", "system", platform.name)
    package.public_implementations[implementation.name] = implementation
    controllers = {t.name: t for p in hardware.values() for t in p.public_types.values()
                   if t.category == "process"}
    parts = hardware["Hardware"].public_implementations["Hardware.impl"].subcomponents
    for name, part in parts.items():
        if part.category != "process":
            continue
        component = controllers[part.component_type]
        component.category = part.category = "system"
        implementation.subcomponents[name] = part
        package.public_types[component.name] = component
    core = package.public_types[parts["core"].component_type]
    bridge = package.public_types[parts["bridge"].component_type]
    # RoboTransform flattens interface operations by name. Qualify required
    # adapter operations by provider so detect and get_tcp_pose keep both roles.
    for name, part in implementation.subcomponents.items():
        if name == "core":
            continue
        for service, feature in package.public_types[part.component_type].features.items():
            if name == "bridge" and isinstance(feature, aadl.Port):
                # The pendant faces the system boundary and reads shared Knowledge.
                if feature.data_type:
                    if not service.startswith("read_"):
                        raise ValueError(f"Unexpected pendant Knowledge port: {service}")
                    feature.port_category = "data"
                    feature.direction = "in"
                else:
                    feature.direction = {"in": "out", "out": "in"}[system.features[service].direction]
                continue
            if service not in core.features:
                raise ValueError(f"Core does not declare adapter operation {service}")
            if name == "bridge":
                bridge.features[service].direction = "requires"
                connect(implementation, endpoint("core", service), endpoint(name, service), "access")
                continue
            required = name + "_" + service
            core.features[required] = aadl.SubprogramAccess(required, "requires")
            if service not in platform.features and service not in bridge.features:
                del core.features[service]
            connect(implementation, endpoint(name, service), endpoint("core", required), "access")
    for service in platform.features:
        connect(implementation, endpoint("core", service), endpoint(None, service), "access")
    return package


def refine(packages, hardware):
    root = packages["ScrewDetection"]
    system = root.public_types[root.name]
    top = root.public_implementations[root.name + ".impl"]
    platform = root.public_types.pop("Managed_Platform")
    del root.public_implementations[platform.name + ".impl"]
    platform_part = top.subcomponents.pop(platform.name)
    platform_part.name = "platform"
    platform_part.component_type = platform.name + "::" + platform.name
    top.subcomponents["platform"] = platform_part
    top.subcomponents["adapt"].component_implementation = "impl"
    root.with_packages.append(platform.name)
    for connection in top.connections:
        for end, direction in [(connection.source, "in"), (connection.destination, "out")]:
            if end.component == platform.name:
                feature = platform.features.pop(end.feature)
                feature.direction = direction
                system.features[end.feature] = feature
                end.component = None
    deployed = bind_hardware(platform, hardware, system)
    process = packages["Adaptation"]
    controller = process.public_types[process.name]
    impl = process.public_implementations["Adaptation.impl"]
    for service in platform.features:
        controller.features[service].direction = "requires"
        connect(top, endpoint("platform", service), endpoint("adapt", service), "access")

    # Directed controller connections carry direction even though RoboTransform
    # emits every event as in out. Typed knowledge edges denote store access.
    for edge in impl.connections:
        for end, direction in [(edge.source, "out"), (edge.destination, "in")]:
            if end.component is None:
                controller.features[end.feature].direction = "in" if direction == "out" else "out"
                continue
            part = impl.subcomponents[end.component]
            package_name, classifier = part.component_type.split("::")
            feature = packages[package_name].public_types[classifier].features[end.feature]
            feature.direction = direction
            if feature.data_type:
                feature.port_category = "data"
    for name, part in impl.subcomponents.items():
        package_name, classifier = part.component_type.split("::")
        package = packages[package_name]
        if name == "knowledge":
            # RoboChart requires an initial state; the store is passive here.
            idle = package.public_implementations.pop(classifier + ".impl").behavior
            if len(idle.states) != 1 or idle.transitions:
                raise ValueError("Knowledge has active behaviour")
        else:
            part.component_implementation = "impl"
        for service, feature in package.public_types[classifier].features.items():
            if isinstance(feature, aadl.SubprogramAccess):
                feature.direction = "requires"
                connect(impl, endpoint(None, service), endpoint(name, service), "access")

    records = packages.pop("Types")
    records.name = "messages"
    records.with_packages = ["Base_Types"]
    for record in records.public_types.values():
        for field in record.data_fields:
            if str(field.data_type) == "messages::string":
                field.data_type = "Base_Types::String"
    packages["messages"] = records
    packages[platform.name] = deployed
    return list(packages.values())


def semantic_document(packages):
    # Compare parsed native declarations. Connection labels and independent
    # declaration order are immaterial; retain action order within transitions.
    clean = [read_package(p.to_aadl()) for p in sorted(packages, key=lambda p: p.name)]
    for p in clean:
        p.with_packages.sort()
        for impl in p.public_implementations.values():
            for edge in impl.connections:
                edge.name = f"{edge.source.to_aadl()}_to_{edge.destination.to_aadl()}".replace(".", "_")
            impl.connections.sort(key=lambda edge: edge.name)
    document = json.loads(dumps_aadl(clean))
    # The native declaration reader omits some annex action bodies. Compare
    # their rendered states and transitions as well, preserving action order.
    document["annexes"] = {
        f"{package.name}::{impl.name}": impl.behavior.to_aadl(
            component_type=package.public_types[impl.type_name]
        ).splitlines()
        for package in packages for impl in package.public_implementations.values()
        if impl.behavior is not None
    }
    return json.dumps(document, sort_keys=True, indent=2).splitlines()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "build" / "screw-detection")
    parser.add_argument("--robochart", type=Path, default=MODELS / "robochart",
                        help="Directory holding the logical and hardware RoboChart models")
    parser.add_argument("--write-python", action="store_true",
                        help="Update callback traces, Python bindings and port wiring after validating the AADL")
    args = parser.parse_args()
    output = args.output.resolve()
    if output.is_relative_to(MODELS) or MODELS.is_relative_to(output):
        parser.error("Choose an output directory separate from the source models")
    logical = export(args.robochart / "ScrewDetection.rct", output / "logical")
    hardware = export(args.robochart / "Hardware.rct", output / "hardware")
    packages = refine(logical, hardware)
    refined = output / "aadl"
    files = render_aadl_bundle(packages)
    files["model.aadl.json"] = dumps_aadl(packages)
    write_generated_files(refined, files)
    actual, _ = load_aadl_bundle(refined)
    reference, _ = load_aadl_bundle(MODELS / "aadl")
    diff = list(difflib.unified_diff(semantic_document(reference), semantic_document(actual),
                                     fromfile="reference", tofile="generated", lineterm=""))
    if diff:
        raise SystemExit("\n".join(diff))
    if semantic_document(load_aadl(MODELS / "aadl/model.aadl.json")) != semantic_document(reference):
        raise SystemExit("Reference model.aadl.json differs from the native AADL.")
    files, traces = render_runtime(actual)
    for name, text in traces.items():
        (refined / name).write_text(text, encoding="utf-8", newline="\n")
    bindings = ROOT / "src/Realization/ManagingSystem/Bindings"
    if args.write_python:
        bindings.mkdir(exist_ok=True)
        for name, text in files.items():
            (bindings / name).write_text(text, encoding="utf-8", newline="\n")
        for name, text in traces.items():
            (MODELS / "aadl" / name).write_text(text, encoding="utf-8", newline="\n")
    if traces != {p.name: p.read_text(encoding="utf-8") for p in (MODELS / "aadl").glob("*.trace.json")}:
        raise SystemExit("Transition traces differ from the model. Regenerate with --write-python.")
    print(f"Verified transition traces for {len(traces)} roles.")
    packaged = {p.name: p.read_text(encoding="utf-8") for p in bindings.iterdir()
                if p.suffix in {".py", ".yaml"}}
    if files != packaged:
        raise SystemExit("Packaged bindings differ from the model. Regenerate with --write-python.")
    print("Verified Python callbacks and event and Knowledge wiring.")
    print(f"Equivalent native declarations and behaviour across {len(actual)} AADL packages.")


if __name__ == "__main__":
    main()
