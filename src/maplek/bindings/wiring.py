"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from maplek.bindings import events


def _knowledge(*ports):
    entries = [{"property": {"type": "data", "name": name, "class": name, "topic": topic}}
               for name, topic in ports]
    return {"properties": entries or None}


def _events(*names):
    entries = [{"property": {"type": "event", "name": name, "class": "-", "topic": name}}
               for name in names]
    return {"properties": entries or None}


def build_wiring():
    """Build fresh rpclpy port groups for each deployment."""
    return {
        "Monitor_Config": {
            "knowledgeIn": _knowledge(),
            "knowledgeOut": _knowledge(
                ('FrameRef', '/frame_ref'),
                ('ActiveModel', '/active_model'),
                ('EntropyHistory', '/entropy_history'),
                ('RunningAvgEntropy', '/running_avg_entropy'),
                ('InPlanning', '/in_planning'),
                ('ReplanningCounter', '/replanning_counter'),
            ),
            "eventIn": _events(events.SENSOR_DATA_RECEIVED),
            "eventOut": _events(events.OBSERVATION_RECORDED),
        },
        "Analysis_Config": {
            "knowledgeIn": _knowledge(
                ('FrameRef', '/frame_ref'),
                ('ActiveModel', '/active_model'),
                ('EntropyHistory', '/entropy_history'),
                ('InPlanning', '/in_planning'),
            ),
            "knowledgeOut": _knowledge(
                ('Detections', '/detections'),
                ('EntropyHistory', '/entropy_history'),
                ('RunningAvgEntropy', '/running_avg_entropy'),
                ('InPlanning', '/in_planning'),
                ('ReplanningCounter', '/replanning_counter'),
            ),
            "eventIn": _events(events.OBSERVATION_RECORDED),
            "eventOut": _events(
                events.DETECTION_COMPLETED,
                events.ANOMALY_DETECTED,
                events.CYCLE_COMPLETED,
            ),
        },
        "Plan_Config": {
            "knowledgeIn": _knowledge(
                ('ActiveModel', '/active_model'),
                ('ReplanningCounter', '/replanning_counter'),
                ('InPlanning', '/in_planning'),
            ),
            "knowledgeOut": _knowledge(
                ('InPlanning', '/in_planning'),
                ('CandidateModel', '/candidate_model'),
            ),
            "eventIn": _events(
                events.ANOMALY_DETECTED,
                events.PLAN_REJECTED,
            ),
            "eventOut": _events(
                events.PLAN_GENERATED,
                events.ADAPTATION_ABORTED,
            ),
        },
        "Legitimate_Config": {
            "knowledgeIn": _knowledge(
                ('CandidateModel', '/candidate_model'),
                ('RunningAvgEntropy', '/running_avg_entropy'),
                ('ReplanningCounter', '/replanning_counter'),
                ('EntropyHistory', '/entropy_history'),
                ('InPlanning', '/in_planning'),
            ),
            "knowledgeOut": _knowledge(
                ('LegitResult', '/legit_result'),
                ('ReplanningCounter', '/replanning_counter'),
                ('InPlanning', '/in_planning'),
            ),
            "eventIn": _events(events.PLAN_GENERATED),
            "eventOut": _events(
                events.PLAN_VALIDATED,
                events.PLAN_REJECTED,
                events.ADAPTATION_ABORTED,
            ),
        },
        "Execute_Config": {
            "knowledgeIn": _knowledge(
                ('LegitResult', '/legit_result'),
                ('CandidateModel', '/candidate_model'),
                ('ActionCommand', '/action_command'),
                ('FrameRef', '/frame_ref'),
                ('Detections', '/detections'),
            ),
            "knowledgeOut": _knowledge(
                ('ActiveModel', '/active_model'),
                ('ActionCommand', '/action_command'),
                ('EntropyHistory', '/entropy_history'),
                ('RunningAvgEntropy', '/running_avg_entropy'),
                ('InPlanning', '/in_planning'),
            ),
            "eventIn": _events(events.PLAN_VALIDATED),
            "eventOut": _events(events.PLAN_EXECUTED),
        },
        "RobotBridge_Config": {
            "knowledgeIn": _knowledge(
                ('Detections', '/detections'),
                ('FrameRef', '/frame_ref'),
            ),
            "knowledgeOut": _knowledge(),
            "eventIn": _events(events.DETECTION_COMPLETED),
            "eventOut": _events(events.SENSOR_DATA_RECEIVED),
        },
    }
