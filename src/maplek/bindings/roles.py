"""Generated from AADL by docs/tools/check_robochart.py --write-python. Do not edit."""
from uuid import uuid4

from maplek.bindings import events
from maplek.runtime import shutdown_nodes, subscribe

# Handwritten rpclpy nodes in model order.
from maplek.monitor import Monitor
from maplek.analysis import Analysis
from maplek.plan import Plan
from maplek.legitimate import Legitimate
from maplek.execute import Execute

ROLES = ('Monitor', 'Analysis', 'Plan', 'Legitimate', 'Execute')
MODEL_SHA256 = "688b2a1d68b52f71783c523c6c2031d6b4a7fad48d7b2ae0081621793b368f7a"
ROLE_CONFIG_KEYS = {role: f"{role}_Config" for role in ROLES}
INPUT_CONFIG_KEY = ROLE_CONFIG_KEYS["Monitor"]
BRIDGE_CONFIG_KEY = "RobotBridge_Config"
ADAPTATION_CONFIG_KEY = "Adaptation_Config"


def build_roles(config, *, only=None, run_id=None, **node_options):
    """Bind the selected nodes to their modelled triggers before build_nodes starts them."""
    if run_id is None:
        run_id = uuid4().hex

    def section(key):
        config[key] = {**(config.get(key) or {}), "run_id": run_id}
        return config[key]

    section(BRIDGE_CONFIG_KEY)
    nodes = []
    try:
        if only in (None, "Monitor"):
            node = Monitor(section(ROLE_CONFIG_KEYS["Monitor"]), **node_options)
            nodes.append(node)
            subscribe(events.SENSOR_DATA_RECEIVED, node.monitor)
        if only in (None, "Analysis"):
            node = Analysis(section(ROLE_CONFIG_KEYS["Analysis"]), **node_options)
            nodes.append(node)
            subscribe(events.OBSERVATION_RECORDED, node.analysis)
        if only in (None, "Plan"):
            node = Plan(section(ROLE_CONFIG_KEYS["Plan"]), **node_options)
            nodes.append(node)
            subscribe(events.ANOMALY_DETECTED, node.planner)
            subscribe(events.PLAN_REJECTED, node.planner)
        if only in (None, "Legitimate"):
            node = Legitimate(section(ROLE_CONFIG_KEYS["Legitimate"]), **node_options)
            nodes.append(node)
            subscribe(events.PLAN_GENERATED, node.legitimizer)
        if only in (None, "Execute"):
            node = Execute(section(ROLE_CONFIG_KEYS["Execute"]), **node_options)
            nodes.append(node)
            subscribe(events.PLAN_VALIDATED, node.executer)
    except BaseException:
        shutdown_nodes(nodes)
        raise
    return nodes
