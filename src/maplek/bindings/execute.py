"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""

SWAP_MODEL = "swap_model"
LOG_KNOWLEDGE = "log_knowledge"

PLAN_EXECUTED = "plan_executed"

CALLBACKS = {
    "plan_validated": "executer",
}


def check_authorization(*, authorized, has_candidate, acknowledged):
    if authorized and has_candidate and (not acknowledged):
        return 'SwapModel'
    return 'Idle'
