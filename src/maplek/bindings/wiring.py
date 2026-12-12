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
        self.settings = settings
        self.default = default
        self.groups = {}

    def group(self, name):
        self.target = {"properties": None}
        self.groups[name] = self.target
        self.overrides = self.settings.get(name) or {}
        return self

    def add(self, template):
        if self.target["properties"] is None:
            self.target["properties"] = []
        level = self.overrides.get(template["name"], self.default)
        self.target["properties"].append({"property": {**template, "QoS": level}})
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
        .group("knowledgeIn")
        .group("knowledgeOut")
            .add(_FRAME_REF)
            .add(_ACTIVE_MODEL)
            .add(_ENTROPY_HISTORY)
            .add(_RUNNING_AVG_ENTROPY)
            .add(_IN_PLANNING)
            .add(_REPLANNING_COUNTER)
        .group("eventIn")
            .add(_SENSOR_DATA_RECEIVED)
        .group("eventOut")
            .add(_OBSERVATION_RECORDED)
    )

    (
        add_node("Analysis_Config")
        .group("knowledgeIn")
            .add(_FRAME_REF)
            .add(_ACTIVE_MODEL)
            .add(_ENTROPY_HISTORY)
            .add(_IN_PLANNING)
        .group("knowledgeOut")
            .add(_DETECTIONS)
            .add(_ENTROPY_HISTORY)
            .add(_RUNNING_AVG_ENTROPY)
            .add(_IN_PLANNING)
            .add(_REPLANNING_COUNTER)
        .group("eventIn")
            .add(_OBSERVATION_RECORDED)
        .group("eventOut")
            .add(_DETECTION_COMPLETED)
            .add(_ANOMALY_DETECTED)
            .add(_CYCLE_COMPLETED)
    )

    (
        add_node("Plan_Config")
        .group("knowledgeIn")
            .add(_ACTIVE_MODEL)
            .add(_REPLANNING_COUNTER)
            .add(_IN_PLANNING)
        .group("knowledgeOut")
            .add(_IN_PLANNING)
            .add(_CANDIDATE_MODEL)
        .group("eventIn")
            .add(_ANOMALY_DETECTED)
            .add(_PLAN_REJECTED)
        .group("eventOut")
            .add(_PLAN_GENERATED)
            .add(_ADAPTATION_ABORTED)
    )

    (
        add_node("Legitimate_Config")
        .group("knowledgeIn")
            .add(_CANDIDATE_MODEL)
            .add(_RUNNING_AVG_ENTROPY)
            .add(_REPLANNING_COUNTER)
            .add(_ENTROPY_HISTORY)
            .add(_IN_PLANNING)
        .group("knowledgeOut")
            .add(_LEGIT_RESULT)
            .add(_REPLANNING_COUNTER)
            .add(_IN_PLANNING)
        .group("eventIn")
            .add(_PLAN_GENERATED)
        .group("eventOut")
            .add(_PLAN_VALIDATED)
            .add(_PLAN_REJECTED)
            .add(_ADAPTATION_ABORTED)
    )

    (
        add_node("Execute_Config")
        .group("knowledgeIn")
            .add(_LEGIT_RESULT)
            .add(_CANDIDATE_MODEL)
            .add(_ACTION_COMMAND)
            .add(_FRAME_REF)
            .add(_DETECTIONS)
        .group("knowledgeOut")
            .add(_ACTIVE_MODEL)
            .add(_ACTION_COMMAND)
            .add(_ENTROPY_HISTORY)
            .add(_RUNNING_AVG_ENTROPY)
            .add(_IN_PLANNING)
        .group("eventIn")
            .add(_PLAN_VALIDATED)
        .group("eventOut")
            .add(_PLAN_EXECUTED)
    )

    (
        add_node("RobotBridge_Config")
        .group("knowledgeIn")
            .add(_DETECTIONS)
            .add(_FRAME_REF)
        .group("knowledgeOut")
        .group("eventIn")
            .add(_DETECTION_COMPLETED)
        .group("eventOut")
            .add(_SENSOR_DATA_RECEIVED)
    )

    return wiring
