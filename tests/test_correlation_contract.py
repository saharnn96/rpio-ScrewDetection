"""Business contract of the MAPLE-K callbacks on real, unobserved rpclpy nodes.

The five nodes run without ``Observation_Config`` on a private in-process
LocalBus and Knowledge store; a plain recorder node collects every published
payload. Each step starts one role's event listener and publishes its trigger through
rpclpy, so each assertion names exactly one decision.
No Redis or camera is simulated as 'validated'.

The observed journal of the same callbacks is tested by
``test_observation_trials``.

Run: python tests/test_correlation_contract.py
"""
import copy
import json
import logging
import pathlib
import types
import unittest
import uuid

from rpclpy.node import Node

from Realization.ManagedSystem.Nodes.ScrewDetectionCore.ScrewDetectionCore import ScrewDetectionCore
from Realization.ManagedSystem.Nodes.ScrewDetectionCore.services import CoreServer
from Realization.ManagingSystem import correlation as corr
from Realization.ManagingSystem.Messages import messages as m
from Realization.ManagingSystem.Bindings.roles import ADAPTATION_CONFIG_KEY, INPUT_CONFIG_KEY, ROLE_CONFIG_KEYS
from Realization.ManagingSystem.Bindings.roles import Analysis, Execute, Legitimate, Monitor, Plan
from Realization.ManagingSystem.startup import build_nodes
from Resources.bridge import RobotBridge
from Resources.config import load_config
from Resources.sensor import SensorPublisher
from Resources.simulation import validate_simulation_profile

TOPICS = ("sensor_data_received", "observation_recorded", "detection_completed",
          "anomaly_detected", "cycle_completed", "plan_generated", "plan_rejected",
          "plan_validated", "adaptation_aborted", "plan_executed")


class Core:
    def __init__(self):
        self.detector = types.SimpleNamespace(model_id=1)
        self.paths = []
        self.entropies = {1: 0.9, 2: 0.1}
        self.swaps = []
        self.captures = 0

    def get_tcp_pose(self):
        return {}

    def capture(self, task):
        self.captures += 1
        return dict(frame_path=f"frame-{self.captures:04}.jpg",
                    timestamp="now", brightness=100.0)

    def resolve_model_id(self, task, model):
        return model

    def is_adaptive(self, task):
        return True

    def detect(self, path, model):
        return [], self.entropies[model]

    def score_window(self, paths, model_id):
        """Rescore exactly the ordered frame references supplied by Knowledge."""
        return [(path, self.detect(path, model_id)[1]) for path in paths]

    def append_rolling_image(self, path, window):
        self.paths = (self.paths + [path])[-window:]

    def list_rolling_images(self):
        return list(self.paths)

    def adaptive_model_ids(self):
        return (1, 2)

    def swap_model(self, model):
        self.swaps.append(model)
        self.detector.model_id = model
        return self.detector.model_id

    def log_knowledge(self, *args):
        pass


def unobserved_section(bus, db):
    """A node section with private LocalBus transport and Knowledge store."""
    return {"Logger_Config": {"log_level": "CRITICAL", "logger_type": "terminal",
                              "format": "%(message)s", "terminal": {}},
            "Knowledge_Config": {"knowledge_type": "local", "db": db},
            "Event_Manager_Config": {"protocol": "local", "bus": bus},
            "Message_Manager_Config": {"protocol": "local", "bus": bus}}


class Recorder(Node):
    """A plain unobserved node that records every loop publication in order."""

    def __init__(self, section):
        super().__init__(section)
        self.events = []
        for topic in TOPICS:
            self.register_event_callback(
                topic, lambda message, topic=topic: self.events.append(
                    (topic, json.loads(message))))


class UnobservedLoop(unittest.TestCase):
    """Five roles with independently stepped event listeners on a private bus."""

    def setUp(self):
        logging.disable(logging.CRITICAL)
        self.addCleanup(logging.disable, logging.NOTSET)
        self.section = unobserved_section(f"contract-{uuid.uuid4().hex}",
                                          f"contract-{uuid.uuid4().hex}")
        self.section["run_id"] = uuid.uuid4().hex
        self.core = Core()
        server = CoreServer(self.section, self.core).start()
        self.addCleanup(server.shutdown)
        self.recorder = self.node(Recorder)
        config = self.local_config()
        config[ADAPTATION_CONFIG_KEY] = {"entropy_window_size": 1, "entropy_threshold": 0.5}
        self.nodes = build_nodes(config, run_id=self.section["run_id"])
        for node in self.nodes:
            self.addCleanup(node.shutdown)
            node.event_manager.stop()
        roles = {type(node): node for node in self.nodes}
        self.monitor, self.analysis = roles[Monitor], roles[Analysis]
        self.plan, self.legit, self.execute = roles[Plan], roles[Legitimate], roles[Execute]

    def local_config(self):
        """Keep the generated ports and use the recorder's private rpclpy transport."""
        config = load_config()
        for key in ROLE_CONFIG_KEYS.values():
            config[key].update(copy.deepcopy(self.section))
        return config

    def node(self, cls):
        node = cls(copy.deepcopy(self.section))
        node.start()
        self.addCleanup(node.shutdown)
        return node

    @property
    def events(self):
        return self.recorder.events

    def event(self, name):
        return next(msg for key, msg in reversed(self.events) if key == name)

    def deliver(self, role, topic, message):
        role.event_manager.start()
        try:
            self.recorder.publish_event(topic, dict(message))
        finally:
            role.event_manager.stop()

    def knowledge(self, cls):
        return self.recorder.read_knowledge(cls)

    def begin(self, cycle="cycle-1"):
        context = corr.identity(cycle_id=cycle)
        self.deliver(self.monitor, "sensor_data_received", dict(context, detection_type="pc_screen", tcp_pose={}))
        self.deliver(self.analysis, "observation_recorded", self.event("observation_recorded"))
        return self.event("anomaly_detected")


class ContractTests(UnobservedLoop):
    def test_nodes_are_unobserved(self):
        for node in self.nodes:
            self.assertIsNone(node._observation)
            self.assertIs(node.observation_failed, False)
            self.assertIsNone(node.service_started("SV-01"))

    def test_rpclpy_subscriptions_match_aadl_dispatch(self):
        aadl = pathlib.Path(__file__).resolve().parents[1] / "models/aadl"
        expected = []
        for path in aadl.glob("*.trace.json"):
            for edge in json.loads(path.read_text())["elements"].values():
                expected.extend((topic, edge["callback"]) for topic in edge.get("triggers", []))

        registered = []
        for node in self.nodes:
            callbacks = node.event_manager.event_callbacks
            inputs = node.config["eventIn"]["properties"] or []
            self.assertCountEqual(callbacks, [entry["property"]["topic"] for entry in inputs])
            for topic, callback in callbacks.items():
                self.assertIs(callback.__self__, node)
                registered.append((topic, callback.__qualname__))
        self.assertCountEqual(registered, expected)

    def test_full_causal_chain_and_effect(self):
        anomaly = self.begin()
        self.deliver(self.plan, "anomaly_detected", anomaly)
        proposal = self.event("plan_generated")
        self.deliver(self.legit, "plan_generated", proposal)
        accepted = self.event("plan_validated")
        self.deliver(self.execute, "plan_validated", accepted)
        executed = self.event("plan_executed")
        for payload in (anomaly, proposal, accepted, executed):
            self.assertEqual(payload["run_id"], self.section["run_id"])
            self.assertEqual(payload["cycle_id"], "cycle-1")
            self.assertEqual(payload["episode_id"], anomaly["episode_id"])
        self.assertTrue(anomaly["episode_id"])
        self.assertTrue(proposal["attempt_id"])
        self.assertEqual(proposal["attempt_id"], executed["attempt_id"])
        command = self.knowledge(m.ActionCommand)
        self.assertTrue(command.effect_acknowledged)
        self.assertEqual(command.effect_model_id, 2)
        self.assertEqual(command.attempt_id, proposal["attempt_id"])
        self.assertEqual(self.knowledge(m.ActiveModel).model_id, 2)
        self.assertIs(self.knowledge(m.InPlanning).in_planning, False)
        self.assertEqual(self.knowledge(m.EntropyHistory).values, [])
        # A duplicate delivery of the acknowledged attempt is not applied again.
        self.deliver(self.execute, "plan_validated", accepted)
        self.assertEqual(self.core.swaps, [2])
        self.assertEqual([k for k, _ in self.events].count("plan_executed"), 1)

    def test_distinct_candidate_after_model_two(self):
        active = m.ActiveModel()
        active.model_id = 2
        self.recorder.write_knowledge(active)
        self.core.entropies[2] = 0.9
        self.begin()
        self.deliver(self.plan, "anomaly_detected", self.event("anomaly_detected"))
        self.assertEqual(self.knowledge(m.CandidateModel).model_id, 1)

    def test_fresh_episode_resets_terminal_counter(self):
        self.core.entropies[2] = 0.95
        self.legit.max_replans = 1
        first = self.begin()
        self.deliver(self.plan, "anomaly_detected", first)
        first_attempt = self.event("plan_generated")["attempt_id"]
        self.deliver(self.legit, "plan_generated", self.event("plan_generated"))
        self.deliver(self.plan, "plan_rejected", self.event("plan_rejected"))
        self.assertNotEqual(first_attempt, self.event("plan_generated")["attempt_id"])
        self.deliver(self.legit, "plan_generated", self.event("plan_generated"))
        self.assertEqual(self.knowledge(m.ReplanningCounter).count, 2)
        self.assertEqual(self.event("adaptation_aborted")["reason"], "replan_budget_exhausted")
        self.assertIs(self.knowledge(m.InPlanning).in_planning, False)
        second = self.begin("cycle-2")
        self.assertNotEqual(first["episode_id"], second["episode_id"])
        self.assertEqual(self.knowledge(m.ReplanningCounter).count, 0)
        self.assertEqual(self.knowledge(m.ReplanningCounter).episode_id, second["episode_id"])

    def test_relaxed_or_gate_preserved(self):
        self.begin()
        self.deliver(self.plan, "anomaly_detected", self.event("anomaly_detected"))
        # Improving but still degraded remains allowed by PRODUCTION policy.
        self.core.entropies[2] = 0.8
        self.deliver(self.legit, "plan_generated", self.event("plan_generated"))
        self.assertTrue(self.knowledge(m.LegitResult).is_legit)
        current = self.knowledge(m.RunningAvgEntropy)
        current.value = 0.05
        self.recorder.write_knowledge(current)
        self.core.entropies[2] = 0.1
        self.deliver(self.legit, "plan_generated", self.event("plan_generated"))
        self.assertTrue(self.knowledge(m.LegitResult).is_legit)

    def test_no_distinct_candidate_aborts_without_self_swap(self):
        self.core.adaptive_model_ids = lambda: (1,)
        self.begin()
        self.deliver(self.plan, "anomaly_detected", self.event("anomaly_detected"))
        self.assertEqual(self.event("adaptation_aborted")["reason"], "no_distinct_candidate")
        self.assertFalse(self.knowledge(m.InPlanning).in_planning)
        self.assertFalse(any(k == "plan_generated" for k, _ in self.events))

    def test_detection_precedes_commit_and_carries_model_and_task(self):
        self.begin()
        events = [k for k, _ in self.events]
        self.assertLess(events.index("detection_completed"), events.index("cycle_completed"))
        det = self.knowledge(m.Detections)
        self.assertEqual((det.cycle_id, det.model_id, det.detection_type),
                         ("cycle-1", 1, "pc_screen"))
        history = self.knowledge(m.EntropyHistory)
        self.assertEqual(history.cycle_ids, ["cycle-1"])
        self.assertEqual(history.cycle_id, self.knowledge(m.RunningAvgEntropy).cycle_id)

    def test_missing_entropy_is_not_zero(self):
        self.core.entropies[1] = None
        self.deliver(self.monitor, "sensor_data_received",
                  dict(corr.identity(cycle_id="empty"), detection_type="pc_screen"))
        self.deliver(self.analysis, "observation_recorded", self.event("observation_recorded"))
        self.assertIsNone(self.knowledge(m.Detections).screw_entropy)
        self.assertEqual(self.knowledge(m.EntropyHistory).values, [])
        self.assertIsNone(self.knowledge(m.RunningAvgEntropy).value)
        topics = [k for k, _ in self.events]
        self.assertEqual(topics[-2:], ["detection_completed", "cycle_completed"])
        self.assertEqual(self.event("cycle_completed")["cycle_id"], "empty")
        self.assertNotIn("anomaly_detected", topics)

    def test_run_and_request_identity(self):
        old_run = self.section["run_id"]
        config = self.local_config()
        for node in build_nodes(config):
            self.addCleanup(node.shutdown)
        section = config[INPUT_CONFIG_KEY]
        self.assertNotEqual(old_run, section["run_id"])
        sensor = self.node(lambda _: SensorPublisher(section, verbose=False))
        one = sensor.emit("pc_screen", {})
        two = sensor.emit("pc_screen", {})
        self.assertNotEqual(one, two)
        sensed = [p for k, p in self.events if k == "sensor_data_received"]
        self.assertEqual([p["cycle_id"] for p in sensed], [one, two])
        self.assertEqual({p["run_id"] for p in sensed}, {section["run_id"]})

    def test_sensor_waits_for_the_matching_terminal_in_either_order(self):
        sensor = self.node(SensorPublisher)
        for terminal_first in (True, False):
            cycle = sensor.emit("pc_screen", {})
            message = dict(run_id=sensor.run_id, cycle_id=cycle, episode_id="expected")
            if terminal_first:
                self.recorder.publish_event("plan_executed", message)
            self.recorder.publish_event("cycle_completed", message)
            if not terminal_first:
                self.recorder.publish_event("adaptation_aborted", dict(message, cycle_id="old"))
                self.recorder.publish_event("plan_executed", dict(message, episode_id="old", model_id=99))
                with self.assertRaises(TimeoutError):
                    sensor.wait_idle(timeout=0.02)
                self.recorder.publish_event("adaptation_aborted", message)
            sensor.wait_idle(timeout=0.1)
            self.assertEqual(sensor.active_model, 1)

    def test_pendant_ignores_foreign_completions_and_preserves_analysis_output(self):
        bridge = self.node(RobotBridge)
        bridge.CYCLE_TIMEOUT_S = 0.02
        previous = corr.stamp(m.Detections(), cycle_id="previous")
        self.recorder.write_knowledge(previous)

        def reply(message):
            request = json.loads(message)
            for change in ({"cycle_id": "old"}, {"run_id": "other"}):
                self.recorder.publish_event("detection_completed", {**request, **change})

        self.recorder.register_event_callback("sensor_data_received", reply)
        with self.assertRaises(TimeoutError):
            bridge.take_new_image_and_detect({}, "pc_screen")
        self.assertEqual(self.knowledge(m.Detections).cycle_id, "previous")
        self.assertEqual(bridge.get_detected_object_coords("screw"), [])

    def test_geometry_rejects_replaced_depth_and_screen_frames(self):
        core = object.__new__(ScrewDetectionCore)
        core.depth_frame = "current"
        core.screen_boxes = None
        self.assertEqual(core.coordinates("previous", [[0, 0]], [], "close"), [])
        self.assertEqual(core.screen_coords("current", "screen", [], "close"), [])

    def test_adapter_manifest_excludes_fixed_models(self):
        core = object.__new__(ScrewDetectionCore)
        core.detector = types.SimpleNamespace(_models={1: object(), 3: object()})
        self.assertEqual(core.adaptive_model_ids(), (1,))

    def test_stale_trigger_identity_is_not_laundered(self):
        self.begin()
        self.deliver(self.plan, "anomaly_detected", self.event("anomaly_detected"))
        stale = dict(self.event("plan_generated"), attempt_id="stale-attempt")
        self.deliver(self.legit, "plan_generated", stale)
        result = self.knowledge(m.LegitResult)
        self.assertEqual(result.attempt_id, "stale-attempt")
        self.assertNotEqual(result.attempt_id, self.knowledge(m.CandidateModel).attempt_id)
        self.assertEqual(self.event("plan_validated")["attempt_id"], "stale-attempt")

    def test_validation_manifest_and_missing_inference(self):
        self.begin()
        self.deliver(self.plan, "anomaly_detected", self.event("anomaly_detected"))
        self.deliver(self.legit, "plan_generated", self.event("plan_generated"))
        result = self.knowledge(m.LegitResult)
        self.assertTrue(result.evidence_complete)
        self.assertTrue(result.evidence_matches_window)
        self.assertEqual(result.evidence_count, 1)
        self.core.entropies[2] = None
        self.deliver(self.legit, "plan_generated", self.event("plan_generated"))
        result = self.knowledge(m.LegitResult)
        self.assertFalse(result.evidence_complete)
        self.assertFalse(result.is_legit)

    def test_simulation_rejects_profile_drift(self):
        expected = {"entropy_window_size": 10, "entropy_threshold": 0.35,
                    "candidate_model_id": 2, "max_replans": 3}
        self.assertEqual(validate_simulation_profile(
            {"Adaptation_Config": expected}, self.core), expected)
        with self.assertRaises(ValueError):
            validate_simulation_profile({}, self.core)


class CorrelationIdentityTests(unittest.TestCase):
    """The correlation helpers on their own (application data, not provenance)."""

    def test_identity_defaults_and_sources(self):
        run = ""
        self.assertEqual(corr.identity(), {"run_id": run, "cycle_id": "", "episode_id": "",
                                           "attempt_id": ""})
        text = json.dumps({"cycle_id": "c", "episode_id": "e", "uid": "x"})
        self.assertEqual(corr.identity(text, attempt_id="a"),
                         {"run_id": run, "cycle_id": "c", "episode_id": "e", "attempt_id": "a"})
        frame = m.FrameRef()
        frame.run_id, frame.cycle_id = "old-run", "c2"
        self.assertEqual(corr.identity(frame)["run_id"], "old-run")

    def test_stamp_sets_only_the_identity_fields(self):
        source = {"cycle_id": "c", "episode_id": "e", "attempt_id": "a", "uid": "u"}
        obj = corr.stamp(m.CandidateModel(), source, attempt_id="new")
        self.assertEqual((obj.cycle_id, obj.episode_id, obj.attempt_id), ("c", "e", "new"))
        self.assertFalse(hasattr(obj, "uid"))
        self.assertIsNone(obj.model_id)

    def test_caused_by_keeps_the_trigger_identity(self):
        fallback = m.LegitResult()
        fallback.cycle_id, fallback.attempt_id = "latest", "latest-attempt"
        stale = {"cycle_id": "old", "attempt_id": "stale"}
        self.assertEqual(corr.caused_by(json.dumps(stale), fallback), stale)
        self.assertEqual(corr.caused_by(stale, fallback), stale)
        self.assertIs(corr.caused_by({"uid": "x"}, fallback), fallback)
        self.assertIs(corr.caused_by(None, fallback), fallback)


if __name__ == "__main__":
    unittest.main()
