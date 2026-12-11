"""How the MAPLE-K nodes run their callbacks: the callback failure policy.

The business nodes in `maplek` decorate each callback with
:func:`safe_callback` and derive from :class:`MapleNode`; neither the policy
nor its failure flag is business behaviour.

rpclpy dispatches events on the node's redis listener thread; an uncaught
exception unwinds that thread's listen loop and the node silently stops
receiving events forever. So the policy depends on whether the node is
observed:

* an unobserved node logs the failure and keeps listening (the callback
  returns None, as before observation existed);
* an observed node re-raises it: rpclpy admits an ``Aborted`` End
  (``callback_exception``) and sets ``node.observation_failed``, so the trial
  cannot be reported as successful.

Either way the node's :attr:`MapleNode.callback_failed` flag is set, so a
harness also sees a failure that happened on a listener thread.
"""
import functools
import json
from concurrent.futures import Future
from uuid import uuid4

from rpclpy.node import Node

from maplek.transport import service_topic


def safe_callback(fn):
    """Run a node callback with the failure policy above."""
    @functools.wraps(fn)
    def wrapper(self, msg):
        try:
            return fn(self, msg)
        except Exception:
            self.callback_failed = True
            self.logger.exception("%s.%s failed on this event",
                                  type(self).__name__, fn.__name__)
            if self._observation is not None:
                raise
    return wrapper


class MapleNode(Node):
    """A MAPLE-K node: an rpclpy Node that flags a failed callback."""

    callback_failed = False

    def __init__(self, config, **options):
        super().__init__(config, **options)
        self._client_id = uuid4().hex
        self._reply_topic = f"{service_topic(config)}/reply/{self._client_id}"
        self._pending = {}
        # The message listener can receive replies while the event listener
        # is executing a callback that waits for the managed-system service.
        self.message_manager.subscribe(self._reply_topic, self._receive_reply)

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
