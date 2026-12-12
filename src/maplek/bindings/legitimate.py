"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.bindings import events

SCORE_WINDOW = "score_window"


def rescore_window(*, has_score, has_current, score, current, threshold, retry_count, budget):
    if has_score and (has_current and score < current or score < threshold):
        return events.PLAN_VALIDATED
    if not (has_score and (has_current and score < current or score < threshold)) and retry_count <= budget:
        return events.PLAN_REJECTED
    return events.ADAPTATION_ABORTED
