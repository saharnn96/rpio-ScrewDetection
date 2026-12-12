"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.bindings import events

ADAPTIVE_MODEL_IDS = "adaptive_model_ids"


def select_candidate(*, candidates):
    if candidates > 0:
        return events.PLAN_GENERATED
    return events.ADAPTATION_ABORTED
