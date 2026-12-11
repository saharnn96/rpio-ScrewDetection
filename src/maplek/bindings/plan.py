"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.runtime import subscribe

ADAPTIVE_MODEL_IDS = "adaptive_model_ids"

ADAPTATION_ABORTED = "adaptation_aborted"
PLAN_GENERATED = "plan_generated"


def register_callbacks(node):
    subscribe(node, event_key="anomaly_detected", callback=node.planner)
    subscribe(node, event_key="plan_rejected", callback=node.planner)


def select_candidate(*, candidates):
    if candidates > 0:
        return 'plan_generated'
    return 'adaptation_aborted'
