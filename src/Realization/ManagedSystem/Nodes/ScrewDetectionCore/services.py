"""Serve the managed core's modelled operations over rpclpy messages."""
import json
import re
from threading import RLock

from rpclpy.CommunicationManager import CommunicationManager

from Realization.ManagingSystem.Bindings import services
from Realization.ManagingSystem.transport import service_topic


class CoreServer:
    operations = services.OPERATIONS

    def __init__(self, config, core):
        self.core = core
        self._lock = RLock()
        self.topic = service_topic(config)
        self.bus = CommunicationManager(config["Message_Manager_Config"])
        self.bus.subscribe(self.topic, self._request)

    def start(self):
        self.bus.start()
        return self

    def shutdown(self):
        self.bus.stop()

    def _request(self, message):
        try:
            request = json.loads(message)
            client = request["client"]
            request_id = request["id"]
            if not all(isinstance(value, str) and re.fullmatch(r"[a-f0-9]{32}", value)
                       for value in (client, request_id)):
                return
        except (ValueError, KeyError, TypeError):
            return
        reply = {"id": request_id}
        operation = request.get("op")
        try:
            if operation not in self.operations:
                raise ValueError(f"Unknown core service {operation}")
            with self._lock:
                value = getattr(self.core, operation)(*request["args"])
            if operation == services.DETECT:
                detections, entropy = value
                value = [[{"label": item.label,
                           "box": [float(x) for x in item.box] if item.box is not None else None,
                           "score": float(item.score) if item.score is not None else None,
                           "entropy": float(item.entropy) if item.entropy is not None else None}
                          for item in detections], float(entropy) if entropy is not None else None]
            wire = json.dumps({**reply, "value": value})
        except Exception as exc:
            wire = json.dumps({**reply, "error": f"{operation}: {type(exc).__name__}: {exc}"})
        self.bus.publish(f"{self.topic}/reply/{client}", wire)
