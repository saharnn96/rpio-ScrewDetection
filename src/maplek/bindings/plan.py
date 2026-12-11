"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""

ADAPTIVE_MODEL_IDS = "adaptive_model_ids"

ADAPTATION_ABORTED = "adaptation_aborted"
PLAN_GENERATED = "plan_generated"

CALLBACKS = {
    "anomaly_detected": "planner",
    "plan_rejected": "planner",
}


def select_candidate(*, candidates):
    if candidates > 0:
        return 'plan_generated'
    return 'adaptation_aborted'
