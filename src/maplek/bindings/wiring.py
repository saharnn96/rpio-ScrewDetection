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

        return group

    monitor = add_node("Monitor_Config")
    monitor("knowledgeIn")
    register = monitor("knowledgeOut")
    register(_FRAME_REF)
    register(_ACTIVE_MODEL)
    register(_ENTROPY_HISTORY)
    register(_RUNNING_AVG_ENTROPY)
    register(_IN_PLANNING)
    register(_REPLANNING_COUNTER)
    register = monitor("eventIn")
    register(_SENSOR_DATA_RECEIVED)
    register = monitor("eventOut")
    register(_OBSERVATION_RECORDED)

    analysis = add_node("Analysis_Config")
    register = analysis("knowledgeIn")
    register(_FRAME_REF)
    register(_ACTIVE_MODEL)
    register(_ENTROPY_HISTORY)
    register(_IN_PLANNING)
    register = analysis("knowledgeOut")
    register(_DETECTIONS)
    register(_ENTROPY_HISTORY)
    register(_RUNNING_AVG_ENTROPY)
    register(_IN_PLANNING)
    register(_REPLANNING_COUNTER)
    register = analysis("eventIn")
    register(_OBSERVATION_RECORDED)
    register = analysis("eventOut")
    register(_DETECTION_COMPLETED)
    register(_ANOMALY_DETECTED)
    register(_CYCLE_COMPLETED)

    plan = add_node("Plan_Config")
    register = plan("knowledgeIn")
    register(_ACTIVE_MODEL)
    register(_REPLANNING_COUNTER)
    register(_IN_PLANNING)
    register = plan("knowledgeOut")
    register(_IN_PLANNING)
    register(_CANDIDATE_MODEL)
    register = plan("eventIn")
    register(_ANOMALY_DETECTED)
    register(_PLAN_REJECTED)
    register = plan("eventOut")
    register(_PLAN_GENERATED)
    register(_ADAPTATION_ABORTED)

    legitimate = add_node("Legitimate_Config")
    register = legitimate("knowledgeIn")
    register(_CANDIDATE_MODEL)
    register(_RUNNING_AVG_ENTROPY)
    register(_REPLANNING_COUNTER)
    register(_ENTROPY_HISTORY)
    register(_IN_PLANNING)
    register = legitimate("knowledgeOut")
    register(_LEGIT_RESULT)
    register(_REPLANNING_COUNTER)
    register(_IN_PLANNING)
    register = legitimate("eventIn")
    register(_PLAN_GENERATED)
    register = legitimate("eventOut")
    register(_PLAN_VALIDATED)
    register(_PLAN_REJECTED)
    register(_ADAPTATION_ABORTED)

    execute = add_node("Execute_Config")
    register = execute("knowledgeIn")
    register(_LEGIT_RESULT)
    register(_CANDIDATE_MODEL)
    register(_ACTION_COMMAND)
    register(_FRAME_REF)
    register(_DETECTIONS)
    register = execute("knowledgeOut")
    register(_ACTIVE_MODEL)
    register(_ACTION_COMMAND)
    register(_ENTROPY_HISTORY)
    register(_RUNNING_AVG_ENTROPY)
    register(_IN_PLANNING)
    register = execute("eventIn")
    register(_PLAN_VALIDATED)
    register = execute("eventOut")
    register(_PLAN_EXECUTED)

    robot_bridge = add_node("RobotBridge_Config")
    register = robot_bridge("knowledgeIn")
    register(_DETECTIONS)
    register(_FRAME_REF)
    robot_bridge("knowledgeOut")
    register = robot_bridge("eventIn")
    register(_DETECTION_COMPLETED)
    register = robot_bridge("eventOut")
    register(_SENSOR_DATA_RECEIVED)

    return wiring
