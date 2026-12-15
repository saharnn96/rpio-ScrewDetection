"""On failure, unobserved callbacks log and return so the listener keeps running.
Observed callbacks re-raise so rpclpy records the failure in the journal.
"""
import contextlib
import functools
import json
from concurrent.futures import Future
from uuid import uuid4

from rpclpy.node import Node

from Realization.ManagingSystem.transport import service_topic
from Realization.ManagingSystem.correlation import identity


def safe_callback(fn):
    """Run a node callback with the failure policy above."""
    @functools.wraps(fn)
    def wrapper(self, msg):
        try:
            return fn(self, msg)
        except Exception:
            self.logger.exception("%s.%s failed on this event",
                                  type(self).__name__, fn.__name__)
            if self._observation is not None:
                raise
    return wrapper


def shutdown_nodes(nodes):
    """Release every constructed node while preserving the original startup error."""
    for node in reversed(nodes):
        with contextlib.suppress(Exception):
            node.shutdown()


def subscribe(event_key, callback):
    """Subscribe a bound node method and report observed failures over rpclpy."""
    node = callback.__self__
    wire_topic = node.config.get("input_topics", {}).get(event_key, event_key)
    if node._observation is None:
        return node.register_event_callback(wire_topic, callback)
    observed = node._observation.wrap("event", event_key, callback)

    def supervise(message):
        try:
            return observed(message)
        finally:
            if node.observation_failed:
                try:
                    failure = identity(message)
                except (ValueError, TypeError):
                    failure = identity()
                failure.update(role=type(node).__name__, run_id=node.config["run_id"])
                node.message_manager.publish(
                    f"{service_topic(node.config)}/failure", json.dumps(failure))

    node.event_manager.subscribe(wire_topic, supervise)


class ServiceClient:
    """Send requests to the managed core over a node's rpclpy message transport."""

    def __init__(self, node: Node):
        self._bus = node.message_manager
        self._topic = service_topic(node.config)
        self._client_id = uuid4().hex
        self._pending = {}
        # The message listener can receive replies while the event listener
        # is executing a callback that waits for the managed-system service.
        self._bus.subscribe(f"{self._topic}/reply/{self._client_id}", self._receive_reply)

    def _receive_reply(self, message):
        reply = json.loads(message)
        future = self._pending.get(reply["id"])
        if future is not None and not future.done():
            if "error" in reply:
                future.set_exception(RuntimeError(reply["error"]))
            else:
                future.set_result(reply["value"])

    def call(self, operation, *args):
        request_id = uuid4().hex
        future = self._pending[request_id] = Future()
        try:
            self._bus.publish(self._topic, json.dumps({
                "id": request_id, "client": self._client_id, "op": operation, "args": args,
            }))
            return future.result(timeout=120)
        finally:
            self._pending.pop(request_id, None)
