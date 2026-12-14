"""Generated from AADL by docs/tools/check_robochart.py --write-python. Do not edit."""
from collections import namedtuple

from maplek.bindings import events

_Registrations = namedtuple("_Registrations", "knowledge_in knowledge_out event_in event_out")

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

    def add_node(key):
        settings = qos.get(key, {})
        groups = {}
        wiring[key] = groups

        def group(name):
            target = {"properties": None}
            groups[name] = target
            overrides = settings.get(name) or {}

            def port(template):
                level = overrides.get(template["name"], default)
                if target["properties"] is None:
                    target["properties"] = []
                target["properties"].append({"property": {**template, "QoS": level}})

            return port

        return _Registrations(
            knowledge_in=group("knowledgeIn"),
            knowledge_out=group("knowledgeOut"),
            event_in=group("eventIn"),
            event_out=group("eventOut"),
        )

    monitor = add_node("Monitor_Config")
    monitor.knowledge_out(_FRAME_REF)
    monitor.knowledge_out(_ACTIVE_MODEL)
    monitor.knowledge_out(_ENTROPY_HISTORY)
    monitor.knowledge_out(_RUNNING_AVG_ENTROPY)
    monitor.knowledge_out(_IN_PLANNING)
    monitor.knowledge_out(_REPLANNING_COUNTER)
    monitor.event_in(_SENSOR_DATA_RECEIVED)
    monitor.event_out(_OBSERVATION_RECORDED)

    analysis = add_node("Analysis_Config")
    analysis.knowledge_in(_FRAME_REF)
    analysis.knowledge_in(_ACTIVE_MODEL)
    analysis.knowledge_in(_ENTROPY_HISTORY)
    analysis.knowledge_in(_IN_PLANNING)
    analysis.knowledge_out(_DETECTIONS)
    analysis.knowledge_out(_ENTROPY_HISTORY)
    analysis.knowledge_out(_RUNNING_AVG_ENTROPY)
    analysis.knowledge_out(_IN_PLANNING)
    analysis.knowledge_out(_REPLANNING_COUNTER)
    analysis.event_in(_OBSERVATION_RECORDED)
    analysis.event_out(_DETECTION_COMPLETED)
    analysis.event_out(_ANOMALY_DETECTED)
    analysis.event_out(_CYCLE_COMPLETED)

    plan = add_node("Plan_Config")
    plan.knowledge_in(_ACTIVE_MODEL)
    plan.knowledge_in(_REPLANNING_COUNTER)
    plan.knowledge_in(_IN_PLANNING)
    plan.knowledge_out(_IN_PLANNING)
    plan.knowledge_out(_CANDIDATE_MODEL)
    plan.event_in(_ANOMALY_DETECTED)
    plan.event_in(_PLAN_REJECTED)
    plan.event_out(_PLAN_GENERATED)
    plan.event_out(_ADAPTATION_ABORTED)

    legitimate = add_node("Legitimate_Config")
    legitimate.knowledge_in(_CANDIDATE_MODEL)
    legitimate.knowledge_in(_RUNNING_AVG_ENTROPY)
    legitimate.knowledge_in(_REPLANNING_COUNTER)
    legitimate.knowledge_in(_ENTROPY_HISTORY)
    legitimate.knowledge_in(_IN_PLANNING)
    legitimate.knowledge_out(_LEGIT_RESULT)
    legitimate.knowledge_out(_REPLANNING_COUNTER)
    legitimate.knowledge_out(_IN_PLANNING)
    legitimate.event_in(_PLAN_GENERATED)
    legitimate.event_out(_PLAN_VALIDATED)
    legitimate.event_out(_PLAN_REJECTED)
    legitimate.event_out(_ADAPTATION_ABORTED)

    execute = add_node("Execute_Config")
    execute.knowledge_in(_LEGIT_RESULT)
    execute.knowledge_in(_CANDIDATE_MODEL)
    execute.knowledge_in(_ACTION_COMMAND)
    execute.knowledge_in(_FRAME_REF)
    execute.knowledge_in(_DETECTIONS)
    execute.knowledge_out(_ACTIVE_MODEL)
    execute.knowledge_out(_ACTION_COMMAND)
    execute.knowledge_out(_ENTROPY_HISTORY)
    execute.knowledge_out(_RUNNING_AVG_ENTROPY)
    execute.knowledge_out(_IN_PLANNING)
    execute.event_in(_PLAN_VALIDATED)
    execute.event_out(_PLAN_EXECUTED)

    robot_bridge = add_node("RobotBridge_Config")
    robot_bridge.knowledge_in(_DETECTIONS)
    robot_bridge.knowledge_in(_FRAME_REF)
    robot_bridge.event_in(_DETECTION_COMPLETED)
    robot_bridge.event_out(_SENSOR_DATA_RECEIVED)

    return wiring
