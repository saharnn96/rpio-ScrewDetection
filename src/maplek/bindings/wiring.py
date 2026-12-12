"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.bindings import events

_PORTS = {
    "Monitor_Config": {
        "knowledgeIn": (),
        "knowledgeOut": (
            ('FrameRef', '/frame_ref'),
            ('ActiveModel', '/active_model'),
            ('EntropyHistory', '/entropy_history'),
            ('RunningAvgEntropy', '/running_avg_entropy'),
            ('InPlanning', '/in_planning'),
            ('ReplanningCounter', '/replanning_counter'),
        ),
        "eventIn": (events.SENSOR_DATA_RECEIVED,),
        "eventOut": (events.OBSERVATION_RECORDED,),
    },
    "Analysis_Config": {
        "knowledgeIn": (
            ('FrameRef', '/frame_ref'),
            ('ActiveModel', '/active_model'),
            ('EntropyHistory', '/entropy_history'),
            ('InPlanning', '/in_planning'),
        ),
        "knowledgeOut": (
            ('Detections', '/detections'),
            ('EntropyHistory', '/entropy_history'),
            ('RunningAvgEntropy', '/running_avg_entropy'),
            ('InPlanning', '/in_planning'),
            ('ReplanningCounter', '/replanning_counter'),
        ),
        "eventIn": (events.OBSERVATION_RECORDED,),
        "eventOut": (
            events.DETECTION_COMPLETED,
            events.ANOMALY_DETECTED,
            events.CYCLE_COMPLETED,
        ),
    },
    "Plan_Config": {
        "knowledgeIn": (
            ('ActiveModel', '/active_model'),
            ('ReplanningCounter', '/replanning_counter'),
            ('InPlanning', '/in_planning'),
        ),
        "knowledgeOut": (
            ('InPlanning', '/in_planning'),
            ('CandidateModel', '/candidate_model'),
        ),
        "eventIn": (
            events.ANOMALY_DETECTED,
            events.PLAN_REJECTED,
        ),
        "eventOut": (
            events.PLAN_GENERATED,
            events.ADAPTATION_ABORTED,
        ),
    },
    "Legitimate_Config": {
        "knowledgeIn": (
            ('CandidateModel', '/candidate_model'),
            ('RunningAvgEntropy', '/running_avg_entropy'),
            ('ReplanningCounter', '/replanning_counter'),
            ('EntropyHistory', '/entropy_history'),
            ('InPlanning', '/in_planning'),
        ),
        "knowledgeOut": (
            ('LegitResult', '/legit_result'),
            ('ReplanningCounter', '/replanning_counter'),
            ('InPlanning', '/in_planning'),
        ),
        "eventIn": (events.PLAN_GENERATED,),
        "eventOut": (
            events.PLAN_VALIDATED,
            events.PLAN_REJECTED,
            events.ADAPTATION_ABORTED,
        ),
    },
    "Execute_Config": {
        "knowledgeIn": (
            ('LegitResult', '/legit_result'),
            ('CandidateModel', '/candidate_model'),
            ('ActionCommand', '/action_command'),
            ('FrameRef', '/frame_ref'),
            ('Detections', '/detections'),
        ),
        "knowledgeOut": (
            ('ActiveModel', '/active_model'),
            ('ActionCommand', '/action_command'),
            ('EntropyHistory', '/entropy_history'),
            ('RunningAvgEntropy', '/running_avg_entropy'),
            ('InPlanning', '/in_planning'),
        ),
        "eventIn": (events.PLAN_VALIDATED,),
        "eventOut": (events.PLAN_EXECUTED,),
    },
    "RobotBridge_Config": {
        "knowledgeIn": (
            ('Detections', '/detections'),
            ('FrameRef', '/frame_ref'),
        ),
        "knowledgeOut": (),
        "eventIn": (events.DETECTION_COMPLETED,),
        "eventOut": (events.SENSOR_DATA_RECEIVED,),
    },
}


def _group(ports, overrides, default):
    """Expand event names and Knowledge (name, topic) pairs into rpclpy properties."""
    entries = []
    for port in ports:
        if isinstance(port, str):
            name = topic = port
            kind, message_class = "event", "-"
        else:
            name, topic = port
            kind, message_class = "data", name
        entries.append({"property": {
            "type": kind, "name": name, "class": message_class, "topic": topic,
            "QoS": overrides.get(name, default),
        }})
    return {"properties": entries or None}


def build_wiring(qos=None):
    """Build fresh rpclpy port groups with this deployment's QoS settings."""
    qos = qos or {}
    default = qos.get("default", 10)
    wiring = {}

    for node, groups in _PORTS.items():
        overrides = qos.get(node, {})
        wiring[node] = {
            group: _group(ports, overrides.get(group, {}), default)
            for group, ports in groups.items()
        }
    return wiring
