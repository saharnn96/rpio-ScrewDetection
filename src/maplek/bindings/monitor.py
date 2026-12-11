"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.correlation import emit


def register_callbacks(node):
    node.register_event_callback(event_key="sensor_data_received", callback=node.monitor)


def observation_recorded(node, source=None, **fields):
    return emit(node, "observation_recorded", source, **fields)


def request_capture(node, *args):
    return node.call_service("capture", *args)


def request_get_tcp_pose(node, *args):
    return node.call_service("get_tcp_pose", *args)
