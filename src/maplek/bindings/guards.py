"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.bindings import events


def evaluate_window(*, adaptive, has_entropy, samples, window_size, average, threshold, planning):
    if adaptive and has_entropy and (samples >= window_size) and (average > threshold) and (not planning):
        return events.ANOMALY_DETECTED
    return events.CYCLE_COMPLETED


def select_candidate(*, candidates):
    if candidates > 0:
        return events.PLAN_GENERATED
    return events.ADAPTATION_ABORTED


def rescore_window(*, has_score, has_current, score, current, threshold, retry_count, budget):
    if has_score and (has_current and score < current or score < threshold):
        return events.PLAN_VALIDATED
    if not (has_score and (has_current and score < current or score < threshold)) and retry_count <= budget:
        return events.PLAN_REJECTED
    return events.ADAPTATION_ABORTED


def check_authorization(*, authorized, has_candidate, acknowledged):
    if authorized and has_candidate and (not acknowledged):
        return 'SwapModel'
    return 'Idle'
