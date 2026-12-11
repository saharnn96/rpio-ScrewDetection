"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""

SCORE_WINDOW = "score_window"

ADAPTATION_ABORTED = "adaptation_aborted"
PLAN_REJECTED = "plan_rejected"
PLAN_VALIDATED = "plan_validated"

CALLBACKS = {
    "plan_generated": "legitimizer",
}


def rescore_window(*, has_score, has_current, score, current, threshold, retry_count, budget):
    if has_score and (has_current and score < current or score < threshold):
        return 'plan_validated'
    if not (has_score and (has_current and score < current or score < threshold)) and retry_count <= budget:
        return 'plan_rejected'
    return 'adaptation_aborted'
