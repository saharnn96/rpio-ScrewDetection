"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.monitor import Monitor
from maplek.analysis import Analysis
from maplek.plan import Plan
from maplek.legitimate import Legitimate
from maplek.execute import Execute
from maplek.runtime import subscribe


def build_monitor(create):
    node = create(Monitor)
    subscribe("sensor_data_received", node.monitor)
    return node


def build_analysis(create):
    node = create(Analysis)
    subscribe("observation_recorded", node.analysis)
    return node


def build_plan(create):
    node = create(Plan)
    subscribe("anomaly_detected", node.planner)
    subscribe("plan_rejected", node.planner)
    return node


def build_legitimate(create):
    node = create(Legitimate)
    subscribe("plan_generated", node.legitimizer)
    return node


def build_execute(create):
    node = create(Execute)
    subscribe("plan_validated", node.executer)
    return node


ROLE_BUILDERS = {
    Monitor: build_monitor,
    Analysis: build_analysis,
    Plan: build_plan,
    Legitimate: build_legitimate,
    Execute: build_execute,
}
