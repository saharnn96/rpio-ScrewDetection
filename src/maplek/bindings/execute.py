"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.correlation import emit


def register_callbacks(node):
    node.register_event_callback(event_key="plan_validated", callback=node.executer)


def plan_executed(node, source=None, **fields):
    return emit(node, "plan_executed", source, **fields)


def request_swap_model(node, *args):
    return node.call_service("swap_model", *args)


def request_log_knowledge(node, *args):
    return node.call_service("log_knowledge", *args)


def check_authorization(*, authorized, has_candidate, acknowledged):
    if authorized and has_candidate and (not acknowledged):
        return 'SwapModel'
    return 'Idle'
