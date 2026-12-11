"""Simulation entry point (composition root).

Wires the MANAGED system with SIMULATED adapters to the MANAGING system
(MAPLE-K nodes) and drives the loop with timed ticks:

    maplek/   the five MAPLE-K Nodes + adaptation policy
    detection/    ScrewDetectionCore + Simulated{Camera,RTDE,Detector}

Run:    uv run screw-detection-sim                     (unobserved; redis + dashboard)
        uv run screw-detection-sim --observe OUT       (observed classic reference-journal trial, in-process)
        uv run screw-detection-sim --observe OUT --redis 127.0.0.1:6379

The observed form runs the same loop as one observation-journal trial
(maplek/observation_trial.py): the run is created before the nodes
exist, the sensor waits for correlated cycle and adaptation terminal events,
and the trial ends with the journal (`simulation.jsonl`) and a trial record in OUT, or fails. Without --redis it uses in-process Knowledge and
LocalBus; with it, Redis Knowledge and pub/sub. The dashboard is not started
in observed mode.

Nothing here knows about YOLO, RealSense or the UR robot - that's the point
of the split. Swap the sim adapters for the real ones (see `real_main.py`)
to run the same MAPLE-K loop against real hardware.
"""

from contextlib import ExitStack
import json
import logging
import os
from importlib.resources import files
import time

from detection.services import CoreServer
from detection.core import ScrewDetectionCore
from detection.adapters.sim import (
    SimulatedCamera, SimulatedRTDE, SimulatedDetector,
)
from maplek.nodes import Node, build_nodes, start_dashboard, DEFAULT_ADAPTATION
from maplek.messages import ActionCommand, ActiveModel
from maplek import correlation as corr
import threading



# ---------------------------------------------------------------------------
# Fake "sensor" that pumps the loop.
#
# In real deployment the UR robot's XMLRPC call plays this role - see
# `bridge.py` for the RobotBridge. In sim, we just emit sensor_data_received
# events on a fixed cadence.
# ---------------------------------------------------------------------------
class SensorPublisher(Node):
    def __init__(self, config=None, verbose=True):
        super().__init__(config=config, verbose=verbose)
        self._name = "Sensor"
        self.run_id = (config or {}).get("run_id") or corr.uuid.uuid4().hex
        self._cycles = {}
        self._terminals = {}
        self._lock = threading.Lock()
        self.active_model = 1
        self.register_event_callback(event_key="cycle_completed", callback=self._finish)
        for topic in ("plan_executed", "adaptation_aborted"):
            self.register_event_callback(event_key=topic, callback=self._finish_episode)

    def _finish(self, msg):
        data = json.loads(msg) if isinstance(msg, str) else msg
        with self._lock:
            if data.get("run_id") == self.run_id and data.get("cycle_id") in self._cycles:
                self._cycles[data["cycle_id"]] = data.get("episode_id", "")

    def _finish_episode(self, msg):
        data = json.loads(msg) if isinstance(msg, str) else msg
        with self._lock:
            if data.get("run_id") == self.run_id and data.get("cycle_id") in self._cycles:
                self._terminals[(data["cycle_id"], data["episode_id"])] = data.get("model_id")

    def emit(self, detection_type, tcp_pose):
        payload = corr.identity(run_id=self.run_id, cycle_id=corr.uuid.uuid4().hex)
        with self._lock:
            self._cycles[payload["cycle_id"]] = None
        corr.emit(self, "sensor_data_received", payload,
                  detection_type=detection_type, tcp_pose=tcp_pose)
        return payload["cycle_id"]

    def wait_idle(self, timeout=125.0, failed=None, retry_held=None):
        """Wait for cycle completion and, if requested, its matching terminal event."""
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            failures = failed() if failed is not None else []
            if failures:
                raise RuntimeError(f"the managing system failed: {failures}")
            with self._lock:
                for cycle, episode in tuple(self._cycles.items()):
                    if episode == "" or (cycle, episode) in self._terminals:
                        model = self._terminals.get((cycle, episode))
                        if model is not None:
                            self.active_model = model
                        del self._cycles[cycle]
                        self._terminals = {key: value for key, value in self._terminals.items() if key[0] != cycle}
                if not self._cycles:
                    return
                if all(value is not None for value in self._cycles.values()) and retry_held and retry_held():
                    return
            time.sleep(0.01)
        raise TimeoutError("MAPLE-K cycle/episode did not terminate")


def _load_managing_config():
    try:
        import yaml
        cfg_path = files("maplek").joinpath("config.yaml")
        if os.path.exists(cfg_path):
            with open(cfg_path) as f:
                return yaml.safe_load(f) or {}
    except Exception as exc:
        print(f"(maplek/config.yaml not loaded: {exc})")
    return {}


def validate_simulation_profile(config, core):
    """Reject accidental policy/profile drift rather than monitor wrong constants."""
    effective = {**DEFAULT_ADAPTATION, **(config.get("Adaptation_Config") or {})}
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
    from maplek.observation_trial import (
        ObservedTrial, TrialFailed, driver_config, fresh_namespace, trial_config)

    logging.basicConfig(level=logging.WARNING)
    core = _simulated_core(os.path.join(out, "_sim_out"))
    config = _load_managing_config()
    print("Checker profile:", validate_simulation_profile(config, core))
    trial_cfg = trial_config(config, namespace=fresh_namespace("screw-simulation"),
                             transport="redis" if redis else "local", redis=redis)
    trial = ObservedTrial.open(trial_cfg, out, "simulation")
    server = CoreServer(trial_cfg["Monitor_Config"], core)
    sensor = None
    try:
        if on_open is not None:
            on_open(trial)
        server.start()
        trial.build(build_nodes)
        sensor = SensorPublisher(driver_config(trial_cfg), verbose=False)
        sensor.start()
        for _ in range(num_ticks):
            sensor.emit(detection_type="pc_screen", tcp_pose=None)
            sensor.wait_idle(failed=trial.failures)
    except BaseException as exc:
        failures = trial.failures()
        trial.abandon()
        raise TrialFailed(f"simulation failed ({type(exc).__name__})", failures) from exc
    finally:
        server.shutdown()
        if sensor is not None:
            sensor.shutdown()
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
    config = _load_managing_config()
    # The monitored deterministic profile uses the configured N=10, threshold=.35.
    print("Checker profile:", validate_simulation_profile(config, core))
    with ExitStack() as resources:
        server = CoreServer(config["Monitor_Config"], core).start()
        resources.callback(server.shutdown)
        for node in build_nodes(config):
            resources.callback(node.shutdown)
        sensor = SensorPublisher(config.get("Monitor_Config"))
        resources.callback(sensor.shutdown)
        sensor.start()

        start_dashboard(host="127.0.0.1", port=8050, debug=False, start_trust=True)

        print("\nDriving sensor_data_received ticks (lighting goes dim at tick 12)...\n")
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
