"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.bindings import events

RESOLVE_MODEL_ID = "resolve_model_id"
DETECT = "detect"
IS_ADAPTIVE = "is_adaptive"


def evaluate_window(*, adaptive, has_entropy, samples, window_size, average, threshold, planning):
    if adaptive and has_entropy and (samples >= window_size) and (average > threshold) and (not planning):
        return events.ANOMALY_DETECTED
    return events.CYCLE_COMPLETED
