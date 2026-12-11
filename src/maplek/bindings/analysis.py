"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from functools import partialmethod

from maplek.correlation import emit
from maplek.runtime import MapleNode


class Analysis(MapleNode):
    def register_callbacks(self):
        self.register_event_callback(event_key="observation_recorded", callback=self.analysis)

    anomaly_detected = partialmethod(emit, "anomaly_detected")
    cycle_completed = partialmethod(emit, "cycle_completed")
    detection_completed = partialmethod(emit, "detection_completed")

    request_resolve_model_id = partialmethod(MapleNode.call_service, "resolve_model_id")
    request_detect = partialmethod(MapleNode.call_service, "detect")
    request_is_adaptive = partialmethod(MapleNode.call_service, "is_adaptive")

    @staticmethod
    def evaluate_window(*, adaptive, has_entropy, samples, window_size, average, threshold, planning):
        if adaptive and has_entropy and (samples >= window_size) and (average > threshold) and (not planning):
            return 'anomaly_detected'
        return 'cycle_completed'
