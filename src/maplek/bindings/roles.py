"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from operator import attrgetter
from uuid import uuid4

from maplek.monitor import Monitor
from maplek.analysis import Analysis
from maplek.plan import Plan
from maplek.legitimate import Legitimate
from maplek.execute import Execute
from maplek.runtime import shutdown_nodes, subscribe

SUBSCRIPTIONS = {
    Monitor: (
        ("sensor_data_received", attrgetter(Monitor.monitor.__name__)),
    ),
    Analysis: (
        ("observation_recorded", attrgetter(Analysis.analysis.__name__)),
    ),
    Plan: (
        ("anomaly_detected", attrgetter(Plan.planner.__name__)),
        ("plan_rejected", attrgetter(Plan.planner.__name__)),
    ),
    Legitimate: (
        ("plan_generated", attrgetter(Legitimate.legitimizer.__name__)),
    ),
    Execute: (
        ("plan_validated", attrgetter(Execute.executer.__name__)),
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
            for event, bound_callback in subscriptions:
                subscribe(event, bound_callback(node))
    except BaseException:
        shutdown_nodes(nodes)
        raise
    return nodes
