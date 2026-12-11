"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.runtime import subscribe

SWAP_MODEL = "swap_model"
LOG_KNOWLEDGE = "log_knowledge"

PLAN_EXECUTED = "plan_executed"


def register_callbacks(node):
    subscribe(node, event_key="plan_validated", callback=node.executer)


def check_authorization(*, authorized, has_candidate, acknowledged):
    if authorized and has_candidate and (not acknowledged):
        return 'SwapModel'
    return 'Idle'
