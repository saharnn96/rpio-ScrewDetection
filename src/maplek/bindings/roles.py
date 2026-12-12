"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.monitor import Monitor
from maplek.analysis import Analysis
from maplek.plan import Plan
from maplek.legitimate import Legitimate
from maplek.execute import Execute
from maplek.runtime import subscribe

ROLE_TYPES = (Monitor, Analysis, Plan, Legitimate, Execute,)


def register_subscriptions(node):
    match node:
        case Monitor():
            subscribe("sensor_data_received", node.monitor)
        case Analysis():
            subscribe("observation_recorded", node.analysis)
        case Plan():
            subscribe("anomaly_detected", node.planner)
            subscribe("plan_rejected", node.planner)
        case Legitimate():
            subscribe("plan_generated", node.legitimizer)
        case Execute():
            subscribe("plan_validated", node.executer)
        case _:
            raise TypeError(f"Unknown MAPLE-K role: {type(node).__name__}")
