"""Legitimate callback for the screw-detection MAPLE-K loop."""
import os
from rpclpy.utils import timeit_callback
from managed_system import core as ss
from managing_system.messages import EntropyHistory, RunningAvgEntropy, CandidateModel, InPlanning, ReplanningCounter, LegitResult
from managing_system import correlation as corr
from rpio_observation.outcomes import Aborted, Accepted, BudgetExhausted, Rejected
from managing_system.runtime import safe_callback
from managing_system.bindings.legitimate import Legitimate as LegitimateBindings
from managing_system.policy import DEFAULT_ADAPTATION


class Legitimate(LegitimateBindings):
    """LEGITIMATE: re-test the candidate on the last N frames before committing."""

    max_replans = DEFAULT_ADAPTATION["max_replans"]
    entropy_threshold = DEFAULT_ADAPTATION["entropy_threshold"]

    def __init__(self, config=None, verbose=True, **options):
        super().__init__(config=config, verbose=verbose, **options)
        self._name = "Legitimate"
        self.logger.info("Legitimate instantiated")

    @timeit_callback
    @safe_callback
    def legitimizer(self, msg):
        candidate = self.read_knowledge(CandidateModel)
        run_avg = self.read_knowledge(RunningAvgEntropy)
        replans = self.read_knowledge(ReplanningCounter)
        corr.stamp(replans, candidate)

        # Re-run the candidate over the rolling images from disk.
        self.service_started("SV-06")
        entropies = []
        complete = True
        evidence_paths = ss.CORE.list_rolling_images()
        for img_path in evidence_paths:
            _, e = ss.CORE.detect(img_path, candidate.model_id)
            complete = complete and e is not None
            entropies.append(e if e is not None else 1.0)
        candidate_avg = sum(entropies) / len(entropies) if entropies else None
        self.service_completed("SV-06")

        result = corr.stamp(LegitResult(), corr.caused_by(msg, candidate))
        result.evidence_paths = list(evidence_paths)
        result.evidence_count = len(entropies)
        result.evidence_complete = bool(entropies) and complete
        result.evidence_unique = len(set(evidence_paths)) == len(evidence_paths)
        history = self.read_knowledge(EntropyHistory)
        result.evidence_matches_window = (
            [os.path.basename(p) for p in evidence_paths]
            == [os.path.basename(p) for p in getattr(history, "frame_paths", [])])
        result.candidate_model_id = candidate.model_id
        result.candidate_avg_entropy = candidate_avg
        result.current_avg_entropy = run_avg.value

        # Relaxed gate: the candidate does not have to strictly beat the
        # incumbent. It is legit if it improves on the current average OR its
        # own average is below the anomaly threshold - i.e. deploying it would
        # clear the anomaly that started this planning cycle.
        beats_current = (candidate_avg is not None and run_avg.value is not None
                         and candidate_avg < run_avg.value)
        decision = self.rescore_window(
            has_score=candidate_avg is not None, has_current=run_avg.value is not None,
            score=candidate_avg, current=run_avg.value, threshold=self.entropy_threshold,
            retry_count=replans.count + 1, budget=self.max_replans,
        )

        cur = f"{run_avg.value:.3f}" if run_avg.value is not None else "n/a"
        verdict = {"plan": candidate, "result": result, "counter": replans}
        if decision == "plan_validated":
            self.service_started("SV-07")
            result.is_legit = True
            self.write_knowledge(result)
            replans.count = 0
            self.write_knowledge(replans)
            reason = ("beats current avg" if beats_current
                      else "below anomaly threshold")
            self.logger.info("LEGITIMATE: candidate avg %.3f (current %s, "
                             "threshold %.3f) -> ACCEPT (%s)",
                             candidate_avg, cur, self.entropy_threshold, reason)
            self.plan_validated(result, evidence=verdict)
            self.service_completed("SV-07")
            return Accepted(candidate, result)
        else:
            result.is_legit = False
            self.write_knowledge(result)
            replans.count += 1
            self.write_knowledge(replans)
            ca = f"{candidate_avg:.3f}" if candidate_avg is not None else "n/a"
            if decision == "plan_rejected":
                self.service_started("SV-08")
                self.logger.warning("LEGITIMATE: reject (cand %s >= cur %s and >= "
                                    "threshold %.3f) -> re-plan #%d",
                                    ca, cur, self.entropy_threshold, replans.count)
                self.plan_rejected(result, evidence=verdict)
                self.service_completed("SV-08")
                return Rejected(candidate, result)
            self.service_started("SV-10")
            in_planning = self.read_knowledge(InPlanning)
            in_planning.in_planning = False
            self.write_knowledge(in_planning)
            self.logger.error("LEGITIMATE: reject and max replans (%d) reached -> abort",
                              self.max_replans)
            self.adaptation_aborted(result, evidence=verdict,
                      reason="replan_budget_exhausted")
            self.service_completed("SV-10")
            return Aborted(BudgetExhausted())
