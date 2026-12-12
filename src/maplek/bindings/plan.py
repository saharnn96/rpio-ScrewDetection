"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.bindings.events import ADAPTATION_ABORTED, PLAN_GENERATED

ADAPTIVE_MODEL_IDS = "adaptive_model_ids"


def select_candidate(*, candidates):
    if candidates > 0:
        return PLAN_GENERATED
    return ADAPTATION_ABORTED
