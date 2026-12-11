"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.monitor import Monitor
from maplek.analysis import Analysis
from maplek.plan import Plan
from maplek.legitimate import Legitimate
from maplek.execute import Execute

NODE_BINDINGS = {
    Monitor: {
        "sensor_data_received": "monitor",
    },
    Analysis: {
        "observation_recorded": "analysis",
    },
    Plan: {
        "anomaly_detected": "planner",
        "plan_rejected": "planner",
    },
    Legitimate: {
        "plan_generated": "legitimizer",
    },
    Execute: {
        "plan_validated": "executer",
    },
}
