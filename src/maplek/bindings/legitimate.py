"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.bindings.events import ADAPTATION_ABORTED, PLAN_REJECTED, PLAN_VALIDATED

SCORE_WINDOW = "score_window"


def rescore_window(*, has_score, has_current, score, current, threshold, retry_count, budget):
    if has_score and (has_current and score < current or score < threshold):
        return PLAN_VALIDATED
    if not (has_score and (has_current and score < current or score < threshold)) and retry_count <= budget:
        return PLAN_REJECTED
    return ADAPTATION_ABORTED
