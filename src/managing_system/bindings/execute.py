"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from functools import partialmethod

from ..correlation import emit
from ..runtime import MapleNode


class Execute(MapleNode):
    def register_callbacks(self):
        self.register_event_callback(event_key="plan_validated", callback=self.executer)

    plan_executed = partialmethod(emit, "plan_executed")
