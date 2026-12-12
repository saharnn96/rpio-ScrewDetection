"""Generated from AADL by docs/tools/check_robochart.py --write-python. Do not edit."""
from types import SimpleNamespace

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


def build_wiring(qos=None):
    """Build fresh rpclpy port groups with this deployment's QoS settings."""
    qos = qos or {}
    default = qos.get("default", 10)
    wiring = {}

    def with_qos(overrides):
        def _port(template):
            level = overrides.get(template["name"], default) if overrides else default
            return {"property": {**template, "QoS": level}}
        return _port

    def node_ports(key):
        settings = qos.get(key, {})
        return SimpleNamespace(
            knowledge_in=with_qos(settings.get("knowledgeIn")),
            knowledge_out=with_qos(settings.get("knowledgeOut")),
            event_in=with_qos(settings.get("eventIn")),
            event_out=with_qos(settings.get("eventOut")),
        )

    ports = node_ports("Monitor_Config")
    wiring["Monitor_Config"] = {
        "knowledgeIn": {"properties": None},
        "knowledgeOut": {"properties": [
            ports.knowledge_out(_FRAME_REF),
            ports.knowledge_out(_ACTIVE_MODEL),
            ports.knowledge_out(_ENTROPY_HISTORY),
            ports.knowledge_out(_RUNNING_AVG_ENTROPY),
            ports.knowledge_out(_IN_PLANNING),
            ports.knowledge_out(_REPLANNING_COUNTER),
        ]},
        "eventIn": {"properties": [
            ports.event_in(_SENSOR_DATA_RECEIVED),
        ]},
        "eventOut": {"properties": [
            ports.event_out(_OBSERVATION_RECORDED),
        ]},
    }

    ports = node_ports("Analysis_Config")
    wiring["Analysis_Config"] = {
        "knowledgeIn": {"properties": [
            ports.knowledge_in(_FRAME_REF),
            ports.knowledge_in(_ACTIVE_MODEL),
            ports.knowledge_in(_ENTROPY_HISTORY),
            ports.knowledge_in(_IN_PLANNING),
        ]},
        "knowledgeOut": {"properties": [
            ports.knowledge_out(_DETECTIONS),
            ports.knowledge_out(_ENTROPY_HISTORY),
            ports.knowledge_out(_RUNNING_AVG_ENTROPY),
            ports.knowledge_out(_IN_PLANNING),
            ports.knowledge_out(_REPLANNING_COUNTER),
        ]},
        "eventIn": {"properties": [
            ports.event_in(_OBSERVATION_RECORDED),
        ]},
        "eventOut": {"properties": [
            ports.event_out(_DETECTION_COMPLETED),
            ports.event_out(_ANOMALY_DETECTED),
            ports.event_out(_CYCLE_COMPLETED),
        ]},
    }

    ports = node_ports("Plan_Config")
    wiring["Plan_Config"] = {
        "knowledgeIn": {"properties": [
            ports.knowledge_in(_ACTIVE_MODEL),
            ports.knowledge_in(_REPLANNING_COUNTER),
            ports.knowledge_in(_IN_PLANNING),
        ]},
        "knowledgeOut": {"properties": [
            ports.knowledge_out(_IN_PLANNING),
            ports.knowledge_out(_CANDIDATE_MODEL),
        ]},
        "eventIn": {"properties": [
            ports.event_in(_ANOMALY_DETECTED),
            ports.event_in(_PLAN_REJECTED),
        ]},
        "eventOut": {"properties": [
            ports.event_out(_PLAN_GENERATED),
            ports.event_out(_ADAPTATION_ABORTED),
        ]},
    }

    ports = node_ports("Legitimate_Config")
    wiring["Legitimate_Config"] = {
        "knowledgeIn": {"properties": [
            ports.knowledge_in(_CANDIDATE_MODEL),
            ports.knowledge_in(_RUNNING_AVG_ENTROPY),
            ports.knowledge_in(_REPLANNING_COUNTER),
            ports.knowledge_in(_ENTROPY_HISTORY),
            ports.knowledge_in(_IN_PLANNING),
        ]},
        "knowledgeOut": {"properties": [
            ports.knowledge_out(_LEGIT_RESULT),
            ports.knowledge_out(_REPLANNING_COUNTER),
            ports.knowledge_out(_IN_PLANNING),
        ]},
        "eventIn": {"properties": [
            ports.event_in(_PLAN_GENERATED),
        ]},
        "eventOut": {"properties": [
            ports.event_out(_PLAN_VALIDATED),
            ports.event_out(_PLAN_REJECTED),
            ports.event_out(_ADAPTATION_ABORTED),
        ]},
    }

    ports = node_ports("Execute_Config")
    wiring["Execute_Config"] = {
        "knowledgeIn": {"properties": [
            ports.knowledge_in(_LEGIT_RESULT),
            ports.knowledge_in(_CANDIDATE_MODEL),
            ports.knowledge_in(_ACTION_COMMAND),
            ports.knowledge_in(_FRAME_REF),
            ports.knowledge_in(_DETECTIONS),
        ]},
        "knowledgeOut": {"properties": [
            ports.knowledge_out(_ACTIVE_MODEL),
            ports.knowledge_out(_ACTION_COMMAND),
            ports.knowledge_out(_ENTROPY_HISTORY),
            ports.knowledge_out(_RUNNING_AVG_ENTROPY),
            ports.knowledge_out(_IN_PLANNING),
        ]},
        "eventIn": {"properties": [
            ports.event_in(_PLAN_VALIDATED),
        ]},
        "eventOut": {"properties": [
            ports.event_out(_PLAN_EXECUTED),
        ]},
    }

    ports = node_ports("RobotBridge_Config")
    wiring["RobotBridge_Config"] = {
        "knowledgeIn": {"properties": [
            ports.knowledge_in(_DETECTIONS),
            ports.knowledge_in(_FRAME_REF),
        ]},
        "knowledgeOut": {"properties": None},
        "eventIn": {"properties": [
            ports.event_in(_DETECTION_COMPLETED),
        ]},
        "eventOut": {"properties": [
            ports.event_out(_SENSOR_DATA_RECEIVED),
        ]},
    }
    return wiring
