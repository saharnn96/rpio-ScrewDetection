"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.monitor import Monitor
from maplek.analysis import Analysis
from maplek.plan import Plan
from maplek.legitimate import Legitimate
from maplek.execute import Execute

ROLE_TYPES = (Monitor, Analysis, Plan, Legitimate, Execute,)


def subscriptions(node):
    match node:
        case Monitor():
            yield "sensor_data_received", node.monitor
        case Analysis():
            yield "observation_recorded", node.analysis
        case Plan():
            yield "anomaly_detected", node.planner
            yield "plan_rejected", node.planner
        case Legitimate():
            yield "plan_generated", node.legitimizer
        case Execute():
            yield "plan_validated", node.executer
        case _:
            raise TypeError(f"Unknown MAPLE-K role: {type(node).__name__}")
