"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""


def node_types():
    from managing_system.monitor import Monitor
    from managing_system.analysis import Analysis
    from managing_system.plan import Plan
    from managing_system.legitimate import Legitimate
    from managing_system.execute import Execute

    return Monitor, Analysis, Plan, Legitimate, Execute
