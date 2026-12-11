"""Plan callback for the screw-detection MAPLE-K loop."""
from functools import partialmethod
from rpclpy.utils import timeit_callback
from maplek.messages import ActiveModel, CandidateModel, InPlanning, ReplanningCounter
from maplek import correlation as corr
from rpio_observation.outcomes import Generated, NoPlan
from rpclpy.node import Node
from maplek.runtime import ServiceClient, register_callbacks, safe_callback
from maplek.bindings import plan as ports
from maplek.policy import DEFAULT_ADAPTATION


class Plan(Node):
    """PLAN: propose a different model / light configuration."""

    register_callbacks = partialmethod(register_callbacks, ports.CALLBACKS)

    entropy_threshold = DEFAULT_ADAPTATION["entropy_threshold"]
    candidate_model_id = DEFAULT_ADAPTATION["candidate_model_id"]

    def __init__(self, config=None, verbose=True, **options):
        super().__init__(config=config, verbose=verbose, **options)
        self.services = ServiceClient(self)
        self._name = "Plan"
        self.logger.info("Plan instantiated")

    @timeit_callback
    @safe_callback
    def planner(self, msg):
        self.service_started("SV-05")
        active = self.read_knowledge(ActiveModel)
        replans = self.read_knowledge(ReplanningCounter)

        planning = self.read_knowledge(InPlanning)
        allowed = self.services.call(ports.ADAPTIVE_MODEL_IDS)
        alternatives = [mid for mid in allowed if mid != active.model_id]
        if ports.select_candidate(candidates=len(alternatives)) == "adaptation_aborted":
            self.service_completed("SV-05", outcome="NotDelivered")
            self.service_started("SV-10")
            planning.in_planning = False
            self.write_knowledge(planning)
            corr.emit(self, ports.ADAPTATION_ABORTED, planning, evidence={"counter": replans},
                      reason="no_distinct_candidate")
            self.service_completed("SV-10")
            return NoPlan()
        candidate = corr.stamp(CandidateModel(), corr.caused_by(msg, planning),
                               attempt_id=corr.uuid.uuid4().hex)
        candidate.model_id = (self.candidate_model_id
                              if self.candidate_model_id in alternatives
                              else alternatives[0])
        candidate.reason = (f"running_avg entropy exceeded {self.entropy_threshold}; "
                            f"swap from model {active.model_id} "
                            f"(replan #{replans.count})")
        self.write_knowledge(candidate)

        self.logger.info("PLAN: proposing candidate model %s (%s)",
                         candidate.model_id, candidate.reason)
        corr.emit(self, ports.PLAN_GENERATED, candidate,
                  evidence={"plan": candidate, "active": active})
        self.service_completed("SV-05")
        return Generated(candidate)
