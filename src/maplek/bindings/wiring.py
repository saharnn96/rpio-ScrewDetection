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


class _Ports:
    def __init__(self, settings, default):
        self.settings = settings
        self.default = default
        self.groups = {}

    def group(self, name, *templates):
        overrides = self.settings.get(name) or {}

        def port(template):
            level = overrides.get(template["name"], self.default)
            return {"property": {**template, "QoS": level}}

        match templates:
            case []:
                properties = None
            case [p1]:
                properties = [port(p1)]
            case [p1, p2]:
                properties = [port(p1), port(p2)]
            case [p1, p2, p3]:
                properties = [port(p1), port(p2), port(p3)]
            case [p1, p2, p3, p4]:
                properties = [port(p1), port(p2), port(p3), port(p4)]
            case [p1, p2, p3, p4, p5]:
                properties = [port(p1), port(p2), port(p3), port(p4), port(p5)]
            case [p1, p2, p3, p4, p5, p6]:
                properties = [port(p1), port(p2), port(p3), port(p4), port(p5), port(p6)]
            case _:
                raise ValueError(f"Unexpected port count for {name}: {len(templates)}")
        self.groups[name] = {"properties": properties}
        return self


def build_wiring(qos=None):
    """Build fresh rpclpy port groups with this deployment's QoS settings."""
    qos = qos or {}
    default = qos.get("default", 10)
    wiring = {}

    def add_node(key):
        ports = _Ports(qos.get(key, {}), default)
        wiring[key] = ports.groups
        return ports

    (
        add_node("Monitor_Config")
        .group("knowledgeIn")
        .group(
            "knowledgeOut",
            _FRAME_REF,
            _ACTIVE_MODEL,
            _ENTROPY_HISTORY,
            _RUNNING_AVG_ENTROPY,
            _IN_PLANNING,
            _REPLANNING_COUNTER,
        )
        .group("eventIn", _SENSOR_DATA_RECEIVED)
        .group("eventOut", _OBSERVATION_RECORDED)
    )

    (
        add_node("Analysis_Config")
        .group("knowledgeIn", _FRAME_REF, _ACTIVE_MODEL, _ENTROPY_HISTORY, _IN_PLANNING)
        .group(
            "knowledgeOut",
            _DETECTIONS,
            _ENTROPY_HISTORY,
            _RUNNING_AVG_ENTROPY,
            _IN_PLANNING,
            _REPLANNING_COUNTER,
        )
        .group("eventIn", _OBSERVATION_RECORDED)
        .group("eventOut", _DETECTION_COMPLETED, _ANOMALY_DETECTED, _CYCLE_COMPLETED)
    )

    (
        add_node("Plan_Config")
        .group("knowledgeIn", _ACTIVE_MODEL, _REPLANNING_COUNTER, _IN_PLANNING)
        .group("knowledgeOut", _IN_PLANNING, _CANDIDATE_MODEL)
        .group("eventIn", _ANOMALY_DETECTED, _PLAN_REJECTED)
        .group("eventOut", _PLAN_GENERATED, _ADAPTATION_ABORTED)
    )

    (
        add_node("Legitimate_Config")
        .group(
            "knowledgeIn",
            _CANDIDATE_MODEL,
            _RUNNING_AVG_ENTROPY,
            _REPLANNING_COUNTER,
            _ENTROPY_HISTORY,
            _IN_PLANNING,
        )
        .group("knowledgeOut", _LEGIT_RESULT, _REPLANNING_COUNTER, _IN_PLANNING)
        .group("eventIn", _PLAN_GENERATED)
        .group("eventOut", _PLAN_VALIDATED, _PLAN_REJECTED, _ADAPTATION_ABORTED)
    )

    (
        add_node("Execute_Config")
        .group(
            "knowledgeIn",
            _LEGIT_RESULT,
            _CANDIDATE_MODEL,
            _ACTION_COMMAND,
            _FRAME_REF,
            _DETECTIONS,
        )
        .group(
            "knowledgeOut",
            _ACTIVE_MODEL,
            _ACTION_COMMAND,
            _ENTROPY_HISTORY,
            _RUNNING_AVG_ENTROPY,
            _IN_PLANNING,
        )
        .group("eventIn", _PLAN_VALIDATED)
        .group("eventOut", _PLAN_EXECUTED)
    )

    (
        add_node("RobotBridge_Config")
        .group("knowledgeIn", _DETECTIONS, _FRAME_REF)
        .group("knowledgeOut")
        .group("eventIn", _DETECTION_COMPLETED)
        .group("eventOut", _SENSOR_DATA_RECEIVED)
    )

    return wiring
