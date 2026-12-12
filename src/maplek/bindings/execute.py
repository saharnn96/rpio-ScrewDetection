"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.bindings.events import PLAN_EXECUTED

SWAP_MODEL = "swap_model"
LOG_KNOWLEDGE = "log_knowledge"


def check_authorization(*, authorized, has_candidate, acknowledged):
    if authorized and has_candidate and (not acknowledged):
        return 'SwapModel'
    return 'Idle'
