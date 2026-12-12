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

    def _port(template):
        level = overrides.get(template["name"], default) if overrides else default
        return {"property": {**template, "QoS": level}}

    node_qos = qos.get("Monitor_Config", {})
    node = wiring["Monitor_Config"] = {}
    node["knowledgeIn"] = {"properties": None}
    overrides = node_qos.get("knowledgeOut")
    node["knowledgeOut"] = {"properties": [
        _port(_FRAME_REF),
        _port(_ACTIVE_MODEL),
        _port(_ENTROPY_HISTORY),
        _port(_RUNNING_AVG_ENTROPY),
        _port(_IN_PLANNING),
        _port(_REPLANNING_COUNTER),
    ]}
    overrides = node_qos.get("eventIn")
    node["eventIn"] = {"properties": [
        _port(_SENSOR_DATA_RECEIVED),
    ]}
    overrides = node_qos.get("eventOut")
    node["eventOut"] = {"properties": [
        _port(_OBSERVATION_RECORDED),
    ]}

    node_qos = qos.get("Analysis_Config", {})
    node = wiring["Analysis_Config"] = {}
    overrides = node_qos.get("knowledgeIn")
    node["knowledgeIn"] = {"properties": [
        _port(_FRAME_REF),
        _port(_ACTIVE_MODEL),
        _port(_ENTROPY_HISTORY),
        _port(_IN_PLANNING),
    ]}
    overrides = node_qos.get("knowledgeOut")
    node["knowledgeOut"] = {"properties": [
        _port(_DETECTIONS),
        _port(_ENTROPY_HISTORY),
        _port(_RUNNING_AVG_ENTROPY),
        _port(_IN_PLANNING),
        _port(_REPLANNING_COUNTER),
    ]}
    overrides = node_qos.get("eventIn")
    node["eventIn"] = {"properties": [
        _port(_OBSERVATION_RECORDED),
    ]}
    overrides = node_qos.get("eventOut")
    node["eventOut"] = {"properties": [
        _port(_DETECTION_COMPLETED),
        _port(_ANOMALY_DETECTED),
        _port(_CYCLE_COMPLETED),
    ]}

    node_qos = qos.get("Plan_Config", {})
    node = wiring["Plan_Config"] = {}
    overrides = node_qos.get("knowledgeIn")
    node["knowledgeIn"] = {"properties": [
        _port(_ACTIVE_MODEL),
        _port(_REPLANNING_COUNTER),
        _port(_IN_PLANNING),
    ]}
    overrides = node_qos.get("knowledgeOut")
    node["knowledgeOut"] = {"properties": [
        _port(_IN_PLANNING),
        _port(_CANDIDATE_MODEL),
    ]}
    overrides = node_qos.get("eventIn")
    node["eventIn"] = {"properties": [
        _port(_ANOMALY_DETECTED),
        _port(_PLAN_REJECTED),
    ]}
    overrides = node_qos.get("eventOut")
    node["eventOut"] = {"properties": [
        _port(_PLAN_GENERATED),
        _port(_ADAPTATION_ABORTED),
    ]}

    node_qos = qos.get("Legitimate_Config", {})
    node = wiring["Legitimate_Config"] = {}
    overrides = node_qos.get("knowledgeIn")
    node["knowledgeIn"] = {"properties": [
        _port(_CANDIDATE_MODEL),
        _port(_RUNNING_AVG_ENTROPY),
        _port(_REPLANNING_COUNTER),
        _port(_ENTROPY_HISTORY),
        _port(_IN_PLANNING),
    ]}
    overrides = node_qos.get("knowledgeOut")
    node["knowledgeOut"] = {"properties": [
        _port(_LEGIT_RESULT),
        _port(_REPLANNING_COUNTER),
        _port(_IN_PLANNING),
    ]}
    overrides = node_qos.get("eventIn")
    node["eventIn"] = {"properties": [
        _port(_PLAN_GENERATED),
    ]}
    overrides = node_qos.get("eventOut")
    node["eventOut"] = {"properties": [
        _port(_PLAN_VALIDATED),
        _port(_PLAN_REJECTED),
        _port(_ADAPTATION_ABORTED),
    ]}

    node_qos = qos.get("Execute_Config", {})
    node = wiring["Execute_Config"] = {}
    overrides = node_qos.get("knowledgeIn")
    node["knowledgeIn"] = {"properties": [
        _port(_LEGIT_RESULT),
        _port(_CANDIDATE_MODEL),
        _port(_ACTION_COMMAND),
        _port(_FRAME_REF),
        _port(_DETECTIONS),
    ]}
    overrides = node_qos.get("knowledgeOut")
    node["knowledgeOut"] = {"properties": [
        _port(_ACTIVE_MODEL),
        _port(_ACTION_COMMAND),
        _port(_ENTROPY_HISTORY),
        _port(_RUNNING_AVG_ENTROPY),
        _port(_IN_PLANNING),
    ]}
    overrides = node_qos.get("eventIn")
    node["eventIn"] = {"properties": [
        _port(_PLAN_VALIDATED),
    ]}
    overrides = node_qos.get("eventOut")
    node["eventOut"] = {"properties": [
        _port(_PLAN_EXECUTED),
    ]}

    node_qos = qos.get("RobotBridge_Config", {})
    node = wiring["RobotBridge_Config"] = {}
    overrides = node_qos.get("knowledgeIn")
    node["knowledgeIn"] = {"properties": [
        _port(_DETECTIONS),
        _port(_FRAME_REF),
    ]}
    node["knowledgeOut"] = {"properties": None}
    overrides = node_qos.get("eventIn")
    node["eventIn"] = {"properties": [
        _port(_DETECTION_COMPLETED),
    ]}
    overrides = node_qos.get("eventOut")
    node["eventOut"] = {"properties": [
        _port(_SENSOR_DATA_RECEIVED),
    ]}
    return wiring
