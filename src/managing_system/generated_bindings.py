"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from .correlation import emit
from .runtime import MapleNode


class MonitorBindings(MapleNode):
    def register_callbacks(self):
        self.register_event_callback(event_key="sensor_data_received", callback=self.monitor)

    def publish_observation_recorded(self, source, evidence, **extra):
        return emit(self, "observation_recorded", source, evidence=evidence, **extra)


class AnalysisBindings(MapleNode):
    def register_callbacks(self):
        self.register_event_callback(event_key="observation_recorded", callback=self.analysis)

    def publish_anomaly_detected(self, source, evidence, **extra):
        return emit(self, "anomaly_detected", source, evidence=evidence, **extra)

    def publish_cycle_completed(self, source, evidence, **extra):
        return emit(self, "cycle_completed", source, evidence=evidence, **extra)

    def publish_detection_completed(self, source, evidence, **extra):
        return emit(self, "detection_completed", source, evidence=evidence, **extra)


class PlanBindings(MapleNode):
    def register_callbacks(self):
        self.register_event_callback(event_key="anomaly_detected", callback=self.planner)
        self.register_event_callback(event_key="plan_rejected", callback=self.planner)

    def publish_adaptation_aborted(self, source, evidence, **extra):
        return emit(self, "adaptation_aborted", source, evidence=evidence, **extra)

    def publish_plan_generated(self, source, evidence, **extra):
        return emit(self, "plan_generated", source, evidence=evidence, **extra)


class LegitimateBindings(MapleNode):
    def register_callbacks(self):
        self.register_event_callback(event_key="plan_generated", callback=self.legitimizer)

    def publish_adaptation_aborted(self, source, evidence, **extra):
        return emit(self, "adaptation_aborted", source, evidence=evidence, **extra)

    def publish_plan_rejected(self, source, evidence, **extra):
        return emit(self, "plan_rejected", source, evidence=evidence, **extra)

    def publish_plan_validated(self, source, evidence, **extra):
        return emit(self, "plan_validated", source, evidence=evidence, **extra)


class ExecuteBindings(MapleNode):
    def register_callbacks(self):
        self.register_event_callback(event_key="plan_validated", callback=self.executer)

    def publish_plan_executed(self, source, evidence, **extra):
        return emit(self, "plan_executed", source, evidence=evidence, **extra)


def deployment_nodes():
    from .nodes import Monitor, Analysis, Plan, Legitimate, Execute

    return (
        (Monitor, "Monitor_Config"),
        (Analysis, "Analysis_Config"),
        (Plan, "Plan_Config"),
        (Legitimate, "Legitimate_Config"),
        (Execute, "Execute_Config"),
    )
