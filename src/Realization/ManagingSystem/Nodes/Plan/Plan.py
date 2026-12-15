"""Handwritten Plan callback for the screw-detection MAPLE-K loop."""
from uuid import uuid4

from rpio_observation.outcomes import Generated, NoPlan
from rpclpy.node import Node
from rpclpy.utils import timeit_callback

from Realization.ManagingSystem import correlation as corr
from Realization.ManagingSystem.Bindings import events, guards, services
from Realization.ManagingSystem.Messages.messages import ActiveModel, CandidateModel, InPlanning, ReplanningCounter
from Realization.ManagingSystem.policy import DEFAULT_ADAPTATION
from Realization.ManagingSystem.runtime import ServiceClient, safe_callback


class Plan(Node):
    """PLAN: propose a different model / light configuration."""

    entropy_threshold = DEFAULT_ADAPTATION["entropy_threshold"]
    candidate_model_id = DEFAULT_ADAPTATION["candidate_model_id"]

    def __init__(self, config=None, verbose=True, **options):
        #<!-- cc_init START--!>
        super().__init__(config=config, verbose=verbose, **options)
        self.services = ServiceClient(self)
        self._name = "Plan"
        self.logger.info("Plan instantiated")
        #<!-- cc_init END--!>

    @timeit_callback
    @safe_callback
    def planner(self, msg):
        #<!-- cc_code_planner START--!>
        self.service_started("SV-05")
        active = self.read_knowledge(ActiveModel)
        replans = self.read_knowledge(ReplanningCounter)

        planning = self.read_knowledge(InPlanning)
        allowed = self.services.call(services.ADAPTIVE_MODEL_IDS)
        alternatives = [mid for mid in allowed if mid != active.model_id]
        if guards.select_candidate(candidates=len(alternatives)) == events.ADAPTATION_ABORTED:
            self.service_completed("SV-05", outcome="NotDelivered")
            self.service_started("SV-10")
            planning.in_planning = False
            self.write_knowledge(planning)
            corr.emit(self, events.ADAPTATION_ABORTED, planning, evidence={"counter": replans},
                      reason="no_distinct_candidate")
            self.service_completed("SV-10")
            return NoPlan()
        candidate = corr.stamp(CandidateModel(), corr.caused_by(msg, planning),
                               attempt_id=uuid4().hex)
        candidate.model_id = (self.candidate_model_id
                              if self.candidate_model_id in alternatives
                              else alternatives[0])
        candidate.reason = (f"running_avg entropy exceeded {self.entropy_threshold}; "
                            f"swap from model {active.model_id} "
                            f"(replan #{replans.count})")
        self.write_knowledge(candidate)

        self.logger.info("PLAN: proposing candidate model %s (%s)",
                         candidate.model_id, candidate.reason)
        corr.emit(self, events.PLAN_GENERATED, candidate,
                  evidence={"plan": candidate, "active": active})
        self.service_completed("SV-05")
        return Generated(candidate)
        #<!-- cc_code_planner END--!>
