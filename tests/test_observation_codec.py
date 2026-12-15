"""Wire contracts between the screw-detection callbacks and their journal."""

import unittest

from Realization.ManagingSystem.observation_codec import CODEC


class ObservationCodecTests(unittest.TestCase):
    def test_entropy_distinguishes_zero_from_missing_measurement(self):
        for value, expected in [(0.0, {"$tag": "Some", "payload": 0.0}),
                                (None, {"$tag": "None"})]:
            with self.subTest(value=value):
                encoded = CODEC.knowledge("RunningAvgEntropy", {"value": value})
                self.assertEqual(encoded, {"$tag": "RunningAvgEntropy",
                                           "payload": {"value": expected}})

    def test_abort_trigger_retains_cycle_and_reason(self):
        trigger = CODEC.trigger("event", "adaptation_aborted",
                                '{"cycle_id":"c1","reason":"budget exhausted"}')
        self.assertEqual(trigger["$tag"], "AdaptationAborted")
        payload = trigger["payload"]
        self.assertEqual(payload["detail"], {"$tag": "AdaptationAborted",
                                             "payload": {"reason": "budget exhausted"}})
        self.assertEqual(payload["message"]["cycle_id"], {"$tag": "Some", "payload": "c1"})
        self.assertEqual(payload["message"]["attempt_id"], {"$tag": "None"})

    def test_malformed_trigger_is_preserved_as_unrecognized(self):
        self.assertEqual(CODEC.trigger("event", "sensor_data_received", "{"),
                         {"$tag": "Unrecognized", "payload": "{"})

    def test_result_evidence_depends_on_publication(self):
        for topic, accepted, rejected in [
            ("cycle_completed", "Detections", "LegitResult"),
            ("detection_completed", "Detections", "LegitResult"),
            ("plan_validated", "LegitResult", "Detections"),
        ]:
            with self.subTest(topic=topic):
                CODEC.validate_evidence("event", topic, {"result": {"key": accepted}})
                with self.assertRaises(ValueError):
                    CODEC.validate_evidence("event", topic, {"result": {"key": rejected}})
