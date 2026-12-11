"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from functools import partialmethod

from maplek.correlation import emit
from maplek.runtime import MapleNode


class Plan(MapleNode):
    def register_callbacks(self):
        self.register_event_callback(event_key="anomaly_detected", callback=self.planner)
        self.register_event_callback(event_key="plan_rejected", callback=self.planner)

    adaptation_aborted = partialmethod(emit, "adaptation_aborted")
    plan_generated = partialmethod(emit, "plan_generated")

    request_adaptive_model_ids = partialmethod(MapleNode.call_service, "adaptive_model_ids")

    @staticmethod
    def select_candidate(*, candidates):
        if candidates > 0:
            return 'plan_generated'
        return 'adaptation_aborted'
