"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.bindings import events

_PORTS = {
    "Monitor_Config": {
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
        "eventIn": (events.DETECTION_COMPLETED,),
        "eventOut": (events.SENSOR_DATA_RECEIVED,),
    },
}


def _knowledge(ports, overrides, default):
    entries = [{"property": {"type": "data", "name": name, "class": name, "topic": topic,
                             "QoS": overrides.get(name, default)}}
               for name, topic in ports]
    return {"properties": entries or None}


def _events(names, overrides, default):
    entries = [{"property": {"type": "event", "name": name, "class": "-", "topic": name,
                             "QoS": overrides.get(name, default)}}
               for name in names]
    return {"properties": entries or None}


_GROUPS = {
    "knowledgeIn": _knowledge,
    "knowledgeOut": _knowledge,
    "eventIn": _events,
    "eventOut": _events,
}


def build_wiring(qos=None):
    """Build fresh rpclpy port groups with this deployment's QoS settings."""
    qos = qos or {}
    default = qos.get("default", 10)
    wiring = {}

    for node, ports in _PORTS.items():
        overrides = qos.get(node, {})
        wiring[node] = {
            group: build(ports.get(group, ()), overrides.get(group, {}), default)
            for group, build in _GROUPS.items()
        }
    return wiring
