"""Handwritten Analysis callback for the screw-detection MAPLE-K loop."""
from uuid import uuid4

from rpio_observation.outcomes import Anomaly, Nominal
from rpclpy.node import Node
from rpclpy.utils import timeit_callback

from Realization.ManagingSystem import correlation as corr
from Realization.ManagingSystem.Bindings import events, guards, services
from Realization.ManagingSystem.Messages.messages import (
    ActiveModel, Detections, EntropyHistory, FrameRef, InPlanning, ReplanningCounter,
    RunningAvgEntropy,
)
from Realization.ManagingSystem.policy import DEFAULT_ADAPTATION
from Realization.ManagingSystem.runtime import ServiceClient, safe_callback


class Analysis(Node):
    """ANALYZE: run UQ, update the entropy window, flag anomalies."""

    entropy_window_size = DEFAULT_ADAPTATION["entropy_window_size"]
    entropy_threshold = DEFAULT_ADAPTATION["entropy_threshold"]

    def __init__(self, config=None, verbose=True, **options):
        #<!-- cc_init START--!>
        super().__init__(config=config, verbose=verbose, **options)
        self.services = ServiceClient(self)
        self._name = "Analysis"
        self.logger.info("Analysis instantiated")
        #<!-- cc_init END--!>

    @timeit_callback
    @safe_callback
    def analysis(self, msg):
        #<!-- cc_code_analysis START--!>
        self.service_started("SV-03")
        self.service_started("SV-02")
        frame_ref = self.read_knowledge(FrameRef)
        active = self.read_knowledge(ActiveModel)

        # The task (detection_type) picks the base model; MAPLE-K only owns the
        # model choice for the adaptive (closeup) task.
        detection_type = getattr(frame_ref, "detection_type", None)
        model_id = self.services.call(services.RESOLVE_MODEL_ID, detection_type, active.model_id)
        detections, screw_entropy = self.services.call(services.DETECT, frame_ref.frame_path, model_id)

        # Store a JSON-friendly detection summary.
        det_msg = corr.stamp(Detections(), corr.caused_by(msg, frame_ref))
        det_msg.model_id = model_id
        det_msg.frame_path = frame_ref.frame_path
        det_msg.detection_type = detection_type
        # Record the execution branch, not a guess from the selected model ID.
        det_msg.adaptive_cycle = bool(self.services.call(services.IS_ADAPTIVE, detection_type))
        det_msg.items = detections
        det_msg.screw_entropy = float(screw_entropy) if screw_entropy is not None else None
        self.write_knowledge(det_msg)
        self.service_completed("SV-02")

        # Detections are in the knowledge store - anyone blocked on this cycle
        # (e.g. the XMLRPC bridge serving the UR pendant) can proceed now.
        # The entropy/adaptation logic below is MAPLE-K-internal and must not
        # gate the pendant's synchronous call.
        corr.emit(self, events.DETECTION_COMPLETED, det_msg,
                  evidence={"frame": frame_ref, "result": det_msg, "active": active})
        self.service_completed("SV-03")

        hist = run_avg = in_planning = None
        if det_msg.adaptive_cycle and screw_entropy is not None:
            hist, run_avg, in_planning = self.update_window(frame_ref, model_id, screw_entropy)
        decision = guards.evaluate_window(
            adaptive=det_msg.adaptive_cycle, has_entropy=screw_entropy is not None,
            samples=len(hist.values) if hist is not None else 0, window_size=self.entropy_window_size,
            average=run_avg.value if run_avg is not None else 0.0, threshold=self.entropy_threshold,
            planning=bool(in_planning and in_planning.in_planning),
        )
        anomaly = decision == events.ANOMALY_DETECTED
        episode_id = ""
        if anomaly:
            self.service_started("SV-04")
            episode_id = uuid4().hex
            corr.stamp(in_planning, frame_ref, episode_id=episode_id)
            # A terminal rejection may retain R+1. Only a NEW episode resets it.
            counter = corr.stamp(ReplanningCounter(), in_planning)
            self.write_knowledge(counter)
            in_planning.in_planning = True
            self.write_knowledge(in_planning)
            self.logger.warning("ANALYZE: anomaly! avg %.3f > threshold %.3f -> trigger Plan",
                                run_avg.value, self.entropy_threshold)
            corr.emit(self, events.ANOMALY_DETECTED, in_planning,
                      evidence={"history": hist, "average": run_avg, "counter": counter})
            self.service_completed("SV-04")
        corr.emit(self, events.CYCLE_COMPLETED, det_msg, evidence={"result": det_msg},
                  episode_id=episode_id)
        return Anomaly(run_avg) if anomaly else Nominal()
        #<!-- cc_code_analysis END--!>

    def update_window(self, frame_ref, model_id, screw_entropy):
        hist = self.read_knowledge(EntropyHistory)
        corr.stamp(hist, frame_ref)
        hist.model_id = model_id
        hist.values.append(screw_entropy)
        hist.cycle_ids = getattr(hist, "cycle_ids", []) + [frame_ref.cycle_id]
        hist.frame_paths = getattr(hist, "frame_paths", []) + [frame_ref.frame_path]
        if len(hist.values) > self.entropy_window_size:
            hist.values.pop(0)
            hist.cycle_ids.pop(0)
            hist.frame_paths.pop(0)
        self.write_knowledge(hist)

        avg = sum(hist.values) / len(hist.values)
        run_avg = corr.stamp(RunningAvgEntropy(), frame_ref)
        run_avg.value = avg
        self.write_knowledge(run_avg)

        self.logger.info("ANALYZE: screw_entropy=%.3f  running_avg=%.3f (window=%d)",
                         screw_entropy, avg, len(hist.values))

        in_planning = self.read_knowledge(InPlanning)
        return hist, run_avg, in_planning
