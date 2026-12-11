"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from functools import partialmethod

from maplek.correlation import emit
from maplek.runtime import MapleNode


class Legitimate(MapleNode):
    def register_callbacks(self):
        self.register_event_callback(event_key="plan_generated", callback=self.legitimizer)

    adaptation_aborted = partialmethod(emit, "adaptation_aborted")
    plan_rejected = partialmethod(emit, "plan_rejected")
    plan_validated = partialmethod(emit, "plan_validated")

    request_score_window = partialmethod(MapleNode.call_service, "score_window")

    @staticmethod
    def rescore_window(*, has_score, has_current, score, current, threshold, retry_count, budget):
        if has_score and (has_current and score < current or score < threshold):
            return 'plan_validated'
        if not (has_score and (has_current and score < current or score < threshold)) and retry_count <= budget:
            return 'plan_rejected'
        return 'adaptation_aborted'
