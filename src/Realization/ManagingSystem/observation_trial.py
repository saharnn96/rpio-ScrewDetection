"""One observed MAPLE-K trial: create the run, run the nodes, dump the journal.

The order is the whole protocol:

1. :func:`trial_config` gives every producer the same ``Observation_Config``
   with a fresh namespace.
2. :meth:`ObservedTrial.open` creates the run (``create_run``) before any
   node exists, so initial Knowledge writes are journalled.
3. :meth:`ObservedTrial.build` constructs and starts the nodes.
4. The workload waits for correlated cycle and adaptation events.
5. :meth:`ObservedTrial.finish` shuts every node down, drains the rpclpy
   failure channel, dumps the whole journal
   and writes the trial record. A failed trial yields no record.

Memory and Redis trials use the same path.
"""
from __future__ import annotations

import copy
import hashlib
import json
import pathlib
import threading
import uuid
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

from rpclpy.CommunicationManager import CommunicationManager

from rpio_observation import MemoryJournal, create_run, dump
from rpio_observation.core import canonical_text
from rpio_observation.journal import RedisJournal

from Realization.ManagingSystem.Bindings.roles import INPUT_CONFIG_KEY, MODEL_SHA256, ROLE_CONFIG_KEYS, ROLES
from Realization.ManagingSystem.transport import service_topic

#: Supported trial deployments (see :func:`trial_config`).
TRANSPORTS = ("local", "redis-store", "redis")


class TrialFailed(RuntimeError):
    """The trial cannot yield a journal; ``failures`` says why."""

    def __init__(self, message: str, failures: Sequence[Tuple[str, str]] = ()):
        super().__init__(message if not failures else f"{message}: {list(failures)}")
        self.failures = tuple(failures)


def trial_config(config: Mapping[str, Any], *, namespace: str, transport: str = "local",
                 redis: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    """The managing-system configuration of one observed trial.

    ``transport`` is one of :data:`TRANSPORTS`: ``"local"`` (in-process
    LocalBus and Knowledge, shared memory journal), ``"redis-store"``
    (synchronous LocalBus delivery, Redis Knowledge and journal) or
    ``"redis"`` (Redis pub/sub, Knowledge and journal); ``redis`` is
    ``{host, port, db}``.
    """
    template = dict(config.get("Observation_Config") or {})
    if set(template) - {"role", "loop", "producer"}:
        raise ValueError(f"unexpected Observation_Config keys {sorted(template)}")
    from Realization.ManagingSystem.observation_codec import CODEC
    observation = {**copy.deepcopy(template), "namespace": namespace, "codec": CODEC}
    out = copy.deepcopy(dict(config))
    out.pop("Observation_Config", None)
    for key in ROLE_CONFIG_KEYS.values():
        section = out[key]
        section["Observation_Config"] = copy.deepcopy(observation)
        _set_transport(section, namespace, transport, redis)
    return out


def _set_transport(section: Dict[str, Any], namespace: str, transport: str,
                   redis: Optional[Mapping[str, Any]]) -> None:
    if transport not in TRANSPORTS:
        raise ValueError(f"unknown trial transport {transport!r}; use {TRANSPORTS}")
    section.setdefault("Logger_Config", {})["logger_type"] = "terminal"
    if transport == "local":
        section["Knowledge_Config"] = {"knowledge_type": "local", "db": 0}
    else:
        if not redis:
            raise ValueError(f"{transport} transport needs redis={{host, port, db}}")
        host, port = redis["host"], int(redis["port"])
        section["Knowledge_Config"] = {"knowledge_type": "redis", "host": host,
                                       "port": port, "db": int(redis.get("db", 0))}
    for key in ("Event_Manager_Config", "Message_Manager_Config"):
        section[key] = ({"protocol": "redis", "host": host, "port": port}
                        if transport == "redis" else {"protocol": "local", "bus": namespace})


def driver_config(trial: Mapping[str, Any]) -> Dict[str, Any]:
    """Configuration of an unobserved workload driver on the trial's bus.

    The driver shares the transport, not the observed Knowledge store: it gets
    process-local Knowledge of its own.
    """
    section = copy.deepcopy(trial[INPUT_CONFIG_KEY])
    section.pop("Observation_Config")
    section["Knowledge_Config"] = {"knowledge_type": "local", "db": 0}
    for name in ("knowledgeIn", "knowledgeOut", "eventIn", "eventOut"):
        section.pop(name, None)
    return section


@dataclass(frozen=True)
class TrialRecord:
    """What a finished trial persists beside its journal (``*.trial.json``)."""
    namespace: str
    epoch: str
    journal_file: str
    record_count: int
    sha256: str
    scenario: Mapping[str, Any] = field(default_factory=dict)
    journal_clock: str = ""
    model_sha256: str = ""

    @classmethod
    def load(cls, path: pathlib.Path) -> "TrialRecord":
        return cls(**json.loads(pathlib.Path(path).read_text()))


def ordered_records(knowledge, phases):
    """Emit setup first, then pair each atomic Redis write with its Phase.

    Both streams retain insertion order. Redis TIME can repeat or go backwards,
    so preserve the recorded timestamps without using them as ordering keys.
    """
    writes = iter(knowledge)
    current = next(writes, None)
    while current and current["payload"]["version"]["written_by"]["$tag"] == "Node":
        yield current
        current = next(writes, None)
    for phase in phases:
        payload = phase["payload"]
        if payload["step"]["$tag"] == "Write":
            link = payload["knowledge"]
            if current is None or link["$tag"] != "One":
                raise ValueError("Missing Knowledge record or Write reference")
            version = current["payload"]["version"]
            if version["ref"] != link["payload"]:
                raise ValueError("Knowledge record does not match Write reference")
            yield current
            current = next(writes, None)
        yield phase
    if current is not None:
        raise ValueError("Knowledge record without a Write phase")


def _dump_redis(reader, path):
    phases = reader.phase_journal()
    knowledge = reader.knowledge_journal()
    records = ordered_records((e.record for e in knowledge), (e.record for e in phases))
    data = "".join(canonical_text(record) + "\n" for record in records).encode()
    path.write_bytes(data)
    return {"epoch": reader.epoch, "count": len(knowledge) + len(phases),
            "sha256": hashlib.sha256(data).hexdigest()}


class ObservedTrial:
    """The run and nodes of one trial; see the module docstring."""

    def __init__(self, config: Dict[str, Any], namespace: str, epoch: str,
                 memory: Optional[MemoryJournal], redis: Optional[Mapping[str, Any]],
                 directory: pathlib.Path, name: str):
        self.config = config
        self.namespace = namespace
        self.epoch = epoch
        self.memory = memory
        self.redis = redis
        self.directory = directory
        self.name = name
        self.nodes: List[Any] = []
        self._reader = memory if memory is not None else RedisJournal(redis, namespace)

        section = config[INPUT_CONFIG_KEY]
        self._failures = set()
        self._drained = threading.Event()
        self._failure_topic = f"{service_topic(section)}/failure"
        self._status = CommunicationManager(section["Message_Manager_Config"])
        self._status.subscribe(self._failure_topic, self._failure)
        self._status.start()

    def _failure(self, message):
        notice = json.loads(message)
        if notice.get("drain") == self.epoch:
            self._drained.set()
        elif notice.get("run_id") == self.config[INPUT_CONFIG_KEY].get("run_id"):
            self._failures.add((notice["role"], "observation failed"))

    @classmethod
    def open(cls, config: Dict[str, Any], directory: pathlib.Path, name: str = "trial"
             ) -> "ObservedTrial":
        """Create the run; its journal is dumped to ``directory/<name>.jsonl``."""
        directory = pathlib.Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        section = config[INPUT_CONFIG_KEY]
        namespace = section["Observation_Config"]["namespace"]
        knowledge = section["Knowledge_Config"]
        if knowledge["knowledge_type"] == "local":
            memory = MemoryJournal()
            epoch = create_run(namespace, backend=memory)
            return cls(config, namespace, epoch, memory, None, directory, name)
        redis = {key: knowledge[key] for key in ("host", "port", "db")}
        if section["Event_Manager_Config"]["protocol"] == "redis":
            _require_private_channels(redis, config)
        epoch = create_run(namespace, redis_config=redis)
        return cls(config, namespace, epoch, None, redis, directory, name)

    # -- nodes -------------------------------------------------------------
    def build(self) -> List[Any]:
        """Construct and start the modelled nodes; refuse a failed or partial start."""
        from Realization.ManagingSystem.startup import build_nodes

        try:
            self.nodes = build_nodes(self.config, observation_backend=self.memory)
        except BaseException:
            self.abandon()
            raise
        problems = self.failures()
        if sorted(type(node).__name__ for node in self.nodes) != sorted(ROLES) or problems:
            self.abandon()
            raise TrialFailed("nodes did not start cleanly", problems)
        return self.nodes

    def failures(self) -> List[Tuple[str, str]]:
        """Failures reported by observed producers on this trial's rpclpy transport."""
        return sorted(self._failures.copy())

    # -- supervision reads --------------------------------------------------
    def current(self, cls: type) -> Any:
        """The current committed value for reporting the trial result."""
        text = self._reader.current(cls.name)
        if text is None or text == "null":
            return None
        obj = cls.__new__(cls)
        obj.__dict__.update(json.loads(text)["value"])
        return obj

    def admitted_through(self) -> int:
        """The last admitted journal sequence (a supervision read)."""
        if self.memory is not None:
            return len(self.memory.records()[1])
        return int(self._reader.client.get(f"{self.namespace}:seq") or 0)

    # -- completion ----------------------------------------------------------
    def _shutdown(self) -> List[Tuple[str, str]]:
        problems = []
        for node in self.nodes:
            try:
                node.shutdown()
            except Exception as exc:
                problems.append((type(node).__name__, f"shutdown: {type(exc).__name__}"))
        try:
            self._status.publish(self._failure_topic, json.dumps({"drain": self.epoch}))
            if not self._drained.wait(5):
                problems.append(("Supervisor", "failure channel did not drain"))
        finally:
            self._status.stop()
        return problems

    def abandon(self) -> None:
        """Stop everything without a journal."""
        self._shutdown()
        self._reader.close()

    def finish(self, scenario: Optional[Mapping[str, Any]] = None) -> TrialRecord:
        """Shut down, check failures, dump the journal and persist its record."""
        problems = self._shutdown() + self.failures()
        if problems:
            self._reader.close()
            raise TrialFailed("trial failed; no journal was written", problems)
        journal = self.directory / f"{self.name}.jsonl"
        try:
            if self.memory is None:
                summary = _dump_redis(self._reader, journal)
            else:
                summary = dump(self.memory, self.namespace, journal)
        finally:
            self._reader.close()
        record = TrialRecord(self.namespace, summary["epoch"], journal.name,
                             summary["count"], summary["sha256"], dict(scenario or {}), self._reader.clock,
                             model_sha256=MODEL_SHA256)
        (self.directory / f"{self.name}.trial.json").write_text(
            json.dumps(asdict(record), indent=2, sort_keys=True) + "\n")
        return record


def _require_private_channels(redis: Mapping[str, Any], config: Mapping[str, Any]) -> None:
    """Refuse a Redis pub/sub trial whose channels another deployment uses.

    Redis pub/sub channels are global to the server (not to a database or a
    namespace), so two loops on one server would deliver each other's events.
    """
    import redis as redis_module
    topics = sorted({p["property"]["topic"]
                     for key in ROLE_CONFIG_KEYS.values() for direction in ("eventIn", "eventOut")
                     for p in (config[key][direction].get("properties") or [])})
    client = redis_module.Redis(host=redis["host"], port=redis["port"], db=redis["db"])
    try:
        busy = [(name, count) for name, count in client.pubsub_numsub(*topics) if count]
    finally:
        client.close()
    if busy:
        raise TrialFailed("another deployment subscribes to this Redis server's loop "
                          "channels; Redis-transport trials need a server of their own",
                          [("transport", f"{_text(name)}: {count} subscribers")
                           for name, count in busy])


def _text(value: Any) -> str:
    return value.decode() if isinstance(value, bytes) else str(value)


def fresh_namespace(prefix: str = "screw-trial") -> str:
    return f"{prefix}-{uuid.uuid4().hex[:12]}"
