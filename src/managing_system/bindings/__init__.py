"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""


def node_types():
    from ..monitor import Monitor
    from ..analysis import Analysis
    from ..plan import Plan
    from ..legitimate import Legitimate
    from ..execute import Execute

    return Monitor, Analysis, Plan, Legitimate, Execute
