"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.monitor import Monitor
from maplek.analysis import Analysis
from maplek.plan import Plan
from maplek.legitimate import Legitimate
from maplek.execute import Execute

NODE_BINDINGS = {
    Monitor: {
        "sensor_data_received": Monitor.monitor,
    },
    Analysis: {
        "observation_recorded": Analysis.analysis,
    },
    Plan: {
        "anomaly_detected": Plan.planner,
        "plan_rejected": Plan.planner,
    },
    Legitimate: {
        "plan_generated": Legitimate.legitimizer,
    },
    Execute: {
        "plan_validated": Execute.executer,
    },
}
