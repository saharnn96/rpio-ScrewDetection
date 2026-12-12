"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.monitor import Monitor
from maplek.analysis import Analysis
from maplek.plan import Plan
from maplek.legitimate import Legitimate
from maplek.execute import Execute
from maplek.runtime import subscribe


def build_roles(create):
    """Create and subscribe each role. A factory returns None for roles hosted elsewhere."""
    if (monitor := create(Monitor)) is not None:
        subscribe("sensor_data_received", monitor.monitor)
    if (analysis := create(Analysis)) is not None:
        subscribe("observation_recorded", analysis.analysis)
    if (plan := create(Plan)) is not None:
        subscribe("anomaly_detected", plan.planner)
        subscribe("plan_rejected", plan.planner)
    if (legitimate := create(Legitimate)) is not None:
        subscribe("plan_generated", legitimate.legitimizer)
    if (execute := create(Execute)) is not None:
        subscribe("plan_validated", execute.executer)
