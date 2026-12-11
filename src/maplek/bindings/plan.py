"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.correlation import emit


def register_callbacks(node):
    node.register_event_callback(event_key="anomaly_detected", callback=node.planner)
    node.register_event_callback(event_key="plan_rejected", callback=node.planner)


def adaptation_aborted(node, source=None, **fields):
    return emit(node, "adaptation_aborted", source, **fields)


def plan_generated(node, source=None, **fields):
    return emit(node, "plan_generated", source, **fields)


def request_adaptive_model_ids(node, *args):
    return node.call_service("adaptive_model_ids", *args)


def select_candidate(*, candidates):
    if candidates > 0:
        return 'plan_generated'
    return 'adaptation_aborted'
