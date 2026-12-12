"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.monitor import Monitor
from maplek.analysis import Analysis
from maplek.plan import Plan
from maplek.legitimate import Legitimate
from maplek.execute import Execute
from maplek.runtime import shutdown_nodes, subscribe

ROLE_NAMES = ('Monitor', 'Analysis', 'Plan', 'Legitimate', 'Execute')


def build_roles(sections, **node_options):
    """Construct and wire the roles configured for this process, in model order."""
    nodes = []
    try:
        if "Monitor" in sections:
            monitor = Monitor(sections["Monitor"], **node_options)
            nodes.append(monitor)
            subscribe("sensor_data_received", monitor.monitor)
        if "Analysis" in sections:
            analysis = Analysis(sections["Analysis"], **node_options)
            nodes.append(analysis)
            subscribe("observation_recorded", analysis.analysis)
        if "Plan" in sections:
            plan = Plan(sections["Plan"], **node_options)
            nodes.append(plan)
            subscribe("anomaly_detected", plan.planner)
            subscribe("plan_rejected", plan.planner)
        if "Legitimate" in sections:
            legitimate = Legitimate(sections["Legitimate"], **node_options)
            nodes.append(legitimate)
            subscribe("plan_generated", legitimate.legitimizer)
        if "Execute" in sections:
            execute = Execute(sections["Execute"], **node_options)
            nodes.append(execute)
            subscribe("plan_validated", execute.executer)
    except BaseException:
        shutdown_nodes(nodes)
        raise
    return nodes
