import multiprocessing
import os
from pathlib import Path
import tempfile
import unittest

from detection.services import CoreServer
from maplek.bindings.roles import build_roles
from maplek.observation_trial import ROLES, ObservedTrial, driver_config, fresh_namespace, trial_config
from screw_app.simulation import SensorPublisher, _load_managing_config, _simulated_core


def serve_core(bus, directory, ready, stop):
    core = _simulated_core(directory)
    server = CoreServer(bus, core).start()
    try:
        ready.set()
        stop.wait(90)
        if core.detector.model_id != 2:
            raise AssertionError("The managed detector did not switch to model 2")
    finally:
        server.shutdown()


def serve_role(role, config, policy, ready, stop):
    node = None

    def create(cls):
        nonlocal node
        if cls.__name__ != role:
            return None
        node = cls(config)
        for name, value in policy.items():
            if hasattr(type(node), name):
                setattr(node, name, value)
        return node

    try:
        build_roles(create)
        node.start()
        ready.set()
        if not stop.wait(90):
            raise TimeoutError(f"{role} did not receive shutdown")
    finally:
        if node is not None:
            node.shutdown()


class ProcessBoundaryTests(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("SD_TEST_REDIS"), "requires a private Redis server")
    def test_separate_role_processes_adapt_the_managed_core(self):
        host, port = os.environ["SD_TEST_REDIS"].rsplit(":", 1)
        config = trial_config(_load_managing_config(), namespace=fresh_namespace("split"),
                              transport="redis", redis={"host": host, "port": int(port)})
        ctx = multiprocessing.get_context("spawn")
        stop = ctx.Event()
        with tempfile.TemporaryDirectory() as directory:
            trial = ObservedTrial.open(config, directory)
            section = config["Monitor_Config"]
            # The platform only needs its rpclpy connection and service namespace.
            bus = {"Message_Manager_Config": section["Message_Manager_Config"],
                   "Observation_Config": {"namespace": trial.namespace}}
            workers = []
            resources = [(serve_core, (bus, str(Path(directory) / "frames")))]
            for role in ROLES:
                section = config[f"{role}_Config"]
                section["run_id"] = trial.namespace
                resources.append((serve_role, (role, section, config["Adaptation_Config"])))
            sensor = None
            try:
                for target, args in resources:
                    ready = ctx.Event()
                    process = ctx.Process(target=target, args=(*args, ready, stop))
                    process.start()
                    workers.append((process, ready))
                for process, ready in workers:
                    self.assertTrue(ready.wait(30), f"Worker {process.pid} failed to start")
                sensor = SensorPublisher(driver_config(config))
                sensor.start()
                for _ in range(24):
                    sensor.emit("pc_screen", tcp_pose=None)
                    sensor.wait_idle(failed=trial.failures)
                self.assertEqual(sensor.active_model, 2)
            except BaseException:
                trial.abandon()
                raise
            finally:
                if sensor is not None:
                    sensor.shutdown()
                stop.set()
                for process, _ in workers:
                    process.join(12)
                    if process.is_alive():
                        process.terminate()
                        process.join()
            record = trial.finish({"ticks": 24})
            for process, _ in workers:
                self.assertEqual(process.exitcode, 0)
            self.assertGreater(record.record_count, 0)
