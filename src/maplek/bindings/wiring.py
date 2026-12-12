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

_PORTS = {
    "Monitor_Config": {
        "knowledgeIn": (),
        "knowledgeOut": (_FRAME_REF, _ACTIVE_MODEL, _ENTROPY_HISTORY, _RUNNING_AVG_ENTROPY, _IN_PLANNING, _REPLANNING_COUNTER),
        "eventIn": (_SENSOR_DATA_RECEIVED,),
        "eventOut": (_OBSERVATION_RECORDED,),
    },
    "Analysis_Config": {
        "knowledgeIn": (_FRAME_REF, _ACTIVE_MODEL, _ENTROPY_HISTORY, _IN_PLANNING),
        "knowledgeOut": (_DETECTIONS, _ENTROPY_HISTORY, _RUNNING_AVG_ENTROPY, _IN_PLANNING, _REPLANNING_COUNTER),
        "eventIn": (_OBSERVATION_RECORDED,),
        "eventOut": (_DETECTION_COMPLETED, _ANOMALY_DETECTED, _CYCLE_COMPLETED),
    },
    "Plan_Config": {
        "knowledgeIn": (_ACTIVE_MODEL, _REPLANNING_COUNTER, _IN_PLANNING),
        "knowledgeOut": (_IN_PLANNING, _CANDIDATE_MODEL),
        "eventIn": (_ANOMALY_DETECTED, _PLAN_REJECTED),
        "eventOut": (_PLAN_GENERATED, _ADAPTATION_ABORTED),
    },
    "Legitimate_Config": {
        "knowledgeIn": (_CANDIDATE_MODEL, _RUNNING_AVG_ENTROPY, _REPLANNING_COUNTER, _ENTROPY_HISTORY, _IN_PLANNING),
        "knowledgeOut": (_LEGIT_RESULT, _REPLANNING_COUNTER, _IN_PLANNING),
        "eventIn": (_PLAN_GENERATED,),
        "eventOut": (_PLAN_VALIDATED, _PLAN_REJECTED, _ADAPTATION_ABORTED),
    },
    "Execute_Config": {
        "knowledgeIn": (_LEGIT_RESULT, _CANDIDATE_MODEL, _ACTION_COMMAND, _FRAME_REF, _DETECTIONS),
        "knowledgeOut": (_ACTIVE_MODEL, _ACTION_COMMAND, _ENTROPY_HISTORY, _RUNNING_AVG_ENTROPY, _IN_PLANNING),
        "eventIn": (_PLAN_VALIDATED,),
        "eventOut": (_PLAN_EXECUTED,),
    },
    "RobotBridge_Config": {
        "knowledgeIn": (_DETECTIONS, _FRAME_REF),
        "knowledgeOut": (),
        "eventIn": (_DETECTION_COMPLETED,),
        "eventOut": (_SENSOR_DATA_RECEIVED,),
    },
}


def build_wiring(qos=None):
    """Build fresh rpclpy port groups with this deployment's QoS settings."""
    qos = qos or {}
    default = qos.get("default", 10)
    wiring = {}

    for node, groups in _PORTS.items():
        node_qos = qos.get(node, {})
        wiring[node] = {}
        for group, ports in groups.items():
            overrides = node_qos.get(group, {})
            entries = [
                {"property": {**port, "QoS": overrides.get(port["name"], default)}}
                for port in ports
            ]
            wiring[node][group] = {"properties": entries or None}
    return wiring
