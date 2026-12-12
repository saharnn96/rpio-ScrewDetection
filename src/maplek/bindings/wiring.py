"""Generated from AADL by docs/tools/check_robochart.py --write-python. Do not edit."""
from maplek.bindings import events

# Each port holds (type, name, message class, topic).
_PORTS = {
    "Monitor_Config": {
        "knowledgeIn": (),
        "knowledgeOut": (
            ('data', 'FrameRef', 'FrameRef', '/frame_ref'),
            ('data', 'ActiveModel', 'ActiveModel', '/active_model'),
            ('data', 'EntropyHistory', 'EntropyHistory', '/entropy_history'),
            ('data', 'RunningAvgEntropy', 'RunningAvgEntropy', '/running_avg_entropy'),
            ('data', 'InPlanning', 'InPlanning', '/in_planning'),
            ('data', 'ReplanningCounter', 'ReplanningCounter', '/replanning_counter'),
        ),
        "eventIn": (
            ('event', events.SENSOR_DATA_RECEIVED, '-', events.SENSOR_DATA_RECEIVED),
        ),
        "eventOut": (
            ('event', events.OBSERVATION_RECORDED, '-', events.OBSERVATION_RECORDED),
        ),
    },
    "Analysis_Config": {
        "knowledgeIn": (
            ('data', 'FrameRef', 'FrameRef', '/frame_ref'),
            ('data', 'ActiveModel', 'ActiveModel', '/active_model'),
            ('data', 'EntropyHistory', 'EntropyHistory', '/entropy_history'),
            ('data', 'InPlanning', 'InPlanning', '/in_planning'),
        ),
        "knowledgeOut": (
            ('data', 'Detections', 'Detections', '/detections'),
            ('data', 'EntropyHistory', 'EntropyHistory', '/entropy_history'),
            ('data', 'RunningAvgEntropy', 'RunningAvgEntropy', '/running_avg_entropy'),
            ('data', 'InPlanning', 'InPlanning', '/in_planning'),
            ('data', 'ReplanningCounter', 'ReplanningCounter', '/replanning_counter'),
        ),
        "eventIn": (
            ('event', events.OBSERVATION_RECORDED, '-', events.OBSERVATION_RECORDED),
        ),
        "eventOut": (
            ('event', events.DETECTION_COMPLETED, '-', events.DETECTION_COMPLETED),
            ('event', events.ANOMALY_DETECTED, '-', events.ANOMALY_DETECTED),
            ('event', events.CYCLE_COMPLETED, '-', events.CYCLE_COMPLETED),
        ),
    },
    "Plan_Config": {
        "knowledgeIn": (
            ('data', 'ActiveModel', 'ActiveModel', '/active_model'),
            ('data', 'ReplanningCounter', 'ReplanningCounter', '/replanning_counter'),
            ('data', 'InPlanning', 'InPlanning', '/in_planning'),
        ),
        "knowledgeOut": (
            ('data', 'InPlanning', 'InPlanning', '/in_planning'),
            ('data', 'CandidateModel', 'CandidateModel', '/candidate_model'),
        ),
        "eventIn": (
            ('event', events.ANOMALY_DETECTED, '-', events.ANOMALY_DETECTED),
            ('event', events.PLAN_REJECTED, '-', events.PLAN_REJECTED),
        ),
        "eventOut": (
            ('event', events.PLAN_GENERATED, '-', events.PLAN_GENERATED),
            ('event', events.ADAPTATION_ABORTED, '-', events.ADAPTATION_ABORTED),
        ),
    },
    "Legitimate_Config": {
        "knowledgeIn": (
            ('data', 'CandidateModel', 'CandidateModel', '/candidate_model'),
            ('data', 'RunningAvgEntropy', 'RunningAvgEntropy', '/running_avg_entropy'),
            ('data', 'ReplanningCounter', 'ReplanningCounter', '/replanning_counter'),
            ('data', 'EntropyHistory', 'EntropyHistory', '/entropy_history'),
            ('data', 'InPlanning', 'InPlanning', '/in_planning'),
        ),
        "knowledgeOut": (
            ('data', 'LegitResult', 'LegitResult', '/legit_result'),
            ('data', 'ReplanningCounter', 'ReplanningCounter', '/replanning_counter'),
            ('data', 'InPlanning', 'InPlanning', '/in_planning'),
        ),
        "eventIn": (
            ('event', events.PLAN_GENERATED, '-', events.PLAN_GENERATED),
        ),
        "eventOut": (
            ('event', events.PLAN_VALIDATED, '-', events.PLAN_VALIDATED),
            ('event', events.PLAN_REJECTED, '-', events.PLAN_REJECTED),
            ('event', events.ADAPTATION_ABORTED, '-', events.ADAPTATION_ABORTED),
        ),
    },
    "Execute_Config": {
        "knowledgeIn": (
            ('data', 'LegitResult', 'LegitResult', '/legit_result'),
            ('data', 'CandidateModel', 'CandidateModel', '/candidate_model'),
            ('data', 'ActionCommand', 'ActionCommand', '/action_command'),
            ('data', 'FrameRef', 'FrameRef', '/frame_ref'),
            ('data', 'Detections', 'Detections', '/detections'),
        ),
        "knowledgeOut": (
            ('data', 'ActiveModel', 'ActiveModel', '/active_model'),
            ('data', 'ActionCommand', 'ActionCommand', '/action_command'),
            ('data', 'EntropyHistory', 'EntropyHistory', '/entropy_history'),
            ('data', 'RunningAvgEntropy', 'RunningAvgEntropy', '/running_avg_entropy'),
            ('data', 'InPlanning', 'InPlanning', '/in_planning'),
        ),
        "eventIn": (
            ('event', events.PLAN_VALIDATED, '-', events.PLAN_VALIDATED),
        ),
        "eventOut": (
            ('event', events.PLAN_EXECUTED, '-', events.PLAN_EXECUTED),
        ),
    },
    "RobotBridge_Config": {
        "knowledgeIn": (
            ('data', 'Detections', 'Detections', '/detections'),
            ('data', 'FrameRef', 'FrameRef', '/frame_ref'),
        ),
        "knowledgeOut": (),
        "eventIn": (
            ('event', events.DETECTION_COMPLETED, '-', events.DETECTION_COMPLETED),
        ),
        "eventOut": (
            ('event', events.SENSOR_DATA_RECEIVED, '-', events.SENSOR_DATA_RECEIVED),
        ),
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
