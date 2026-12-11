"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from functools import partialmethod

from maplek.correlation import emit
from maplek.runtime import MapleNode


class Execute(MapleNode):
    def register_callbacks(self):
        self.register_event_callback(event_key="plan_validated", callback=self.executer)

    plan_executed = partialmethod(emit, "plan_executed")

    request_swap_model = partialmethod(MapleNode.call_service, "swap_model")
    request_log_knowledge = partialmethod(MapleNode.call_service, "log_knowledge")

    @staticmethod
    def check_authorization(*, authorized, has_candidate, acknowledged):
        if authorized and has_candidate and (not acknowledged):
            return 'SwapModel'
        return 'Idle'
