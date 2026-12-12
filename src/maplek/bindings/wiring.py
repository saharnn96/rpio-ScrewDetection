"""Generated from AADL by docs/tools/check_robochart.py --write-python. Do not edit."""
from maplek.bindings import events

# Each port holds (type, name, message class, topic).
_ACTION_COMMAND = ('data', 'ActionCommand', 'ActionCommand', '/action_command')
_ACTIVE_MODEL = ('data', 'ActiveModel', 'ActiveModel', '/active_model')
_ADAPTATION_ABORTED = ('event', events.ADAPTATION_ABORTED, '-', events.ADAPTATION_ABORTED)
_ANOMALY_DETECTED = ('event', events.ANOMALY_DETECTED, '-', events.ANOMALY_DETECTED)
_CANDIDATE_MODEL = ('data', 'CandidateModel', 'CandidateModel', '/candidate_model')
_CYCLE_COMPLETED = ('event', events.CYCLE_COMPLETED, '-', events.CYCLE_COMPLETED)
_DETECTIONS = ('data', 'Detections', 'Detections', '/detections')
_DETECTION_COMPLETED = ('event', events.DETECTION_COMPLETED, '-', events.DETECTION_COMPLETED)
_ENTROPY_HISTORY = ('data', 'EntropyHistory', 'EntropyHistory', '/entropy_history')
_FRAME_REF = ('data', 'FrameRef', 'FrameRef', '/frame_ref')
_IN_PLANNING = ('data', 'InPlanning', 'InPlanning', '/in_planning')
_LEGIT_RESULT = ('data', 'LegitResult', 'LegitResult', '/legit_result')
_OBSERVATION_RECORDED = ('event', events.OBSERVATION_RECORDED, '-', events.OBSERVATION_RECORDED)
_PLAN_EXECUTED = ('event', events.PLAN_EXECUTED, '-', events.PLAN_EXECUTED)
_PLAN_GENERATED = ('event', events.PLAN_GENERATED, '-', events.PLAN_GENERATED)
_PLAN_REJECTED = ('event', events.PLAN_REJECTED, '-', events.PLAN_REJECTED)
_PLAN_VALIDATED = ('event', events.PLAN_VALIDATED, '-', events.PLAN_VALIDATED)
_REPLANNING_COUNTER = ('data', 'ReplanningCounter', 'ReplanningCounter', '/replanning_counter')
_RUNNING_AVG_ENTROPY = ('data', 'RunningAvgEntropy', 'RunningAvgEntropy', '/running_avg_entropy')
_SENSOR_DATA_RECEIVED = ('event', events.SENSOR_DATA_RECEIVED, '-', events.SENSOR_DATA_RECEIVED)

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
                {"property": {
                    "type": kind, "name": name, "class": message_class, "topic": topic,
                    "QoS": overrides.get(name, default),
                }}
                for kind, name, message_class, topic in ports
            ]
            wiring[node][group] = {"properties": entries or None}
    return wiring
