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
        self.default = default
        self.groups = {}

        def group(name):
            target = {"properties": None}
            self.groups[name] = target
            return target, settings.get(name)

        self._knowledge_in = group("knowledgeIn")
        self._knowledge_out = group("knowledgeOut")
        self._event_in = group("eventIn")
        self._event_out = group("eventOut")

    def _add(self, group, template):
        target, overrides = group
        if target["properties"] is None:
            target["properties"] = []
        level = overrides.get(template["name"], self.default) if overrides else self.default
        target["properties"].append({"property": {**template, "QoS": level}})
        return self

    def knowledge_in(self, template):
        return self._add(self._knowledge_in, template)

    def knowledge_out(self, template):
        return self._add(self._knowledge_out, template)

    def event_in(self, template):
        return self._add(self._event_in, template)

    def event_out(self, template):
        return self._add(self._event_out, template)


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
        .knowledge_out(_FRAME_REF)
        .knowledge_out(_ACTIVE_MODEL)
        .knowledge_out(_ENTROPY_HISTORY)
        .knowledge_out(_RUNNING_AVG_ENTROPY)
        .knowledge_out(_IN_PLANNING)
        .knowledge_out(_REPLANNING_COUNTER)
        .event_in(_SENSOR_DATA_RECEIVED)
        .event_out(_OBSERVATION_RECORDED)
    )

    (
        add_node("Analysis_Config")
        .knowledge_in(_FRAME_REF)
        .knowledge_in(_ACTIVE_MODEL)
        .knowledge_in(_ENTROPY_HISTORY)
        .knowledge_in(_IN_PLANNING)
        .knowledge_out(_DETECTIONS)
        .knowledge_out(_ENTROPY_HISTORY)
        .knowledge_out(_RUNNING_AVG_ENTROPY)
        .knowledge_out(_IN_PLANNING)
        .knowledge_out(_REPLANNING_COUNTER)
        .event_in(_OBSERVATION_RECORDED)
        .event_out(_DETECTION_COMPLETED)
        .event_out(_ANOMALY_DETECTED)
        .event_out(_CYCLE_COMPLETED)
    )

    (
        add_node("Plan_Config")
        .knowledge_in(_ACTIVE_MODEL)
        .knowledge_in(_REPLANNING_COUNTER)
        .knowledge_in(_IN_PLANNING)
        .knowledge_out(_IN_PLANNING)
        .knowledge_out(_CANDIDATE_MODEL)
        .event_in(_ANOMALY_DETECTED)
        .event_in(_PLAN_REJECTED)
        .event_out(_PLAN_GENERATED)
        .event_out(_ADAPTATION_ABORTED)
    )

    (
        add_node("Legitimate_Config")
        .knowledge_in(_CANDIDATE_MODEL)
        .knowledge_in(_RUNNING_AVG_ENTROPY)
        .knowledge_in(_REPLANNING_COUNTER)
        .knowledge_in(_ENTROPY_HISTORY)
        .knowledge_in(_IN_PLANNING)
        .knowledge_out(_LEGIT_RESULT)
        .knowledge_out(_REPLANNING_COUNTER)
        .knowledge_out(_IN_PLANNING)
        .event_in(_PLAN_GENERATED)
        .event_out(_PLAN_VALIDATED)
        .event_out(_PLAN_REJECTED)
        .event_out(_ADAPTATION_ABORTED)
    )

    (
        add_node("Execute_Config")
        .knowledge_in(_LEGIT_RESULT)
        .knowledge_in(_CANDIDATE_MODEL)
        .knowledge_in(_ACTION_COMMAND)
        .knowledge_in(_FRAME_REF)
        .knowledge_in(_DETECTIONS)
        .knowledge_out(_ACTIVE_MODEL)
        .knowledge_out(_ACTION_COMMAND)
        .knowledge_out(_ENTROPY_HISTORY)
        .knowledge_out(_RUNNING_AVG_ENTROPY)
        .knowledge_out(_IN_PLANNING)
        .event_in(_PLAN_VALIDATED)
        .event_out(_PLAN_EXECUTED)
    )

    (
        add_node("RobotBridge_Config")
        .knowledge_in(_DETECTIONS)
        .knowledge_in(_FRAME_REF)
        .event_in(_DETECTION_COMPLETED)
        .event_out(_SENSOR_DATA_RECEIVED)
    )

    return wiring
