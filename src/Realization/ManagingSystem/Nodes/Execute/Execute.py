"""Handwritten Execute callback for the screw-detection MAPLE-K loop."""
import time

from rpio_observation.outcomes import Aborted, Applied, NotApplied
from rpclpy.node import Node
from rpclpy.utils import timeit_callback

from Realization.ManagingSystem import correlation as corr
from Realization.ManagingSystem.Bindings import events, guards, services
from Realization.ManagingSystem.Messages.messages import (
    ActionCommand, ActiveModel, CandidateModel, Detections, EntropyHistory, FrameRef,
    InPlanning, LegitResult, RunningAvgEntropy,
)
from Realization.ManagingSystem.runtime import ServiceClient, safe_callback


class Execute(Node):
    """EXECUTE: commit the validated model swap and log the cycle."""

    def __init__(self, config=None, verbose=True, **options):
        #<!-- cc_init START--!>
        super().__init__(config=config, verbose=verbose, **options)
        self.services = ServiceClient(self)
        self._name = "Execute"
        self.logger.info("Execute instantiated")
        #<!-- cc_init END--!>

    @timeit_callback
    @safe_callback
    def executer(self, msg):
        #<!-- cc_code_executer START--!>
        result = self.read_knowledge(LegitResult)
        authorized = bool(result and result.is_legit)
        candidate = self.read_knowledge(CandidateModel) if authorized else None
        previous = self.read_knowledge(ActionCommand) if candidate is not None else None
        acknowledged = bool(previous and result.attempt_id
                            and previous.attempt_id == result.attempt_id
                            and previous.effect_acknowledged)
        if guards.check_authorization(authorized=authorized, has_candidate=candidate is not None,
                                      acknowledged=acknowledged) == "Idle":
            if not authorized:
                return Aborted("invalid authorization")
            if candidate is None:
                return Aborted("missing candidate")
            return NotApplied(candidate, "duplicate acknowledged attempt")

        # Apply the swap through the managed system's effector.
        self.service_started("SV-09")
        effect_model_id = self.services.call(services.SWAP_MODEL, result.candidate_model_id)
        active = corr.stamp(ActiveModel(), result)
        active.model_id = result.candidate_model_id
        self.write_knowledge(active)

        cmd = corr.stamp(ActionCommand(), corr.caused_by(msg, result))
        cmd.command = services.SWAP_MODEL
        cmd.model_id = result.candidate_model_id
        cmd.timestamp = time.strftime("%Y%m%d_%H%M%S")
        cmd.effect_model_id = effect_model_id
        cmd.effect_acknowledged = cmd.effect_model_id == cmd.model_id
        self.write_knowledge(cmd)
        self.service_completed("SV-09")

        # Commit deployed state and close the episode (terminal provider).
        self.service_started("SV-10")
        # Reset the entropy window so the new model gets a clean judgment.
        self.write_knowledge(corr.stamp(EntropyHistory(), result))
        self.write_knowledge(corr.stamp(RunningAvgEntropy(), result))

        in_planning = corr.stamp(InPlanning(), result)
        in_planning.in_planning = False
        self.write_knowledge(in_planning)

        # KNOWLEDGE write-back.
        frame_ref = self.read_knowledge(FrameRef)
        dets = self.read_knowledge(Detections)
        self.services.call(services.LOG_KNOWLEDGE, cmd.timestamp,
                           {"brightness": getattr(frame_ref, "brightness", 0)},
                           dets.items if dets else [])

        self.logger.info("EXECUTE: swapped to model %s and reset entropy window",
                         result.candidate_model_id)
        corr.emit(self, events.PLAN_EXECUTED, cmd, model_id=cmd.effect_model_id,
                  evidence={"plan": candidate, "command": cmd, "active": active})
        self.service_completed("SV-10")
        return Applied(candidate, cmd)
        #<!-- cc_code_executer END--!>
