"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.bindings import events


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


def build_wiring(qos=None):
    """Build fresh rpclpy port groups with this deployment's QoS settings."""
    qos = qos or {}
    default = qos.get("default", 10)
    wiring = {}

    def add(node, *, knowledge_in=(), knowledge_out=(), event_in=(), event_out=()):
        overrides = qos.get(node, {})
        wiring[node] = {
            "knowledgeIn": _knowledge(knowledge_in, overrides.get("knowledgeIn", {}), default),
            "knowledgeOut": _knowledge(knowledge_out, overrides.get("knowledgeOut", {}), default),
            "eventIn": _events(event_in, overrides.get("eventIn", {}), default),
            "eventOut": _events(event_out, overrides.get("eventOut", {}), default),
        }

    add(
        "Monitor_Config",
        knowledge_out=(
            ('FrameRef', '/frame_ref'),
            ('ActiveModel', '/active_model'),
            ('EntropyHistory', '/entropy_history'),
            ('RunningAvgEntropy', '/running_avg_entropy'),
            ('InPlanning', '/in_planning'),
            ('ReplanningCounter', '/replanning_counter'),
        ),
        event_in=(events.SENSOR_DATA_RECEIVED,),
        event_out=(events.OBSERVATION_RECORDED,),
    )
    add(
        "Analysis_Config",
        knowledge_in=(
            ('FrameRef', '/frame_ref'),
            ('ActiveModel', '/active_model'),
            ('EntropyHistory', '/entropy_history'),
            ('InPlanning', '/in_planning'),
        ),
        knowledge_out=(
            ('Detections', '/detections'),
            ('EntropyHistory', '/entropy_history'),
            ('RunningAvgEntropy', '/running_avg_entropy'),
            ('InPlanning', '/in_planning'),
            ('ReplanningCounter', '/replanning_counter'),
        ),
        event_in=(events.OBSERVATION_RECORDED,),
        event_out=(
            events.DETECTION_COMPLETED,
            events.ANOMALY_DETECTED,
            events.CYCLE_COMPLETED,
        ),
    )
    add(
        "Plan_Config",
        knowledge_in=(
            ('ActiveModel', '/active_model'),
            ('ReplanningCounter', '/replanning_counter'),
            ('InPlanning', '/in_planning'),
        ),
        knowledge_out=(
            ('InPlanning', '/in_planning'),
            ('CandidateModel', '/candidate_model'),
        ),
        event_in=(
            events.ANOMALY_DETECTED,
            events.PLAN_REJECTED,
        ),
        event_out=(
            events.PLAN_GENERATED,
            events.ADAPTATION_ABORTED,
        ),
    )
    add(
        "Legitimate_Config",
        knowledge_in=(
            ('CandidateModel', '/candidate_model'),
            ('RunningAvgEntropy', '/running_avg_entropy'),
            ('ReplanningCounter', '/replanning_counter'),
            ('EntropyHistory', '/entropy_history'),
            ('InPlanning', '/in_planning'),
        ),
        knowledge_out=(
            ('LegitResult', '/legit_result'),
            ('ReplanningCounter', '/replanning_counter'),
            ('InPlanning', '/in_planning'),
        ),
        event_in=(events.PLAN_GENERATED,),
        event_out=(
            events.PLAN_VALIDATED,
            events.PLAN_REJECTED,
            events.ADAPTATION_ABORTED,
        ),
    )
    add(
        "Execute_Config",
        knowledge_in=(
            ('LegitResult', '/legit_result'),
            ('CandidateModel', '/candidate_model'),
            ('ActionCommand', '/action_command'),
            ('FrameRef', '/frame_ref'),
            ('Detections', '/detections'),
        ),
        knowledge_out=(
            ('ActiveModel', '/active_model'),
            ('ActionCommand', '/action_command'),
            ('EntropyHistory', '/entropy_history'),
            ('RunningAvgEntropy', '/running_avg_entropy'),
            ('InPlanning', '/in_planning'),
        ),
        event_in=(events.PLAN_VALIDATED,),
        event_out=(events.PLAN_EXECUTED,),
    )
    add(
        "RobotBridge_Config",
        knowledge_in=(
            ('Detections', '/detections'),
            ('FrameRef', '/frame_ref'),
        ),
        event_in=(events.DETECTION_COMPLETED,),
        event_out=(events.SENSOR_DATA_RECEIVED,),
    )
    return wiring
