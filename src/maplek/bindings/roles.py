"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from uuid import uuid4

from maplek.monitor import Monitor
from maplek.analysis import Analysis
from maplek.plan import Plan
from maplek.legitimate import Legitimate
from maplek.execute import Execute
from maplek.runtime import shutdown_nodes, subscribe

SUBSCRIPTIONS = {
    Monitor: lambda node: (
        ("sensor_data_received", node.monitor),
    ),
    Analysis: lambda node: (
        ("observation_recorded", node.analysis),
    ),
    Plan: lambda node: (
        ("anomaly_detected", node.planner),
        ("plan_rejected", node.planner),
    ),
    Legitimate: lambda node: (
        ("plan_generated", node.legitimizer),
    ),
    Execute: lambda node: (
        ("plan_validated", node.executer),
    ),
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
        for role, subscriptions in SUBSCRIPTIONS.items():
            if only is not None and role.__name__ != only:
                continue
            node = role(section(f"{role.__name__}_Config"), **node_options)
            nodes.append(node)
            for event, callback in subscriptions(node):
                subscribe(event, callback)
    except BaseException:
        shutdown_nodes(nodes)
        raise
    return nodes
