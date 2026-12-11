"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.correlation import emit
from maplek.runtime import subscribe


def register_callbacks(node):
    subscribe(node, event_key="plan_generated", callback=node.legitimizer)


def adaptation_aborted(node, source=None, **fields):
    return emit(node, "adaptation_aborted", source, **fields)


def plan_rejected(node, source=None, **fields):
    return emit(node, "plan_rejected", source, **fields)


def plan_validated(node, source=None, **fields):
    return emit(node, "plan_validated", source, **fields)


def request_score_window(node, *args):
    return node.services.call("score_window", *args)


def rescore_window(*, has_score, has_current, score, current, threshold, retry_count, budget):
    if has_score and (has_current and score < current or score < threshold):
        return 'plan_validated'
    if not (has_score and (has_current and score < current or score < threshold)) and retry_count <= budget:
        return 'plan_rejected'
    return 'adaptation_aborted'
