"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.correlation import emit
from maplek.runtime import subscribe


def register_callbacks(node):
    subscribe(node, event_key="plan_validated", callback=node.executer)


def plan_executed(node, source=None, **fields):
    return emit(node, "plan_executed", source, **fields)


def request_swap_model(node, *args):
    return node.services.call("swap_model", *args)


def request_log_knowledge(node, *args):
    return node.services.call("log_knowledge", *args)


def check_authorization(*, authorized, has_candidate, acknowledged):
    if authorized and has_candidate and (not acknowledged):
        return 'SwapModel'
    return 'Idle'
