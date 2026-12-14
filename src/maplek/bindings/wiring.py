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

        return {
            "knowledgeIn": group("knowledgeIn"),
            "knowledgeOut": group("knowledgeOut"),
            "eventIn": group("eventIn"),
            "eventOut": group("eventOut"),
        }

    monitor = add_node("Monitor_Config")
    monitor["knowledgeOut"](_FRAME_REF)
    monitor["knowledgeOut"](_ACTIVE_MODEL)
    monitor["knowledgeOut"](_ENTROPY_HISTORY)
    monitor["knowledgeOut"](_RUNNING_AVG_ENTROPY)
    monitor["knowledgeOut"](_IN_PLANNING)
    monitor["knowledgeOut"](_REPLANNING_COUNTER)
    monitor["eventIn"](_SENSOR_DATA_RECEIVED)
    monitor["eventOut"](_OBSERVATION_RECORDED)

    analysis = add_node("Analysis_Config")
    analysis["knowledgeIn"](_FRAME_REF)
    analysis["knowledgeIn"](_ACTIVE_MODEL)
    analysis["knowledgeIn"](_ENTROPY_HISTORY)
    analysis["knowledgeIn"](_IN_PLANNING)
    analysis["knowledgeOut"](_DETECTIONS)
    analysis["knowledgeOut"](_ENTROPY_HISTORY)
    analysis["knowledgeOut"](_RUNNING_AVG_ENTROPY)
    analysis["knowledgeOut"](_IN_PLANNING)
    analysis["knowledgeOut"](_REPLANNING_COUNTER)
    analysis["eventIn"](_OBSERVATION_RECORDED)
    analysis["eventOut"](_DETECTION_COMPLETED)
    analysis["eventOut"](_ANOMALY_DETECTED)
    analysis["eventOut"](_CYCLE_COMPLETED)

    plan = add_node("Plan_Config")
    plan["knowledgeIn"](_ACTIVE_MODEL)
    plan["knowledgeIn"](_REPLANNING_COUNTER)
    plan["knowledgeIn"](_IN_PLANNING)
    plan["knowledgeOut"](_IN_PLANNING)
    plan["knowledgeOut"](_CANDIDATE_MODEL)
    plan["eventIn"](_ANOMALY_DETECTED)
    plan["eventIn"](_PLAN_REJECTED)
    plan["eventOut"](_PLAN_GENERATED)
    plan["eventOut"](_ADAPTATION_ABORTED)

    legitimate = add_node("Legitimate_Config")
    legitimate["knowledgeIn"](_CANDIDATE_MODEL)
    legitimate["knowledgeIn"](_RUNNING_AVG_ENTROPY)
    legitimate["knowledgeIn"](_REPLANNING_COUNTER)
    legitimate["knowledgeIn"](_ENTROPY_HISTORY)
    legitimate["knowledgeIn"](_IN_PLANNING)
    legitimate["knowledgeOut"](_LEGIT_RESULT)
    legitimate["knowledgeOut"](_REPLANNING_COUNTER)
    legitimate["knowledgeOut"](_IN_PLANNING)
    legitimate["eventIn"](_PLAN_GENERATED)
    legitimate["eventOut"](_PLAN_VALIDATED)
    legitimate["eventOut"](_PLAN_REJECTED)
    legitimate["eventOut"](_ADAPTATION_ABORTED)

    execute = add_node("Execute_Config")
    execute["knowledgeIn"](_LEGIT_RESULT)
    execute["knowledgeIn"](_CANDIDATE_MODEL)
    execute["knowledgeIn"](_ACTION_COMMAND)
    execute["knowledgeIn"](_FRAME_REF)
    execute["knowledgeIn"](_DETECTIONS)
    execute["knowledgeOut"](_ACTIVE_MODEL)
    execute["knowledgeOut"](_ACTION_COMMAND)
    execute["knowledgeOut"](_ENTROPY_HISTORY)
    execute["knowledgeOut"](_RUNNING_AVG_ENTROPY)
    execute["knowledgeOut"](_IN_PLANNING)
    execute["eventIn"](_PLAN_VALIDATED)
    execute["eventOut"](_PLAN_EXECUTED)

    robot_bridge = add_node("RobotBridge_Config")
    robot_bridge["knowledgeIn"](_DETECTIONS)
    robot_bridge["knowledgeIn"](_FRAME_REF)
    robot_bridge["eventIn"](_DETECTION_COMPLETED)
    robot_bridge["eventOut"](_SENSOR_DATA_RECEIVED)

    return wiring
