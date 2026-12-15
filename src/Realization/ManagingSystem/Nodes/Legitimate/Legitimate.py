"""Handwritten Legitimate callback for the screw-detection MAPLE-K loop."""
from rpio_observation.outcomes import Aborted, Accepted, BudgetExhausted, Rejected
from rpclpy.node import Node
from rpclpy.utils import timeit_callback

from Realization.ManagingSystem import correlation as corr
from Realization.ManagingSystem.Bindings import events, guards, services
from Realization.ManagingSystem.Messages.messages import (
    CandidateModel, EntropyHistory, InPlanning, LegitResult, ReplanningCounter, RunningAvgEntropy,
)
from Realization.ManagingSystem.policy import DEFAULT_ADAPTATION
from Realization.ManagingSystem.runtime import ServiceClient, safe_callback


class Legitimate(Node):
    """LEGITIMATE: re-test the candidate on the last N frames before committing."""

    max_replans = DEFAULT_ADAPTATION["max_replans"]
    entropy_threshold = DEFAULT_ADAPTATION["entropy_threshold"]

    def __init__(self, config=None, verbose=True, **options):
        #<!-- cc_init START--!>
        super().__init__(config=config, verbose=verbose, **options)
        self.services = ServiceClient(self)
        self._name = "Legitimate"
        self.logger.info("Legitimate instantiated")
        #<!-- cc_init END--!>

    @timeit_callback
    @safe_callback
    def legitimizer(self, msg):
        #<!-- cc_code_legitimizer START--!>
        candidate = self.read_knowledge(CandidateModel)
        run_avg = self.read_knowledge(RunningAvgEntropy)
        replans = self.read_knowledge(ReplanningCounter)
        corr.stamp(replans, candidate)

        # Knowledge identifies the frames to rescore in their original order.
        self.service_started("SV-06")
        entropies = []
        complete = True
        history = self.read_knowledge(EntropyHistory)
        window = getattr(history, "frame_paths", [])
        scored = self.services.call(services.SCORE_WINDOW, window, candidate.model_id)
        evidence_paths = []
        for img_path, e in scored:
            evidence_paths.append(img_path)
            complete = complete and e is not None
            entropies.append(e if e is not None else 1.0)
        candidate_avg = sum(entropies) / len(entropies) if entropies else None
        self.service_completed("SV-06")

        result = corr.stamp(LegitResult(), corr.caused_by(msg, candidate))
        result.evidence_paths = evidence_paths
        result.evidence_count = len(entropies)
        result.evidence_complete = bool(entropies) and complete and len(scored) == len(window)
        result.evidence_unique = len(set(evidence_paths)) == len(evidence_paths)
        result.evidence_matches_window = evidence_paths == window
        result.candidate_model_id = candidate.model_id
        result.candidate_avg_entropy = candidate_avg
        result.current_avg_entropy = run_avg.value

        # Relaxed gate: the candidate does not have to strictly beat the
        # incumbent. It is legit if it improves on the current average OR its
        # own average is below the anomaly threshold - i.e. deploying it would
        # clear the anomaly that started this planning cycle.
        beats_current = (candidate_avg is not None and run_avg.value is not None
                         and candidate_avg < run_avg.value)
        decision = guards.rescore_window(
            has_score=candidate_avg is not None, has_current=run_avg.value is not None,
            score=candidate_avg, current=run_avg.value, threshold=self.entropy_threshold,
            retry_count=replans.count + 1, budget=self.max_replans,
        )

        cur = f"{run_avg.value:.3f}" if run_avg.value is not None else "n/a"
        verdict = {"plan": candidate, "result": result, "counter": replans}
        if decision == events.PLAN_VALIDATED:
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
            corr.emit(self, events.PLAN_VALIDATED, result, evidence=verdict)
            self.service_completed("SV-07")
            return Accepted(candidate, result)
        else:
            result.is_legit = False
            self.write_knowledge(result)
            replans.count += 1
            self.write_knowledge(replans)
            ca = f"{candidate_avg:.3f}" if candidate_avg is not None else "n/a"
            if decision == events.PLAN_REJECTED:
                self.service_started("SV-08")
                self.logger.warning("LEGITIMATE: reject (cand %s >= cur %s and >= "
                                    "threshold %.3f) -> re-plan #%d",
                                    ca, cur, self.entropy_threshold, replans.count)
                corr.emit(self, events.PLAN_REJECTED, result, evidence=verdict)
                self.service_completed("SV-08")
                return Rejected(candidate, result)
            self.service_started("SV-10")
            in_planning = self.read_knowledge(InPlanning)
            in_planning.in_planning = False
            self.write_knowledge(in_planning)
            self.logger.error("LEGITIMATE: reject and max replans (%d) reached -> abort",
                              self.max_replans)
            corr.emit(self, events.ADAPTATION_ABORTED, result, evidence=verdict,
                      reason="replan_budget_exhausted")
            self.service_completed("SV-10")
            return Aborted(BudgetExhausted())
        #<!-- cc_code_legitimizer END--!>
