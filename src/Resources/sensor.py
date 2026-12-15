"""Tick source for the simulation and light-box deployments."""
import json
import threading
import time
from uuid import uuid4

from rpclpy.node import Node

from Realization.ManagingSystem import correlation as corr
from Realization.ManagingSystem.Bindings import events
from Realization.ManagingSystem.Bindings.roles import INPUT_CONFIG_KEY


class SensorPublisher(Node):
    CONFIG_KEY = INPUT_CONFIG_KEY

    def __init__(self, config=None, verbose=True):
        super().__init__(config=config, verbose=verbose)
        self._name = "Sensor"
        self.run_id = (config or {}).get("run_id") or uuid4().hex
        self._cycles = {}
        self._terminals = {}
        self._lock = threading.Lock()
        self.active_model = 1
        self.register_event_callback(event_key=events.CYCLE_COMPLETED, callback=self._finish)
        for topic in (events.PLAN_EXECUTED, events.ADAPTATION_ABORTED):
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
        payload = corr.identity(run_id=self.run_id, cycle_id=uuid4().hex)
        with self._lock:
            self._cycles[payload["cycle_id"]] = None
        corr.emit(self, events.SENSOR_DATA_RECEIVED, payload,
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
