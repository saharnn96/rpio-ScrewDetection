"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.bindings import events


def select_candidate(*, candidates):
    if candidates > 0:
        return events.PLAN_GENERATED
    return events.ADAPTATION_ABORTED
