"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from uuid import uuid4

from maplek.monitor import Monitor
from maplek.analysis import Analysis
from maplek.plan import Plan
from maplek.legitimate import Legitimate
from maplek.execute import Execute
from maplek.runtime import shutdown_nodes, subscribe


def build_roles(config, *, only=None, run_id=None, **node_options):
    """Construct and wire the roles configured for this process, in model order."""
    if run_id is None:
        run_id = uuid4().hex

    def section(key):
        config[key] = {**(config.get(key) or {}), "run_id": run_id}
        return config[key]

    section("RobotBridge_Config")
    nodes = []
    try:
        if only in (None, "Monitor"):
            node = Monitor(section("Monitor_Config"), **node_options)
            nodes.append(node)
            subscribe("sensor_data_received", node.monitor)
        if only in (None, "Analysis"):
            node = Analysis(section("Analysis_Config"), **node_options)
            nodes.append(node)
            subscribe("observation_recorded", node.analysis)
        if only in (None, "Plan"):
            node = Plan(section("Plan_Config"), **node_options)
            nodes.append(node)
            subscribe("anomaly_detected", node.planner)
            subscribe("plan_rejected", node.planner)
        if only in (None, "Legitimate"):
            node = Legitimate(section("Legitimate_Config"), **node_options)
            nodes.append(node)
            subscribe("plan_generated", node.legitimizer)
        if only in (None, "Execute"):
            node = Execute(section("Execute_Config"), **node_options)
            nodes.append(node)
            subscribe("plan_validated", node.executer)
    except BaseException:
        shutdown_nodes(nodes)
        raise
    return nodes
