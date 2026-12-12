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


def _port(template, overrides, default):
    level = overrides.get(template["name"], default) if overrides else default
    return {"property": {**template, "QoS": level}}


def build_wiring(qos=None):
    """Build fresh rpclpy port groups with this deployment's QoS settings."""
    qos = qos or {}
    default = qos.get("default", 10)
    wiring = {}

    node_qos = qos.get("Monitor_Config", {})
    knowledge_out = node_qos.get("knowledgeOut")
    event_in = node_qos.get("eventIn")
    event_out = node_qos.get("eventOut")
    wiring["Monitor_Config"] = {
        "knowledgeIn": {"properties": None},
        "knowledgeOut": {"properties": [
            _port(_FRAME_REF, knowledge_out, default),
            _port(_ACTIVE_MODEL, knowledge_out, default),
            _port(_ENTROPY_HISTORY, knowledge_out, default),
            _port(_RUNNING_AVG_ENTROPY, knowledge_out, default),
            _port(_IN_PLANNING, knowledge_out, default),
            _port(_REPLANNING_COUNTER, knowledge_out, default),
        ]},
        "eventIn": {"properties": [
            _port(_SENSOR_DATA_RECEIVED, event_in, default),
        ]},
        "eventOut": {"properties": [
            _port(_OBSERVATION_RECORDED, event_out, default),
        ]},
    }

    node_qos = qos.get("Analysis_Config", {})
    knowledge_in = node_qos.get("knowledgeIn")
    knowledge_out = node_qos.get("knowledgeOut")
    event_in = node_qos.get("eventIn")
    event_out = node_qos.get("eventOut")
    wiring["Analysis_Config"] = {
        "knowledgeIn": {"properties": [
            _port(_FRAME_REF, knowledge_in, default),
            _port(_ACTIVE_MODEL, knowledge_in, default),
            _port(_ENTROPY_HISTORY, knowledge_in, default),
            _port(_IN_PLANNING, knowledge_in, default),
        ]},
        "knowledgeOut": {"properties": [
            _port(_DETECTIONS, knowledge_out, default),
            _port(_ENTROPY_HISTORY, knowledge_out, default),
            _port(_RUNNING_AVG_ENTROPY, knowledge_out, default),
            _port(_IN_PLANNING, knowledge_out, default),
            _port(_REPLANNING_COUNTER, knowledge_out, default),
        ]},
        "eventIn": {"properties": [
            _port(_OBSERVATION_RECORDED, event_in, default),
        ]},
        "eventOut": {"properties": [
            _port(_DETECTION_COMPLETED, event_out, default),
            _port(_ANOMALY_DETECTED, event_out, default),
            _port(_CYCLE_COMPLETED, event_out, default),
        ]},
    }

    node_qos = qos.get("Plan_Config", {})
    knowledge_in = node_qos.get("knowledgeIn")
    knowledge_out = node_qos.get("knowledgeOut")
    event_in = node_qos.get("eventIn")
    event_out = node_qos.get("eventOut")
    wiring["Plan_Config"] = {
        "knowledgeIn": {"properties": [
            _port(_ACTIVE_MODEL, knowledge_in, default),
            _port(_REPLANNING_COUNTER, knowledge_in, default),
            _port(_IN_PLANNING, knowledge_in, default),
        ]},
        "knowledgeOut": {"properties": [
            _port(_IN_PLANNING, knowledge_out, default),
            _port(_CANDIDATE_MODEL, knowledge_out, default),
        ]},
        "eventIn": {"properties": [
            _port(_ANOMALY_DETECTED, event_in, default),
            _port(_PLAN_REJECTED, event_in, default),
        ]},
        "eventOut": {"properties": [
            _port(_PLAN_GENERATED, event_out, default),
            _port(_ADAPTATION_ABORTED, event_out, default),
        ]},
    }

    node_qos = qos.get("Legitimate_Config", {})
    knowledge_in = node_qos.get("knowledgeIn")
    knowledge_out = node_qos.get("knowledgeOut")
    event_in = node_qos.get("eventIn")
    event_out = node_qos.get("eventOut")
    wiring["Legitimate_Config"] = {
        "knowledgeIn": {"properties": [
            _port(_CANDIDATE_MODEL, knowledge_in, default),
            _port(_RUNNING_AVG_ENTROPY, knowledge_in, default),
            _port(_REPLANNING_COUNTER, knowledge_in, default),
            _port(_ENTROPY_HISTORY, knowledge_in, default),
            _port(_IN_PLANNING, knowledge_in, default),
        ]},
        "knowledgeOut": {"properties": [
            _port(_LEGIT_RESULT, knowledge_out, default),
            _port(_REPLANNING_COUNTER, knowledge_out, default),
            _port(_IN_PLANNING, knowledge_out, default),
        ]},
        "eventIn": {"properties": [
            _port(_PLAN_GENERATED, event_in, default),
        ]},
        "eventOut": {"properties": [
            _port(_PLAN_VALIDATED, event_out, default),
            _port(_PLAN_REJECTED, event_out, default),
            _port(_ADAPTATION_ABORTED, event_out, default),
        ]},
    }

    node_qos = qos.get("Execute_Config", {})
    knowledge_in = node_qos.get("knowledgeIn")
    knowledge_out = node_qos.get("knowledgeOut")
    event_in = node_qos.get("eventIn")
    event_out = node_qos.get("eventOut")
    wiring["Execute_Config"] = {
        "knowledgeIn": {"properties": [
            _port(_LEGIT_RESULT, knowledge_in, default),
            _port(_CANDIDATE_MODEL, knowledge_in, default),
            _port(_ACTION_COMMAND, knowledge_in, default),
            _port(_FRAME_REF, knowledge_in, default),
            _port(_DETECTIONS, knowledge_in, default),
        ]},
        "knowledgeOut": {"properties": [
            _port(_ACTIVE_MODEL, knowledge_out, default),
            _port(_ACTION_COMMAND, knowledge_out, default),
            _port(_ENTROPY_HISTORY, knowledge_out, default),
            _port(_RUNNING_AVG_ENTROPY, knowledge_out, default),
            _port(_IN_PLANNING, knowledge_out, default),
        ]},
        "eventIn": {"properties": [
            _port(_PLAN_VALIDATED, event_in, default),
        ]},
        "eventOut": {"properties": [
            _port(_PLAN_EXECUTED, event_out, default),
        ]},
    }

    node_qos = qos.get("RobotBridge_Config", {})
    knowledge_in = node_qos.get("knowledgeIn")
    event_in = node_qos.get("eventIn")
    event_out = node_qos.get("eventOut")
    wiring["RobotBridge_Config"] = {
        "knowledgeIn": {"properties": [
            _port(_DETECTIONS, knowledge_in, default),
            _port(_FRAME_REF, knowledge_in, default),
        ]},
        "knowledgeOut": {"properties": None},
        "eventIn": {"properties": [
            _port(_DETECTION_COMPLETED, event_in, default),
        ]},
        "eventOut": {"properties": [
            _port(_SENSOR_DATA_RECEIVED, event_out, default),
        ]},
    }
    return wiring
