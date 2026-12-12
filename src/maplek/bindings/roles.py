"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from uuid import uuid4

from maplek.monitor import Monitor
from maplek.analysis import Analysis
from maplek.plan import Plan
from maplek.legitimate import Legitimate
from maplek.execute import Execute
from maplek.runtime import shutdown_nodes, subscribe


def _subscribe_monitor(node: Monitor):
    subscribe("sensor_data_received", node.monitor)


def _subscribe_analysis(node: Analysis):
    subscribe("observation_recorded", node.analysis)


def _subscribe_plan(node: Plan):
    subscribe("anomaly_detected", node.planner)
    subscribe("plan_rejected", node.planner)


def _subscribe_legitimate(node: Legitimate):
    subscribe("plan_generated", node.legitimizer)


def _subscribe_execute(node: Execute):
    subscribe("plan_validated", node.executer)


SUBSCRIPTIONS = {
    Monitor: _subscribe_monitor,
    Analysis: _subscribe_analysis,
    Plan: _subscribe_plan,
    Legitimate: _subscribe_legitimate,
    Execute: _subscribe_execute,
}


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
        for role, subscribe_node in SUBSCRIPTIONS.items():
            if only is not None and role.__name__ != only:
                continue
            node = role(section(f"{role.__name__}_Config"), **node_options)
            nodes.append(node)
            subscribe_node(node)
    except BaseException:
        shutdown_nodes(nodes)
        raise
    return nodes
