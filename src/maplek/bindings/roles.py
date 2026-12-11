"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.monitor import Monitor
from maplek.analysis import Analysis
from maplek.plan import Plan
from maplek.legitimate import Legitimate
from maplek.execute import Execute

NODE_BINDINGS = {
    Monitor: lambda node: {
        "sensor_data_received": node.monitor,
    },
    Analysis: lambda node: {
        "observation_recorded": node.analysis,
    },
    Plan: lambda node: {
        "anomaly_detected": node.planner,
        "plan_rejected": node.planner,
    },
    Legitimate: lambda node: {
        "plan_generated": node.legitimizer,
    },
    Execute: lambda node: {
        "plan_validated": node.executer,
    },
}
