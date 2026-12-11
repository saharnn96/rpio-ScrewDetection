"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from functools import partialmethod

from ..correlation import emit
from ..runtime import MapleNode


class Analysis(MapleNode):
    def register_callbacks(self):
        self.register_event_callback(event_key="observation_recorded", callback=self.analysis)

    anomaly_detected = partialmethod(emit, "anomaly_detected")
    cycle_completed = partialmethod(emit, "cycle_completed")
    detection_completed = partialmethod(emit, "detection_completed")
