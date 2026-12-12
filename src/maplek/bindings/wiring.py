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


def build_wiring(qos=None):
    """Build fresh rpclpy port groups with this deployment's QoS settings."""
    qos = qos or {}
    default = qos.get("default", 10)
    wiring = {}

    node_qos = qos.get("Monitor_Config", {})
    knowledge_out = node_qos.get("knowledgeOut", {})
    event_in = node_qos.get("eventIn", {})
    event_out = node_qos.get("eventOut", {})
    wiring["Monitor_Config"] = {
        "knowledgeIn": {"properties": None},
        "knowledgeOut": {"properties": [
            {"property": {**_FRAME_REF, "QoS": knowledge_out.get(_FRAME_REF["name"], default)}},
            {"property": {**_ACTIVE_MODEL, "QoS": knowledge_out.get(_ACTIVE_MODEL["name"], default)}},
            {"property": {**_ENTROPY_HISTORY, "QoS": knowledge_out.get(_ENTROPY_HISTORY["name"], default)}},
            {"property": {**_RUNNING_AVG_ENTROPY, "QoS": knowledge_out.get(_RUNNING_AVG_ENTROPY["name"], default)}},
            {"property": {**_IN_PLANNING, "QoS": knowledge_out.get(_IN_PLANNING["name"], default)}},
            {"property": {**_REPLANNING_COUNTER, "QoS": knowledge_out.get(_REPLANNING_COUNTER["name"], default)}},
        ]},
        "eventIn": {"properties": [
            {"property": {**_SENSOR_DATA_RECEIVED, "QoS": event_in.get(_SENSOR_DATA_RECEIVED["name"], default)}},
        ]},
        "eventOut": {"properties": [
            {"property": {**_OBSERVATION_RECORDED, "QoS": event_out.get(_OBSERVATION_RECORDED["name"], default)}},
        ]},
    }

    node_qos = qos.get("Analysis_Config", {})
    knowledge_in = node_qos.get("knowledgeIn", {})
    knowledge_out = node_qos.get("knowledgeOut", {})
    event_in = node_qos.get("eventIn", {})
    event_out = node_qos.get("eventOut", {})
    wiring["Analysis_Config"] = {
        "knowledgeIn": {"properties": [
            {"property": {**_FRAME_REF, "QoS": knowledge_in.get(_FRAME_REF["name"], default)}},
            {"property": {**_ACTIVE_MODEL, "QoS": knowledge_in.get(_ACTIVE_MODEL["name"], default)}},
            {"property": {**_ENTROPY_HISTORY, "QoS": knowledge_in.get(_ENTROPY_HISTORY["name"], default)}},
            {"property": {**_IN_PLANNING, "QoS": knowledge_in.get(_IN_PLANNING["name"], default)}},
        ]},
        "knowledgeOut": {"properties": [
            {"property": {**_DETECTIONS, "QoS": knowledge_out.get(_DETECTIONS["name"], default)}},
            {"property": {**_ENTROPY_HISTORY, "QoS": knowledge_out.get(_ENTROPY_HISTORY["name"], default)}},
            {"property": {**_RUNNING_AVG_ENTROPY, "QoS": knowledge_out.get(_RUNNING_AVG_ENTROPY["name"], default)}},
            {"property": {**_IN_PLANNING, "QoS": knowledge_out.get(_IN_PLANNING["name"], default)}},
            {"property": {**_REPLANNING_COUNTER, "QoS": knowledge_out.get(_REPLANNING_COUNTER["name"], default)}},
        ]},
        "eventIn": {"properties": [
            {"property": {**_OBSERVATION_RECORDED, "QoS": event_in.get(_OBSERVATION_RECORDED["name"], default)}},
        ]},
        "eventOut": {"properties": [
            {"property": {**_DETECTION_COMPLETED, "QoS": event_out.get(_DETECTION_COMPLETED["name"], default)}},
            {"property": {**_ANOMALY_DETECTED, "QoS": event_out.get(_ANOMALY_DETECTED["name"], default)}},
            {"property": {**_CYCLE_COMPLETED, "QoS": event_out.get(_CYCLE_COMPLETED["name"], default)}},
        ]},
    }

    node_qos = qos.get("Plan_Config", {})
    knowledge_in = node_qos.get("knowledgeIn", {})
    knowledge_out = node_qos.get("knowledgeOut", {})
    event_in = node_qos.get("eventIn", {})
    event_out = node_qos.get("eventOut", {})
    wiring["Plan_Config"] = {
        "knowledgeIn": {"properties": [
            {"property": {**_ACTIVE_MODEL, "QoS": knowledge_in.get(_ACTIVE_MODEL["name"], default)}},
            {"property": {**_REPLANNING_COUNTER, "QoS": knowledge_in.get(_REPLANNING_COUNTER["name"], default)}},
            {"property": {**_IN_PLANNING, "QoS": knowledge_in.get(_IN_PLANNING["name"], default)}},
        ]},
        "knowledgeOut": {"properties": [
            {"property": {**_IN_PLANNING, "QoS": knowledge_out.get(_IN_PLANNING["name"], default)}},
            {"property": {**_CANDIDATE_MODEL, "QoS": knowledge_out.get(_CANDIDATE_MODEL["name"], default)}},
        ]},
        "eventIn": {"properties": [
            {"property": {**_ANOMALY_DETECTED, "QoS": event_in.get(_ANOMALY_DETECTED["name"], default)}},
            {"property": {**_PLAN_REJECTED, "QoS": event_in.get(_PLAN_REJECTED["name"], default)}},
        ]},
        "eventOut": {"properties": [
            {"property": {**_PLAN_GENERATED, "QoS": event_out.get(_PLAN_GENERATED["name"], default)}},
            {"property": {**_ADAPTATION_ABORTED, "QoS": event_out.get(_ADAPTATION_ABORTED["name"], default)}},
        ]},
    }

    node_qos = qos.get("Legitimate_Config", {})
    knowledge_in = node_qos.get("knowledgeIn", {})
    knowledge_out = node_qos.get("knowledgeOut", {})
    event_in = node_qos.get("eventIn", {})
    event_out = node_qos.get("eventOut", {})
    wiring["Legitimate_Config"] = {
        "knowledgeIn": {"properties": [
            {"property": {**_CANDIDATE_MODEL, "QoS": knowledge_in.get(_CANDIDATE_MODEL["name"], default)}},
            {"property": {**_RUNNING_AVG_ENTROPY, "QoS": knowledge_in.get(_RUNNING_AVG_ENTROPY["name"], default)}},
            {"property": {**_REPLANNING_COUNTER, "QoS": knowledge_in.get(_REPLANNING_COUNTER["name"], default)}},
            {"property": {**_ENTROPY_HISTORY, "QoS": knowledge_in.get(_ENTROPY_HISTORY["name"], default)}},
            {"property": {**_IN_PLANNING, "QoS": knowledge_in.get(_IN_PLANNING["name"], default)}},
        ]},
        "knowledgeOut": {"properties": [
            {"property": {**_LEGIT_RESULT, "QoS": knowledge_out.get(_LEGIT_RESULT["name"], default)}},
            {"property": {**_REPLANNING_COUNTER, "QoS": knowledge_out.get(_REPLANNING_COUNTER["name"], default)}},
            {"property": {**_IN_PLANNING, "QoS": knowledge_out.get(_IN_PLANNING["name"], default)}},
        ]},
        "eventIn": {"properties": [
            {"property": {**_PLAN_GENERATED, "QoS": event_in.get(_PLAN_GENERATED["name"], default)}},
        ]},
        "eventOut": {"properties": [
            {"property": {**_PLAN_VALIDATED, "QoS": event_out.get(_PLAN_VALIDATED["name"], default)}},
            {"property": {**_PLAN_REJECTED, "QoS": event_out.get(_PLAN_REJECTED["name"], default)}},
            {"property": {**_ADAPTATION_ABORTED, "QoS": event_out.get(_ADAPTATION_ABORTED["name"], default)}},
        ]},
    }

    node_qos = qos.get("Execute_Config", {})
    knowledge_in = node_qos.get("knowledgeIn", {})
    knowledge_out = node_qos.get("knowledgeOut", {})
    event_in = node_qos.get("eventIn", {})
    event_out = node_qos.get("eventOut", {})
    wiring["Execute_Config"] = {
        "knowledgeIn": {"properties": [
            {"property": {**_LEGIT_RESULT, "QoS": knowledge_in.get(_LEGIT_RESULT["name"], default)}},
            {"property": {**_CANDIDATE_MODEL, "QoS": knowledge_in.get(_CANDIDATE_MODEL["name"], default)}},
            {"property": {**_ACTION_COMMAND, "QoS": knowledge_in.get(_ACTION_COMMAND["name"], default)}},
            {"property": {**_FRAME_REF, "QoS": knowledge_in.get(_FRAME_REF["name"], default)}},
            {"property": {**_DETECTIONS, "QoS": knowledge_in.get(_DETECTIONS["name"], default)}},
        ]},
        "knowledgeOut": {"properties": [
            {"property": {**_ACTIVE_MODEL, "QoS": knowledge_out.get(_ACTIVE_MODEL["name"], default)}},
            {"property": {**_ACTION_COMMAND, "QoS": knowledge_out.get(_ACTION_COMMAND["name"], default)}},
            {"property": {**_ENTROPY_HISTORY, "QoS": knowledge_out.get(_ENTROPY_HISTORY["name"], default)}},
            {"property": {**_RUNNING_AVG_ENTROPY, "QoS": knowledge_out.get(_RUNNING_AVG_ENTROPY["name"], default)}},
            {"property": {**_IN_PLANNING, "QoS": knowledge_out.get(_IN_PLANNING["name"], default)}},
        ]},
        "eventIn": {"properties": [
            {"property": {**_PLAN_VALIDATED, "QoS": event_in.get(_PLAN_VALIDATED["name"], default)}},
        ]},
        "eventOut": {"properties": [
            {"property": {**_PLAN_EXECUTED, "QoS": event_out.get(_PLAN_EXECUTED["name"], default)}},
        ]},
    }

    node_qos = qos.get("RobotBridge_Config", {})
    knowledge_in = node_qos.get("knowledgeIn", {})
    event_in = node_qos.get("eventIn", {})
    event_out = node_qos.get("eventOut", {})
    wiring["RobotBridge_Config"] = {
        "knowledgeIn": {"properties": [
            {"property": {**_DETECTIONS, "QoS": knowledge_in.get(_DETECTIONS["name"], default)}},
            {"property": {**_FRAME_REF, "QoS": knowledge_in.get(_FRAME_REF["name"], default)}},
        ]},
        "knowledgeOut": {"properties": None},
        "eventIn": {"properties": [
            {"property": {**_DETECTION_COMPLETED, "QoS": event_in.get(_DETECTION_COMPLETED["name"], default)}},
        ]},
        "eventOut": {"properties": [
            {"property": {**_SENSOR_DATA_RECEIVED, "QoS": event_out.get(_SENSOR_DATA_RECEIVED["name"], default)}},
        ]},
    }
    return wiring
