import multiprocessing
import os
from pathlib import Path
import tempfile
import unittest

from Realization.ManagedSystem.Nodes.ScrewDetectionCore.services import CoreServer
from Realization.ManagingSystem.Bindings.roles import INPUT_CONFIG_KEY, ROLES
from Realization.ManagingSystem.startup import build_nodes
from Realization.ManagingSystem.observation_trial import ObservedTrial, driver_config, fresh_namespace, trial_config
from Resources.config import load_config
from Resources.simulation import SensorPublisher, _simulated_core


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


def serve_role(role, config, run_id, ready, stop):
    node, = build_nodes(config, only=role, run_id=run_id)
    try:
        ready.set()
        if not stop.wait(90):
            raise TimeoutError(f"{role} did not receive shutdown")
    finally:
        node.shutdown()


class ProcessBoundaryTests(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("SD_TEST_REDIS"), "requires a private Redis server")
    def test_separate_role_processes_adapt_the_managed_core(self):
        host, port = os.environ["SD_TEST_REDIS"].rsplit(":", 1)
        config = trial_config(load_config(), namespace=fresh_namespace("split"),
                              transport="redis", redis={"host": host, "port": int(port)})
        ctx = multiprocessing.get_context("spawn")
        stop = ctx.Event()
        with tempfile.TemporaryDirectory() as directory:
            trial = ObservedTrial.open(config, directory)
            section = config[INPUT_CONFIG_KEY]
            # The platform only needs its rpclpy connection and service namespace.
            bus = {"Message_Manager_Config": section["Message_Manager_Config"],
                   "Observation_Config": {"namespace": trial.namespace}}
            workers = []
            resources = [(serve_core, (bus, str(Path(directory) / "frames")))]
            # The supervisor and sensor use the same run ID as the workers.
            section["run_id"] = trial.namespace
            for role in ROLES:
                resources.append((serve_role, (role, config, trial.namespace)))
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
