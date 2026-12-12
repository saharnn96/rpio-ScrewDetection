"""Generated from AADL by docs/tools/check_robochart.py --write-python. Do not edit."""
from maplek.bindings import events

# Shared rpclpy properties. Each deployment adds QoS to a fresh copy.
_ACTION_COMMAND = {'type': 'data', 'name': 'ActionCommand', 'class': 'ActionCommand', 'topic': '/action_command'}
_ACTIVE_MODEL = {'type': 'data', 'name': 'ActiveModel', 'class': 'ActiveModel', 'topic': '/active_model'}
_ADAPTATION_ABORTED = {'type': 'event', 'name': events.ADAPTATION_ABORTED, 'class': '-', 'topic': events.ADAPTATION_ABORTED}
_ANOMALY_DETECTED = {'type': 'event', 'name': events.ANOMALY_DETECTED, 'class': '-', 'topic': events.ANOMALY_DETECTED}
_CANDIDATE_MODEL = {'type': 'data', 'name': 'CandidateModel', 'class': 'CandidateModel', 'topic': '/candidate_model'}
_CYCLE_COMPLETED = {'type': 'event', 'name': events.CYCLE_COMPLETED, 'class': '-', 'topic': events.CYCLE_COMPLETED}
_DETECTIONS = {'type': 'data', 'name': 'Detections', 'class': 'Detections', 'topic': '/detections'}
_DETECTION_COMPLETED = {'type': 'event', 'name': events.DETECTION_COMPLETED, 'class': '-', 'topic': events.DETECTION_COMPLETED}
_ENTROPY_HISTORY = {'type': 'data', 'name': 'EntropyHistory', 'class': 'EntropyHistory', 'topic': '/entropy_history'}
_FRAME_REF = {'type': 'data', 'name': 'FrameRef', 'class': 'FrameRef', 'topic': '/frame_ref'}
_IN_PLANNING = {'type': 'data', 'name': 'InPlanning', 'class': 'InPlanning', 'topic': '/in_planning'}
_LEGIT_RESULT = {'type': 'data', 'name': 'LegitResult', 'class': 'LegitResult', 'topic': '/legit_result'}
_OBSERVATION_RECORDED = {'type': 'event', 'name': events.OBSERVATION_RECORDED, 'class': '-', 'topic': events.OBSERVATION_RECORDED}
_PLAN_EXECUTED = {'type': 'event', 'name': events.PLAN_EXECUTED, 'class': '-', 'topic': events.PLAN_EXECUTED}
_PLAN_GENERATED = {'type': 'event', 'name': events.PLAN_GENERATED, 'class': '-', 'topic': events.PLAN_GENERATED}
_PLAN_REJECTED = {'type': 'event', 'name': events.PLAN_REJECTED, 'class': '-', 'topic': events.PLAN_REJECTED}
_PLAN_VALIDATED = {'type': 'event', 'name': events.PLAN_VALIDATED, 'class': '-', 'topic': events.PLAN_VALIDATED}
_REPLANNING_COUNTER = {'type': 'data', 'name': 'ReplanningCounter', 'class': 'ReplanningCounter', 'topic': '/replanning_counter'}
_RUNNING_AVG_ENTROPY = {'type': 'data', 'name': 'RunningAvgEntropy', 'class': 'RunningAvgEntropy', 'topic': '/running_avg_entropy'}
_SENSOR_DATA_RECEIVED = {'type': 'event', 'name': events.SENSOR_DATA_RECEIVED, 'class': '-', 'topic': events.SENSOR_DATA_RECEIVED}


class _Ports:
    def __init__(self, settings, default):
        self.default = default
        self.groups = {}
        self._bindings = {}

        def group(name):
            target = {"properties": None}
            self.groups[name] = target
            self._bindings[name] = target, settings.get(name)

        group("knowledgeIn")
        group("knowledgeOut")
        group("eventIn")
        group("eventOut")

    def add(self, group, template):
        target, overrides = self._bindings[group]
        if target["properties"] is None:
            target["properties"] = []
        level = overrides.get(template["name"], self.default) if overrides else self.default
        target["properties"].append({"property": {**template, "QoS": level}})
        return self


def build_wiring(qos=None):
    """Build fresh rpclpy port groups with this deployment's QoS settings."""
    qos = qos or {}
    default = qos.get("default", 10)
    wiring = {}

    def add_node(key):
        ports = _Ports(qos.get(key, {}), default)
        wiring[key] = ports.groups
        return ports

    (
        add_node("Monitor_Config")
        .add("knowledgeOut", _FRAME_REF)
        .add("knowledgeOut", _ACTIVE_MODEL)
        .add("knowledgeOut", _ENTROPY_HISTORY)
        .add("knowledgeOut", _RUNNING_AVG_ENTROPY)
        .add("knowledgeOut", _IN_PLANNING)
        .add("knowledgeOut", _REPLANNING_COUNTER)
        .add("eventIn", _SENSOR_DATA_RECEIVED)
        .add("eventOut", _OBSERVATION_RECORDED)
    )

    (
        add_node("Analysis_Config")
        .add("knowledgeIn", _FRAME_REF)
        .add("knowledgeIn", _ACTIVE_MODEL)
        .add("knowledgeIn", _ENTROPY_HISTORY)
        .add("knowledgeIn", _IN_PLANNING)
        .add("knowledgeOut", _DETECTIONS)
        .add("knowledgeOut", _ENTROPY_HISTORY)
        .add("knowledgeOut", _RUNNING_AVG_ENTROPY)
        .add("knowledgeOut", _IN_PLANNING)
        .add("knowledgeOut", _REPLANNING_COUNTER)
        .add("eventIn", _OBSERVATION_RECORDED)
        .add("eventOut", _DETECTION_COMPLETED)
        .add("eventOut", _ANOMALY_DETECTED)
        .add("eventOut", _CYCLE_COMPLETED)
    )

    (
        add_node("Plan_Config")
        .add("knowledgeIn", _ACTIVE_MODEL)
        .add("knowledgeIn", _REPLANNING_COUNTER)
        .add("knowledgeIn", _IN_PLANNING)
        .add("knowledgeOut", _IN_PLANNING)
        .add("knowledgeOut", _CANDIDATE_MODEL)
        .add("eventIn", _ANOMALY_DETECTED)
        .add("eventIn", _PLAN_REJECTED)
        .add("eventOut", _PLAN_GENERATED)
        .add("eventOut", _ADAPTATION_ABORTED)
    )

    (
        add_node("Legitimate_Config")
        .add("knowledgeIn", _CANDIDATE_MODEL)
        .add("knowledgeIn", _RUNNING_AVG_ENTROPY)
        .add("knowledgeIn", _REPLANNING_COUNTER)
        .add("knowledgeIn", _ENTROPY_HISTORY)
        .add("knowledgeIn", _IN_PLANNING)
        .add("knowledgeOut", _LEGIT_RESULT)
        .add("knowledgeOut", _REPLANNING_COUNTER)
        .add("knowledgeOut", _IN_PLANNING)
        .add("eventIn", _PLAN_GENERATED)
        .add("eventOut", _PLAN_VALIDATED)
        .add("eventOut", _PLAN_REJECTED)
        .add("eventOut", _ADAPTATION_ABORTED)
    )

    (
        add_node("Execute_Config")
        .add("knowledgeIn", _LEGIT_RESULT)
        .add("knowledgeIn", _CANDIDATE_MODEL)
        .add("knowledgeIn", _ACTION_COMMAND)
        .add("knowledgeIn", _FRAME_REF)
        .add("knowledgeIn", _DETECTIONS)
        .add("knowledgeOut", _ACTIVE_MODEL)
        .add("knowledgeOut", _ACTION_COMMAND)
        .add("knowledgeOut", _ENTROPY_HISTORY)
        .add("knowledgeOut", _RUNNING_AVG_ENTROPY)
        .add("knowledgeOut", _IN_PLANNING)
        .add("eventIn", _PLAN_VALIDATED)
        .add("eventOut", _PLAN_EXECUTED)
    )

    (
        add_node("RobotBridge_Config")
        .add("knowledgeIn", _DETECTIONS)
        .add("knowledgeIn", _FRAME_REF)
        .add("eventIn", _DETECTION_COMPLETED)
        .add("eventOut", _SENSOR_DATA_RECEIVED)
    )

    return wiring
