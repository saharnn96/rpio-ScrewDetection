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


class _PortGroup:
    def __init__(self, default):
        self.default = default

    def start(self, overrides):
        self.overrides = overrides or {}
        self.target = {"properties": None}
        return self.target

    def __call__(self, template):
        level = self.overrides.get(template["name"], self.default)
        if self.target["properties"] is None:
            self.target["properties"] = []
        self.target["properties"].append({"property": {**template, "QoS": level}})


def build_wiring(qos=None):
    """Build fresh rpclpy port groups with this deployment's QoS settings."""
    qos = qos or {}
    default = qos.get("default", 10)
    wiring = {}
    knowledge_in = _PortGroup(default)
    knowledge_out = _PortGroup(default)
    event_in = _PortGroup(default)
    event_out = _PortGroup(default)

    def add_node(key):
        settings = qos.get(key, {})
        wiring[key] = {
            "knowledgeIn": knowledge_in.start(settings.get("knowledgeIn")),
            "knowledgeOut": knowledge_out.start(settings.get("knowledgeOut")),
            "eventIn": event_in.start(settings.get("eventIn")),
            "eventOut": event_out.start(settings.get("eventOut")),
        }

    add_node("Monitor_Config")
    knowledge_out(_FRAME_REF)
    knowledge_out(_ACTIVE_MODEL)
    knowledge_out(_ENTROPY_HISTORY)
    knowledge_out(_RUNNING_AVG_ENTROPY)
    knowledge_out(_IN_PLANNING)
    knowledge_out(_REPLANNING_COUNTER)
    event_in(_SENSOR_DATA_RECEIVED)
    event_out(_OBSERVATION_RECORDED)

    add_node("Analysis_Config")
    knowledge_in(_FRAME_REF)
    knowledge_in(_ACTIVE_MODEL)
    knowledge_in(_ENTROPY_HISTORY)
    knowledge_in(_IN_PLANNING)
    knowledge_out(_DETECTIONS)
    knowledge_out(_ENTROPY_HISTORY)
    knowledge_out(_RUNNING_AVG_ENTROPY)
    knowledge_out(_IN_PLANNING)
    knowledge_out(_REPLANNING_COUNTER)
    event_in(_OBSERVATION_RECORDED)
    event_out(_DETECTION_COMPLETED)
    event_out(_ANOMALY_DETECTED)
    event_out(_CYCLE_COMPLETED)

    add_node("Plan_Config")
    knowledge_in(_ACTIVE_MODEL)
    knowledge_in(_REPLANNING_COUNTER)
    knowledge_in(_IN_PLANNING)
    knowledge_out(_IN_PLANNING)
    knowledge_out(_CANDIDATE_MODEL)
    event_in(_ANOMALY_DETECTED)
    event_in(_PLAN_REJECTED)
    event_out(_PLAN_GENERATED)
    event_out(_ADAPTATION_ABORTED)

    add_node("Legitimate_Config")
    knowledge_in(_CANDIDATE_MODEL)
    knowledge_in(_RUNNING_AVG_ENTROPY)
    knowledge_in(_REPLANNING_COUNTER)
    knowledge_in(_ENTROPY_HISTORY)
    knowledge_in(_IN_PLANNING)
    knowledge_out(_LEGIT_RESULT)
    knowledge_out(_REPLANNING_COUNTER)
    knowledge_out(_IN_PLANNING)
    event_in(_PLAN_GENERATED)
    event_out(_PLAN_VALIDATED)
    event_out(_PLAN_REJECTED)
    event_out(_ADAPTATION_ABORTED)

    add_node("Execute_Config")
    knowledge_in(_LEGIT_RESULT)
    knowledge_in(_CANDIDATE_MODEL)
    knowledge_in(_ACTION_COMMAND)
    knowledge_in(_FRAME_REF)
    knowledge_in(_DETECTIONS)
    knowledge_out(_ACTIVE_MODEL)
    knowledge_out(_ACTION_COMMAND)
    knowledge_out(_ENTROPY_HISTORY)
    knowledge_out(_RUNNING_AVG_ENTROPY)
    knowledge_out(_IN_PLANNING)
    event_in(_PLAN_VALIDATED)
    event_out(_PLAN_EXECUTED)

    add_node("RobotBridge_Config")
    knowledge_in(_DETECTIONS)
    knowledge_in(_FRAME_REF)
    event_in(_DETECTION_COMPLETED)
    event_out(_SENSOR_DATA_RECEIVED)

    return wiring
