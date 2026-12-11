"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.runtime import subscribe

RESOLVE_MODEL_ID = "resolve_model_id"
DETECT = "detect"
IS_ADAPTIVE = "is_adaptive"

ANOMALY_DETECTED = "anomaly_detected"
CYCLE_COMPLETED = "cycle_completed"
DETECTION_COMPLETED = "detection_completed"


def register_callbacks(node):
    subscribe(node, event_key="observation_recorded", callback=node.analysis)


def evaluate_window(*, adaptive, has_entropy, samples, window_size, average, threshold, planning):
    if adaptive and has_entropy and (samples >= window_size) and (average > threshold) and (not planning):
        return 'anomaly_detected'
    return 'cycle_completed'
