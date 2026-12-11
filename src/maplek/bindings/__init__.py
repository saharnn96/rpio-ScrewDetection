"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""


def node_types():
    from maplek.monitor import Monitor
    from maplek.analysis import Analysis
    from maplek.plan import Plan
    from maplek.legitimate import Legitimate
    from maplek.execute import Execute

    return Monitor, Analysis, Plan, Legitimate, Execute
