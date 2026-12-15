"""Run the standard simulation and the three single-frame transition scenarios."""
import argparse
from collections import Counter
from contextlib import ExitStack
import json
from pathlib import Path

from docs.tools.trace_journal import trace_trial
from Realization.ManagingSystem.Bindings import events, services
from Realization.ManagingSystem.Bindings.roles import ADAPTATION_CONFIG_KEY, INPUT_CONFIG_KEY
from Realization.ManagingSystem.observation_trial import ObservedTrial, driver_config, fresh_namespace, trial_config
from Realization.ManagingSystem.transport import service_topic
from Resources import simulation
from Resources.config import load_config


CASES = ("no_candidate", "retry", "redelivery")


def run_case(directory, case):
    """Drive one dim frame through the generated roles on the synchronous rpclpy bus."""
    if case not in CASES:
        raise ValueError(case)
    core = simulation._simulated_core(directory)
    core.camera.drift_after = 0
    if case == "no_candidate":
        core.detector.ADAPTIVE_MODEL_IDS = (1,)
    elif case == "retry":
        core.detector.OPTIMAL_BRIGHTNESS = {1: 150.0, 2: 200.0}
    config = trial_config(load_config(), namespace=fresh_namespace(case))
    config[ADAPTATION_CONFIG_KEY].update(entropy_window_size=1, max_replans=1)
    scenario = {"name": case, "ticks": 1}
    trial = ObservedTrial.open(config, directory, case)
    try:
        with ExitStack() as stack:
            simulation.start_core(stack, core, config)
            trial.build()
            sensor = simulation.SensorPublisher(driver_config(config), verbose=False)
            stack.callback(sensor.shutdown)
            if case == "redelivery":
                validations, requests = [], []
                sensor.register_event_callback(events.PLAN_VALIDATED, validations.append)
                sensor.register_message_callback(service_topic(config[INPUT_CONFIG_KEY]), requests.append)
            sensor.start()
            sensor.emit(detection_type="pc_screen", tcp_pose=None)
            sensor.wait_idle(timeout=10, failed=trial.failures)
            if case == "redelivery":
                wire, = validations
                scenario["redelivery"] = json.loads(wire)["_observation_emission"]
                # Redeliver the original envelope, including its causal identity.
                # The local rpclpy publish returns only after Execute has finished.
                count = len(requests)
                sensor.event_manager.publish(events.PLAN_VALIDATED, wire)
                operations = [json.loads(r)["op"] for r in requests]
                if len(operations) != count or operations.count(services.SWAP_MODEL) != 1:
                    raise ValueError("Expected a single model swap and no core calls on redelivery")
                scenario["core_requests"] = operations
            scenario["final_model"] = sensor.active_model
    except BaseException:
        trial.abandon()
        raise
    return trial.finish(scenario)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    root = parser.parse_args().directory
    root.mkdir(parents=True)
    total = Counter()
    for case in ("simulation", *CASES):
        directory = root / case
        if case == "simulation":
            simulation.observed_main(directory)
        else:
            run_case(directory, case)
        report = trace_trial(directory / f"{case}.trial.json")
        (directory / f"{case}.trace.json").write_text(json.dumps(report, indent=2) + "\n")
        total.update(report["coverage"])
    (root / "coverage.json").write_text(json.dumps(total, indent=2, sort_keys=True) + "\n")
    missed = [name for name, count in total.items() if not count]
    if missed:
        raise SystemExit(f"Unobserved transitions: {missed}")
    print(f"Simulator covered all {len(total)} transitions.")


if __name__ == "__main__":
    main()
