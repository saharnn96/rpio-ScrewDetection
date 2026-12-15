"""Characterize the managed system at its hardware-independent boundary."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from Realization.ManagedSystem.Nodes.ScrewDetectionCore.ScrewDetectionCore import (
    DetectionResult,
    ScrewDetectionCore,
    filter_detections_within_holders,
)


class HolderFilteringTests(unittest.TestCase):
    def test_overlapping_holders_keep_boundary_hits_once_in_input_order(self):
        def result(label, box):
            return DetectionResult(label, box, 0.9, None, None)

        screw = result(2, (8, 3, 12, 7))
        empty = result(1, (-2, -2, 2, 2))
        holders = [result(0, (0, 0, 10, 10)), result(0, (5, 0, 15, 10))]
        outside = result(2, (14, 4, 18, 8))
        unknown = result(3, (1, 1, 2, 2))
        detections = [screw, holders[0], outside, unknown, empty, holders[1]]
        self.assertEqual(filter_detections_within_holders(detections),
                         [screw, holders[0], empty, holders[1]])

    def test_holder_without_geometry_is_reported_but_accepts_no_screws(self):
        holder = DetectionResult(0, None, 1, None, None)
        screw = DetectionResult(2, (0, 0, 1, 1), 1, None, None)
        self.assertEqual(filter_detections_within_holders([holder, screw]), [holder])


class CoreTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.detector = SimpleNamespace(model_id=1)
        self.core = ScrewDetectionCore(None, None, self.detector, self.root)

    def test_window_keeps_copies_in_filename_order_even_after_late_arrival(self):
        for name in ("003.jpg", "001.jpg", "002.jpg"):
            source = self.root / name
            source.write_bytes(name.encode())
            self.core.append_rolling_image(source, window=2)
            source.unlink()
        frames = [Path(p) for p in self.core.list_rolling_images()]
        self.assertEqual([p.name for p in frames], ["002.jpg", "003.jpg"])
        self.assertEqual([p.read_bytes() for p in frames], [b"002.jpg", b"003.jpg"])

    def test_swap_changes_adaptive_route_and_preserves_fixed_task_route(self):
        self.detector.ADAPTIVE_DETECTION_TYPES = {"closeup"}
        self.detector.DETECTION_TYPE_TO_MODEL = {"topview": 4}
        self.core.swap_model(2)
        self.assertEqual(self.detector.model_id, 2)
        self.assertEqual(self.core.resolve_model_id("closeup", self.detector.model_id), 2)
        self.assertEqual(self.core.resolve_model_id("topview", self.detector.model_id), 4)

    def test_legacy_detector_routes_all_tasks_to_active_model(self):
        self.assertTrue(self.core.is_adaptive("topview"))
        self.assertEqual(self.core.resolve_model_id("topview", 2), 2)
