"""Application types on the classic reference journal.

The journal retains exact references; immutable values and writers are admitted
once on its Knowledge stream. This codec only declares the application's values
and event vocabulary. It computes no monitor verdicts or reconstructed evidence.
"""
from __future__ import annotations
import json
from pathlib import Path

from Realization.ManagingSystem.Bindings import events

SCHEMA = json.loads(Path(__file__).with_name("observation_schema.json").read_text())
EVENTS = {
    events.OBSERVATION_RECORDED: "ObservationRecorded",
    events.DETECTION_COMPLETED: "DetectionCompleted",
    events.CYCLE_COMPLETED: "CycleCompleted",
    events.ANOMALY_DETECTED: "AnomalyDetected",
    events.PLAN_GENERATED: "PlanGenerated",
    events.PLAN_VALIDATED: "PlanValidated",
    events.PLAN_REJECTED: "PlanRejected",
    events.PLAN_EXECUTED: "PlanExecuted",
    events.ADAPTATION_ABORTED: "AdaptationAborted",
}
SLOTS = {
    "frame": "FrameRef", "active": "ActiveModel", "history": "EntropyHistory",
    "average": "RunningAvgEntropy", "counter": "ReplanningCounter",
    "plan": "CandidateModel", "command": "ActionCommand",
}


def tag(name, payload=...):
    return {"$tag": name, **({"payload": payload} if payload is not ... else {})}


def option(value):
    return tag("None") if value is None else tag("Some", value)


def _fields(value, declared):
    return {name: option(value.get(name)) if ty.startswith("Option<") else value[name]
            for name, ty in declared.items()}


class ClassicCodec:
    """Closed application vocabulary, retaining the latest callback API."""
    def knowledge(self, key, value):
        return tag(key, {**value, **_fields(value, SCHEMA["knowledge"][key])})

    def trigger(self, kind, topic, message):
        if isinstance(message, str):
            try:
                message = json.loads(message)
            except ValueError:
                return tag("Unrecognized", message)
        if topic == events.SENSOR_DATA_RECEIVED:
            return tag("SensorDataReceived", _fields(message or {}, SCHEMA["trigger"]))
        if topic in EVENTS:
            return tag(EVENTS[topic], self.emitted(kind, topic, message or {}))
        return tag("Unrecognized", json.dumps(message, sort_keys=True))

    def emitted(self, kind, topic, message):
        if topic not in EVENTS:
            raise ValueError(f"undeclared MAPLE-K publication {topic!r}")
        detail = tag(EVENTS[topic])
        if topic == events.ADAPTATION_ABORTED:
            detail = tag(EVENTS[topic], {"reason": message.get("reason", "")})
        return {"detail": detail, "message": _fields(message, SCHEMA["message"])}

    def outcome(self, wire):
        # Current outcomes already use the classic tag paths and field names;
        # RPIO supplies exact acquired references rather than inline copies.
        return wire

    def validate_evidence(self, kind, topic, slots):
        for name, ref in slots.items():
            expected = SLOTS.get(name)
            if name == "result":
                detection = topic in (events.DETECTION_COMPLETED, events.CYCLE_COMPLETED)
                expected = "Detections" if detection else "LegitResult"
            if expected is None or ref["key"] != expected:
                raise ValueError(f"{topic}: undeclared or mistyped evidence slot {name!r}")


CODEC = ClassicCodec()
