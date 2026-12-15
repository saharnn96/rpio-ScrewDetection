"""Handwritten Monitor callback for the screw-detection MAPLE-K loop."""
import json
import os
from uuid import uuid4

from rpio_observation.outcomes import Monitored
from rpclpy.node import Node
from rpclpy.utils import timeit_callback

from Realization.ManagingSystem import correlation as corr
from Realization.ManagingSystem.Bindings import events, services
from Realization.ManagingSystem.Messages.messages import (
    ActiveModel, EntropyHistory, FrameRef, InPlanning, ReplanningCounter, RunningAvgEntropy,
)
from Realization.ManagingSystem.runtime import ServiceClient, safe_callback


class Monitor(Node):
    """Request a frame from the managed core and publish its Knowledge reference."""

    def __init__(self, config=None, verbose=True, **options):
        #<!-- cc_init START--!>
        super().__init__(config=config, verbose=verbose, **options)
        self.services = ServiceClient(self)
        self._name = "Monitor"
        self.run_id = (config or {}).get("run_id") or uuid4().hex
        self.logger.info("Monitor instantiated")
        # Seed shared knowledge with default instances.
        self.write_knowledge(corr.stamp(ActiveModel(), run_id=self.run_id))
        self.write_knowledge(corr.stamp(EntropyHistory(), run_id=self.run_id))
        self.write_knowledge(corr.stamp(RunningAvgEntropy(), run_id=self.run_id))
        self.write_knowledge(corr.stamp(InPlanning(), run_id=self.run_id))
        self.write_knowledge(corr.stamp(ReplanningCounter(), run_id=self.run_id))
        #<!-- cc_init END--!>

    @timeit_callback
    @safe_callback
    def monitor(self, msg):
        #<!-- cc_code_monitor START--!>
        self.service_started("SV-01")
        data = json.loads(msg) if isinstance(msg, str) else (msg or {})
        context = corr.identity(data, run_id=data.get("run_id") or self.run_id,
                                cycle_id=data.get("cycle_id") or uuid4().hex)
        detection_type = data.get("detection_type", "pc_screen")
        tcp_pose = data.get("tcp_pose") or self.services.call(services.GET_TCP_POSE)

        ref = self.services.call(services.CAPTURE, detection_type)
        frame_ref = corr.stamp(FrameRef(), context)
        frame_ref.frame_path = ref["frame_path"]
        frame_ref.timestamp = ref["timestamp"]
        frame_ref.detection_type = detection_type
        frame_ref.tcp_pose = tcp_pose
        frame_ref.brightness = ref["brightness"]
        self.write_knowledge(frame_ref)

        self.logger.info("MONITOR: captured %s (brightness=%.1f)",
                         os.path.basename(ref["frame_path"]), ref["brightness"])
        corr.emit(self, events.OBSERVATION_RECORDED, frame_ref, evidence={"frame": frame_ref})
        self.service_completed("SV-01")
        return Monitored(frame_ref)
        #<!-- cc_code_monitor END--!>
