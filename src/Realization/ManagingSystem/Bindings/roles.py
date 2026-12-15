"""Generated from AADL by docs/tools/check_robochart.py --write-python. Do not edit."""
from uuid import uuid4

from Realization.ManagingSystem.Bindings import events
from Realization.ManagingSystem.runtime import shutdown_nodes, subscribe

# Handwritten rpclpy nodes in model order.
from Realization.ManagingSystem.Nodes.Monitor.Monitor import Monitor
from Realization.ManagingSystem.Nodes.Analysis.Analysis import Analysis
from Realization.ManagingSystem.Nodes.Plan.Plan import Plan
from Realization.ManagingSystem.Nodes.Legitimate.Legitimate import Legitimate
from Realization.ManagingSystem.Nodes.Execute.Execute import Execute

ROLES = ('Monitor', 'Analysis', 'Plan', 'Legitimate', 'Execute')
MODEL_SHA256 = "3a749a07daee952c5b45b71e0ee6f566f68c4bb59a55083c75a7b3f499a4da19"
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
