"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.correlation import emit


def register_callbacks(node):
    node.register_event_callback(event_key="observation_recorded", callback=node.analysis)


def anomaly_detected(node, source=None, **fields):
    return emit(node, "anomaly_detected", source, **fields)


def cycle_completed(node, source=None, **fields):
    return emit(node, "cycle_completed", source, **fields)


def detection_completed(node, source=None, **fields):
    return emit(node, "detection_completed", source, **fields)


def request_resolve_model_id(node, *args):
    return node.call_service("resolve_model_id", *args)


def request_detect(node, *args):
    return node.call_service("detect", *args)


def request_is_adaptive(node, *args):
    return node.call_service("is_adaptive", *args)


def evaluate_window(*, adaptive, has_entropy, samples, window_size, average, threshold, planning):
    if adaptive and has_entropy and (samples >= window_size) and (average > threshold) and (not planning):
        return 'anomaly_detected'
    return 'cycle_completed'
