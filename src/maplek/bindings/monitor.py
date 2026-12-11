"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.correlation import emit
from maplek.runtime import subscribe


def register_callbacks(node):
    subscribe(node, event_key="sensor_data_received", callback=node.monitor)


def observation_recorded(node, source=None, **fields):
    return emit(node, "observation_recorded", source, **fields)


def request_capture(node, *args):
    return node.services.call("capture", *args)


def request_get_tcp_pose(node, *args):
    return node.services.call("get_tcp_pose", *args)
