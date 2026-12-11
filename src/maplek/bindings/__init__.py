"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.bindings import monitor, analysis, plan, legitimate, execute


def node_bindings():
    from maplek.monitor import Monitor
    from maplek.analysis import Analysis
    from maplek.plan import Plan
    from maplek.legitimate import Legitimate
    from maplek.execute import Execute

    return {
        Monitor: monitor.CALLBACKS,
        Analysis: analysis.CALLBACKS,
        Plan: plan.CALLBACKS,
        Legitimate: legitimate.CALLBACKS,
        Execute: execute.CALLBACKS,
    }


def node_types():
    return tuple(node_bindings())
