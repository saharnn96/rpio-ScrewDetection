"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.bindings.events import ANOMALY_DETECTED, CYCLE_COMPLETED, DETECTION_COMPLETED

RESOLVE_MODEL_ID = "resolve_model_id"
DETECT = "detect"
IS_ADAPTIVE = "is_adaptive"


def evaluate_window(*, adaptive, has_entropy, samples, window_size, average, threshold, planning):
    if adaptive and has_entropy and (samples >= window_size) and (average > threshold) and (not planning):
        return ANOMALY_DETECTED
    return CYCLE_COMPLETED
