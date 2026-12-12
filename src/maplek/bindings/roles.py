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
        if only is None or only == "Monitor":
            monitor = Monitor(section("Monitor_Config"), **node_options)
            nodes.append(monitor)
            subscribe("sensor_data_received", monitor.monitor)
        if only is None or only == "Analysis":
            analysis = Analysis(section("Analysis_Config"), **node_options)
            nodes.append(analysis)
            subscribe("observation_recorded", analysis.analysis)
        if only is None or only == "Plan":
            plan = Plan(section("Plan_Config"), **node_options)
            nodes.append(plan)
            subscribe("anomaly_detected", plan.planner)
            subscribe("plan_rejected", plan.planner)
        if only is None or only == "Legitimate":
            legitimate = Legitimate(section("Legitimate_Config"), **node_options)
            nodes.append(legitimate)
            subscribe("plan_generated", legitimate.legitimizer)
        if only is None or only == "Execute":
            execute = Execute(section("Execute_Config"), **node_options)
            nodes.append(execute)
            subscribe("plan_validated", execute.executer)
    except BaseException:
        shutdown_nodes(nodes)
        raise
    return nodes
