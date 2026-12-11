"""Analysis callback for the screw-detection MAPLE-K loop."""
from functools import partialmethod
from rpclpy.utils import timeit_callback
from maplek.messages import FrameRef, Detections, EntropyHistory, RunningAvgEntropy, ActiveModel, InPlanning, ReplanningCounter
from maplek import correlation as corr
from rpio_observation.outcomes import Anomaly, Nominal
from rpclpy.node import Node
from maplek.runtime import ServiceClient, register_callbacks, safe_callback
from maplek.bindings import analysis as ports
from maplek.policy import DEFAULT_ADAPTATION


class Analysis(Node):
    """ANALYZE: run UQ, update the entropy window, flag anomalies."""

    register_callbacks = partialmethod(register_callbacks, ports.CALLBACKS)

    entropy_window_size = DEFAULT_ADAPTATION["entropy_window_size"]
    entropy_threshold = DEFAULT_ADAPTATION["entropy_threshold"]

    def __init__(self, config=None, verbose=True, **options):
        super().__init__(config=config, verbose=verbose, **options)
        self.services = ServiceClient(self)
        self._name = "Analysis"
        self.logger.info("Analysis instantiated")

    @timeit_callback
    @safe_callback
    def analysis(self, msg):
        self.service_started("SV-03")
        self.service_started("SV-02")
        frame_ref = self.read_knowledge(FrameRef)
        active = self.read_knowledge(ActiveModel)

        # The task (detection_type) picks the base model; MAPLE-K only owns the
        # model choice for the adaptive (closeup) task.
        detection_type = getattr(frame_ref, "detection_type", None)
        model_id = self.services.call(ports.RESOLVE_MODEL_ID, detection_type, active.model_id)
        detections, screw_entropy = self.services.call(ports.DETECT, frame_ref.frame_path, model_id)

        # Store a JSON-friendly detection summary.
        det_msg = corr.stamp(Detections(), corr.caused_by(msg, frame_ref))
        det_msg.model_id = model_id
        det_msg.frame_path = frame_ref.frame_path
        det_msg.detection_type = detection_type
        # Record the execution branch, not a guess from the selected model ID.
        det_msg.adaptive_cycle = bool(self.services.call(ports.IS_ADAPTIVE, detection_type))
        det_msg.items = detections
        det_msg.screw_entropy = float(screw_entropy) if screw_entropy is not None else None
        self.write_knowledge(det_msg)
        self.service_completed("SV-02")

        # Detections are in the knowledge store - anyone blocked on this cycle
        # (e.g. the XMLRPC bridge serving the UR pendant) can proceed now.
        # The entropy/adaptation logic below is MAPLE-K-internal and must not
        # gate the pendant's synchronous call.
        corr.emit(self, ports.DETECTION_COMPLETED, det_msg,
                  evidence={"frame": frame_ref, "result": det_msg, "active": active})
        self.service_completed("SV-03")

        hist = run_avg = in_planning = None
        if det_msg.adaptive_cycle and screw_entropy is not None:
            hist, run_avg, in_planning = self.update_window(frame_ref, model_id, screw_entropy)
        decision = ports.evaluate_window(
            adaptive=det_msg.adaptive_cycle, has_entropy=screw_entropy is not None,
            samples=len(hist.values) if hist is not None else 0, window_size=self.entropy_window_size,
            average=run_avg.value if run_avg is not None else 0.0, threshold=self.entropy_threshold,
            planning=bool(in_planning and in_planning.in_planning),
        )
        anomaly = decision == "anomaly_detected"
        episode_id = ""
        if anomaly:
            self.service_started("SV-04")
            episode_id = corr.uuid.uuid4().hex
            corr.stamp(in_planning, frame_ref, episode_id=episode_id)
            # A terminal rejection may retain R+1. Only a NEW episode resets it.
            counter = corr.stamp(ReplanningCounter(), in_planning)
            self.write_knowledge(counter)
            in_planning.in_planning = True
            self.write_knowledge(in_planning)
            self.logger.warning("ANALYZE: anomaly! avg %.3f > threshold %.3f -> trigger Plan",
                                run_avg.value, self.entropy_threshold)
            corr.emit(self, ports.ANOMALY_DETECTED, in_planning,
                      evidence={"history": hist, "average": run_avg, "counter": counter})
            self.service_completed("SV-04")
        corr.emit(self, ports.CYCLE_COMPLETED, det_msg, evidence={"result": det_msg},
                             episode_id=episode_id)
        return Anomaly(run_avg) if anomaly else Nominal()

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
