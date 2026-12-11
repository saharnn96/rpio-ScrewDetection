"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from functools import partialmethod

from .correlation import emit
from .runtime import MapleNode


class Monitor(MapleNode):
    def register_callbacks(self):
        self.register_event_callback(event_key="sensor_data_received", callback=self.monitor)

    observation_recorded = partialmethod(emit, "observation_recorded")


class Analysis(MapleNode):
    def register_callbacks(self):
        self.register_event_callback(event_key="observation_recorded", callback=self.analysis)

    anomaly_detected = partialmethod(emit, "anomaly_detected")
    cycle_completed = partialmethod(emit, "cycle_completed")
    detection_completed = partialmethod(emit, "detection_completed")


class Plan(MapleNode):
    def register_callbacks(self):
        self.register_event_callback(event_key="anomaly_detected", callback=self.planner)
        self.register_event_callback(event_key="plan_rejected", callback=self.planner)

    adaptation_aborted = partialmethod(emit, "adaptation_aborted")
    plan_generated = partialmethod(emit, "plan_generated")


class Legitimate(MapleNode):
    def register_callbacks(self):
        self.register_event_callback(event_key="plan_generated", callback=self.legitimizer)

    adaptation_aborted = partialmethod(emit, "adaptation_aborted")
    plan_rejected = partialmethod(emit, "plan_rejected")
    plan_validated = partialmethod(emit, "plan_validated")


class Execute(MapleNode):
    def register_callbacks(self):
        self.register_event_callback(event_key="plan_validated", callback=self.executer)

    plan_executed = partialmethod(emit, "plan_executed")


def node_types():
    from .nodes import Monitor, Analysis, Plan, Legitimate, Execute

    return Monitor, Analysis, Plan, Legitimate, Execute
