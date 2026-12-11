"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from functools import partialmethod

from maplek.correlation import emit
from maplek.runtime import MapleNode


class Monitor(MapleNode):
    def register_callbacks(self):
        self.register_event_callback(event_key="sensor_data_received", callback=self.monitor)

    observation_recorded = partialmethod(emit, "observation_recorded")

    request_capture = partialmethod(MapleNode.call_service, "capture")
    request_get_tcp_pose = partialmethod(MapleNode.call_service, "get_tcp_pose")
