"""On failure, unobserved callbacks log and return so the listener keeps running.
Observed callbacks re-raise so rpclpy records the failure in the journal.
"""
import functools
import json
from concurrent.futures import Future
from uuid import uuid4

from rpclpy.node import Node

from maplek.transport import service_topic
from maplek.correlation import identity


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


class MapleNode(Node):
    """An rpclpy node with correlated requests to the managed core."""

    def __init__(self, config, **options):
        super().__init__(config, **options)
        self._client_id = uuid4().hex
        self._reply_topic = f"{service_topic(config)}/reply/{self._client_id}"
        self._pending = {}
        # The message listener can receive replies while the event listener
        # is executing a callback that waits for the managed-system service.
        self.message_manager.subscribe(self._reply_topic, self._receive_reply)

    def register_event_callback(self, event_key, callback):
        wire_topic = self.config.get("input_topics", {}).get(event_key, event_key)
        if self._observation is None:
            return super().register_event_callback(wire_topic, callback)
        observed = self._observation.wrap("event", event_key, callback)

        def supervise(message):
            try:
                return observed(message)
            finally:
                if self.observation_failed:
                    try:
                        failure = identity(message)
                    except (ValueError, TypeError):
                        failure = identity()
                    failure.update(role=type(self).__name__, run_id=self.config["run_id"])
                    self.message_manager.publish(
                        f"{service_topic(self.config)}/failure", json.dumps(failure))

        self.event_manager.subscribe(wire_topic, supervise)

    def _receive_reply(self, message):
        reply = json.loads(message)
        future = self._pending.get(reply["id"])
        if future is not None and not future.done():
            if "error" in reply:
                future.set_exception(RuntimeError(reply["error"]))
            else:
                future.set_result(reply["value"])

    def call_service(self, operation, *args):
        request_id = uuid4().hex
        future = self._pending[request_id] = Future()
        try:
            self.message_manager.publish(service_topic(self.config), json.dumps({
                "id": request_id, "client": self._client_id, "op": operation, "args": args,
            }))
            return future.result(timeout=120)
        finally:
            self._pending.pop(request_id, None)
