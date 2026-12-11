"""Analysis callback for the screw-detection MAPLE-K loop."""
from rpclpy.utils import timeit_callback
from managed_system import core as ss
from managing_system.messages import FrameRef, Detections, EntropyHistory, RunningAvgEntropy, ActiveModel, InPlanning, ReplanningCounter
from managing_system import correlation as corr
from rpio_observation.outcomes import Anomaly, Nominal
from managing_system.runtime import safe_callback
from .bindings.analysis import Analysis as AnalysisBindings
from .policy import DEFAULT_ADAPTATION


class Analysis(AnalysisBindings):
    """ANALYZE: run UQ, update the entropy window, flag anomalies."""

    entropy_window_size = DEFAULT_ADAPTATION["entropy_window_size"]
    entropy_threshold = DEFAULT_ADAPTATION["entropy_threshold"]

    def __init__(self, config=None, verbose=True, **options):
        super().__init__(config=config, verbose=verbose, **options)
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
        model_id = ss.CORE.resolve_model_id(detection_type, active.model_id)
        detections, screw_entropy = ss.CORE.detect(frame_ref.frame_path, model_id)

        # Store a JSON-friendly detection summary.
        det_msg = corr.stamp(Detections(), corr.caused_by(msg, frame_ref))
        det_msg.model_id = model_id
        det_msg.frame_path = frame_ref.frame_path
        det_msg.detection_type = detection_type
        # Record the execution branch, not a guess from the selected model ID.
        det_msg.adaptive_cycle = bool(ss.CORE.is_adaptive(detection_type))
        det_msg.items = [
            {"label": d.label,
             "box": [float(x) for x in d.box] if d.box is not None else None,
             "score": float(d.score) if d.score is not None else None,
             "entropy": float(d.entropy) if d.entropy is not None else None}
            for d in detections
        ]
        det_msg.screw_entropy = float(screw_entropy) if screw_entropy is not None else None
        self.write_knowledge(det_msg)
        self.service_completed("SV-02")

        # Detections are in the knowledge store - anyone blocked on this cycle
        # (e.g. the XMLRPC bridge serving the UR pendant) can proceed now.
        # The entropy/adaptation logic below is MAPLE-K-internal and must not
        # gate the pendant's synchronous call.
        self.detection_completed(det_msg,
                  evidence={"frame": frame_ref, "result": det_msg, "active": active})
        self.service_completed("SV-03")

        # Non-adaptive tasks (topview / screen / fixture) detect and stop here -
        # no entropy window, no anomaly, no model swap.
        if not det_msg.adaptive_cycle:
            self.logger.info("ANALYZE: detection_type=%s is non-adaptive (model %s); "
                             "skipping entropy/anomaly logic", detection_type, model_id)
            self.cycle_completed(det_msg, evidence={"result": det_msg})
            return Nominal()

        if screw_entropy is None:
            self.logger.info("ANALYZE: no single screw/noscrew detection; skipping entropy update")
            self.cycle_completed(det_msg, evidence={"result": det_msg})
            return Nominal()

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

        ss.CORE.append_rolling_image(frame_ref.frame_path, self.entropy_window_size)
        self.logger.info("ANALYZE: screw_entropy=%.3f  running_avg=%.3f (window=%d)",
                         screw_entropy, avg, len(hist.values))

        in_planning = self.read_knowledge(InPlanning)
        anomaly = (avg > self.entropy_threshold and not in_planning.in_planning
                   and len(hist.values) >= self.entropy_window_size)
        if anomaly:
            self.service_started("SV-04")
            corr.stamp(in_planning, frame_ref, episode_id=corr.uuid.uuid4().hex)
            # A terminal rejection may retain R+1. Only a NEW episode resets it.
            counter = corr.stamp(ReplanningCounter(), in_planning)
            self.write_knowledge(counter)
            in_planning.in_planning = True
            self.write_knowledge(in_planning)
            self.logger.warning("ANALYZE: anomaly! avg %.3f > threshold %.3f -> trigger Plan",
                                avg, self.entropy_threshold)
            self.anomaly_detected(in_planning,
                      evidence={"history": hist, "average": run_avg, "counter": counter})
            self.service_completed("SV-04")
        self.cycle_completed(det_msg, evidence={"result": det_msg})
        return Anomaly(run_avg) if anomaly else Nominal()
