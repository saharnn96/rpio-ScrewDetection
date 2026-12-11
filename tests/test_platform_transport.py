import multiprocessing
import os
from pathlib import Path
import tempfile
import unittest

from detection.services import CoreServer
from maplek.nodes import build_nodes
from maplek.observation_trial import ObservedTrial, driver_config, fresh_namespace, trial_config
from screw_app.simulation import SensorPublisher, _load_managing_config, _simulated_core


def serve_core(bus, directory, ready, stop, result):
    core = _simulated_core(directory)
    server = CoreServer(bus, core).start()
    try:
        ready.set()
        stop.wait(90)
        result.put(core.detector.model_id)
    finally:
        server.shutdown()


class ProcessBoundaryTests(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("SD_TEST_REDIS"), "requires a private Redis server")
    def test_simulator_can_adapt_a_core_in_another_process(self):
        host, port = os.environ["SD_TEST_REDIS"].rsplit(":", 1)
        config = trial_config(_load_managing_config(), namespace=fresh_namespace("split"),
                              transport="redis", redis={"host": host, "port": int(port)})
        ctx = multiprocessing.get_context("spawn")
        ready, stop, result = ctx.Event(), ctx.Event(), ctx.Queue()
        with tempfile.TemporaryDirectory() as directory:
            trial = ObservedTrial.open(config, directory)
            section = config["Monitor_Config"]
            # The platform only needs its rpclpy connection and service namespace.
            bus = {"Message_Manager_Config": section["Message_Manager_Config"],
                   "Observation_Config": {"namespace": trial.namespace}}
            process = ctx.Process(target=serve_core, args=(
                bus, str(Path(directory) / "frames"), ready, stop, result))
            process.start()
            sensor = None
            try:
                self.assertTrue(ready.wait(15))
                trial.build(build_nodes)
                sensor = SensorPublisher(driver_config(config))
                sensor.start()
                for _ in range(24):
                    sensor.emit("pc_screen", tcp_pose=None)
                    sensor.wait_idle(failed=trial.failures)
                record = trial.finish({"ticks": 24})
                self.assertGreater(record.record_count, 0)
            except BaseException:
                trial.abandon()
                raise
            finally:
                if sensor is not None:
                    sensor.shutdown()
                stop.set()
                process.join(10)
                if process.is_alive():
                    process.terminate()
                    process.join()
            self.assertEqual(process.exitcode, 0)
            self.assertEqual(result.get(timeout=2), 2)
            result.close()
