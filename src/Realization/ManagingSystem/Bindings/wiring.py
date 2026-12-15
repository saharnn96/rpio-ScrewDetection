"""Generated from AADL by docs/tools/check_robochart.py --write-python. Do not edit."""
from Realization.ManagingSystem.Bindings import events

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

        def group(name, *templates):
            overrides = settings.get(name) or {}

            def port(template):
                level = overrides.get(template["name"], default)
                return {"property": {**template, "QoS": level}}

            match templates:
                case []:
                    properties = None
                case [p0]:
                    properties = [port(p0)]
                case [p0, p1]:
                    properties = [port(p0), port(p1)]
                case [p0, p1, p2]:
                    properties = [port(p0), port(p1), port(p2)]
                case [p0, p1, p2, p3]:
                    properties = [port(p0), port(p1), port(p2), port(p3)]
                case [p0, p1, p2, p3, p4]:
                    properties = [port(p0), port(p1), port(p2), port(p3), port(p4)]
                case [p0, p1, p2, p3, p4, p5]:
                    properties = [port(p0), port(p1), port(p2), port(p3), port(p4), port(p5)]
                case _:
                    raise ValueError(f"Unexpected port count for {key}.{name}")
            groups[name] = {"properties": properties}

        return group

    monitor = add_node("Monitor_Config")
    monitor("knowledgeIn")
    monitor("knowledgeOut", _FRAME_REF, _ACTIVE_MODEL, _ENTROPY_HISTORY, _RUNNING_AVG_ENTROPY, _IN_PLANNING, _REPLANNING_COUNTER)
    monitor("eventIn", _SENSOR_DATA_RECEIVED)
    monitor("eventOut", _OBSERVATION_RECORDED)

    analysis = add_node("Analysis_Config")
    analysis("knowledgeIn", _FRAME_REF, _ACTIVE_MODEL, _ENTROPY_HISTORY, _IN_PLANNING)
    analysis("knowledgeOut", _DETECTIONS, _ENTROPY_HISTORY, _RUNNING_AVG_ENTROPY, _IN_PLANNING, _REPLANNING_COUNTER)
    analysis("eventIn", _OBSERVATION_RECORDED)
    analysis("eventOut", _DETECTION_COMPLETED, _ANOMALY_DETECTED, _CYCLE_COMPLETED)

    plan = add_node("Plan_Config")
    plan("knowledgeIn", _ACTIVE_MODEL, _REPLANNING_COUNTER, _IN_PLANNING)
    plan("knowledgeOut", _IN_PLANNING, _CANDIDATE_MODEL)
    plan("eventIn", _ANOMALY_DETECTED, _PLAN_REJECTED)
    plan("eventOut", _PLAN_GENERATED, _ADAPTATION_ABORTED)

    legitimate = add_node("Legitimate_Config")
    legitimate("knowledgeIn", _CANDIDATE_MODEL, _RUNNING_AVG_ENTROPY, _REPLANNING_COUNTER, _ENTROPY_HISTORY, _IN_PLANNING)
    legitimate("knowledgeOut", _LEGIT_RESULT, _REPLANNING_COUNTER, _IN_PLANNING)
    legitimate("eventIn", _PLAN_GENERATED)
    legitimate("eventOut", _PLAN_VALIDATED, _PLAN_REJECTED, _ADAPTATION_ABORTED)

    execute = add_node("Execute_Config")
    execute("knowledgeIn", _LEGIT_RESULT, _CANDIDATE_MODEL, _ACTION_COMMAND, _FRAME_REF, _DETECTIONS)
    execute("knowledgeOut", _ACTIVE_MODEL, _ACTION_COMMAND, _ENTROPY_HISTORY, _RUNNING_AVG_ENTROPY, _IN_PLANNING)
    execute("eventIn", _PLAN_VALIDATED)
    execute("eventOut", _PLAN_EXECUTED)

    robot_bridge = add_node("RobotBridge_Config")
    robot_bridge("knowledgeIn", _DETECTIONS, _FRAME_REF)
    robot_bridge("knowledgeOut")
    robot_bridge("eventIn", _DETECTION_COMPLETED)
    robot_bridge("eventOut", _SENSOR_DATA_RECEIVED)

    return wiring
