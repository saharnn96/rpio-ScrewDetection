"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from functools import partialmethod

from managing_system.correlation import emit
from managing_system.runtime import MapleNode


class Monitor(MapleNode):
    def register_callbacks(self):
        self.register_event_callback(event_key="sensor_data_received", callback=self.monitor)

    observation_recorded = partialmethod(emit, "observation_recorded")
