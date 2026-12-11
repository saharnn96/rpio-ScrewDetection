"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.runtime import subscribe

CAPTURE = "capture"
GET_TCP_POSE = "get_tcp_pose"

OBSERVATION_RECORDED = "observation_recorded"


def register_callbacks(node):
    subscribe(node, event_key="sensor_data_received", callback=node.monitor)
