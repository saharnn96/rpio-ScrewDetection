"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from functools import partialmethod

from ..correlation import emit
from ..runtime import MapleNode


class Legitimate(MapleNode):
    def register_callbacks(self):
        self.register_event_callback(event_key="plan_generated", callback=self.legitimizer)

    adaptation_aborted = partialmethod(emit, "adaptation_aborted")
    plan_rejected = partialmethod(emit, "plan_rejected")
    plan_validated = partialmethod(emit, "plan_validated")
