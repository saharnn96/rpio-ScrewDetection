"""Simulation entry point (composition root).

Wires the MANAGED system with SIMULATED adapters to the MANAGING system
(MAPLE-K nodes) and drives the loop with timed ticks:

    Realization/ManagingSystem/   the five MAPLE-K Nodes + adaptation policy
    Realization/ManagedSystem/    ScrewDetectionCore + Simulated{Camera,RTDE,Detector}

Run:    uv run screw-detection-sim                     (unobserved; redis + dashboard)
        uv run screw-detection-sim --observe OUT       (observed classic reference-journal trial, in-process)
        uv run screw-detection-sim --observe OUT --redis 127.0.0.1:6379

The observed form runs the same loop as one observation-journal trial
(Realization/ManagingSystem/observation_trial.py): the run is created before the nodes
exist, the sensor waits for correlated cycle and adaptation terminal events,
and the trial ends with the journal (`simulation.jsonl`) and a trial record in OUT, or fails. Without --redis it uses in-process Knowledge and
LocalBus; with it, Redis Knowledge and pub/sub. The dashboard is not started
in observed mode.

Nothing here knows about YOLO, RealSense or the UR robot - that's the point
of the split. Swap the sim adapters for the real ones (see `real_main.py`)
to run the same MAPLE-K loop against real hardware.
"""

from contextlib import ExitStack
import logging
import os
import time

from Realization.ManagedSystem.Nodes.ScrewDetectionCore.ScrewDetectionCore import ScrewDetectionCore
from Realization.ManagedSystem.Adapters.sim import (
    SimulatedCamera, SimulatedRTDE, SimulatedDetector,
)
from Realization.ManagingSystem.policy import DEFAULT_ADAPTATION
from Realization.ManagingSystem.Bindings import events
from Realization.ManagingSystem.Bindings.roles import ADAPTATION_CONFIG_KEY
from Realization.ManagingSystem.Messages.messages import ActionCommand, ActiveModel
from Resources.config import load_config
from Resources.deployment import start_core, start_deployment
from Resources.sensor import SensorPublisher


def validate_simulation_profile(config, core):
    """Reject accidental policy/profile drift rather than monitor wrong constants."""
    effective = {**DEFAULT_ADAPTATION, **(config.get(ADAPTATION_CONFIG_KEY) or {})}
    expected = {"entropy_window_size": 10, "entropy_threshold": 0.35,
                "candidate_model_id": 2, "max_replans": 3}
    if effective != expected or tuple(core.adaptive_model_ids()) != (1, 2):
        raise ValueError(f"Simulation checker profile mismatch: {effective}; "
                         f"expected {expected} with adaptive variants (1, 2)")
    return effective


def _simulated_core(out_dir="./_sim_out"):
    camera = SimulatedCamera(drift_after=12, seed=0)
    rtde = SimulatedRTDE()
    detector = SimulatedDetector(model_id=1)
    core = ScrewDetectionCore(camera=camera, rtde=rtde, detector=detector,
                              out_dir=out_dir)
    return core


def observed_main(out, num_ticks=24, redis=None, on_open=None):
    """Run the simulation as one observed trial; return its TrialRecord.

    ``on_open(trial)`` is called once the run exists and before the nodes are
    built, so a live checker can be attached to its namespace and epoch."""
    from Realization.ManagingSystem.observation_trial import (
        ObservedTrial, TrialFailed, driver_config, fresh_namespace, trial_config)

    logging.basicConfig(level=logging.WARNING)
    core = _simulated_core(os.path.join(out, "_sim_out"))
    config = load_config()
    print("Checker profile:", validate_simulation_profile(config, core))
    trial_cfg = trial_config(config, namespace=fresh_namespace("screw-simulation"),
                             transport="redis" if redis else "local", redis=redis)
    trial = ObservedTrial.open(trial_cfg, out, "simulation")
    try:
        with ExitStack() as resources:
            if on_open is not None:
                on_open(trial)
            start_core(resources, core, trial_cfg)
            trial.build()
            sensor = SensorPublisher(driver_config(trial_cfg), verbose=False)
            resources.callback(sensor.shutdown)
            sensor.start()
            for _ in range(num_ticks):
                sensor.emit(detection_type="pc_screen", tcp_pose=None)
                sensor.wait_idle(failed=trial.failures)
    except BaseException as exc:
        failures = trial.failures()
        trial.abandon()
        raise TrialFailed(f"simulation failed ({type(exc).__name__})", failures) from exc
    record = trial.finish({"name": "simulation", "ticks": num_ticks,
                           "final_model": sensor.active_model})
    print(f"Journal {record.journal_file}: {record.record_count} records, "
          f"sha256 {record.sha256}")
    return record


def main(num_ticks=24, interval=0.05):
    # Node loggers ship to redis for the dashboard (config.yaml logger_type);
    # a root handler keeps them visible on the terminal too via propagation.
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    print("=" * 78)
    print("Screw-detection MAPLE-K simulation  (rpclpy + redis)")
    print("=" * 78)

    # --- MANAGED system: simulated adapters + core --------------------------
    core = _simulated_core()

    # --- MANAGING system: MAPLE-K nodes --------------------------------------
    config = load_config()
    # The monitored deterministic profile uses the configured N=10, threshold=.35.
    print("Checker profile:", validate_simulation_profile(config, core))
    with ExitStack() as resources:
        sensor = start_deployment(resources, core, config)

        print(f"\nDriving {events.SENSOR_DATA_RECEIVED} ticks (lighting goes dim at tick 12)...\n")
        for tick in range(num_ticks):
            print(f"\n---------- tick {tick:02d} ----------")
            sensor.emit(detection_type="pc_screen", tcp_pose=None)
            sensor.wait_idle()
            time.sleep(interval)

        print("\n" + "=" * 78)
        print(f"Simulation finished. Final deployed model id = {sensor.read_knowledge(ActiveModel).model_id}")
        last_cmd = sensor.read_knowledge(ActionCommand)
        if last_cmd and last_cmd.command:
            print(f"Last action: {last_cmd.command} -> model {last_cmd.model_id} @ {last_cmd.timestamp}")
        print("=" * 78)


def cli():
    import argparse

    parser = argparse.ArgumentParser(description="Screw-detection MAPLE-K simulation")
    parser.add_argument("--ticks", type=int, default=24)
    parser.add_argument("--observe", metavar="OUT",
                        help="run one observed trial into the new directory OUT")
    parser.add_argument("--redis", metavar="HOST:PORT",
                        help="observed trial on Redis Knowledge and pub/sub")
    args = parser.parse_args()
    if args.observe:
        redis = None
        if args.redis:
            host, port = args.redis.rsplit(":", 1)
            redis = {"host": host, "port": int(port), "db": 0}
        os.makedirs(args.observe)
        observed_main(args.observe, args.ticks, redis)
    else:
        main(args.ticks)


if __name__ == "__main__":
    cli()
