"""Generated from the screw-detection AADL bundle by docs/tools/check_robochart.py."""
from functools import partialmethod

from managing_system.correlation import emit
from managing_system.runtime import MapleNode


class Execute(MapleNode):
    def register_callbacks(self):
        self.register_event_callback(event_key="plan_validated", callback=self.executer)

    plan_executed = partialmethod(emit, "plan_executed")

    @staticmethod
    def check_authorization(*, authorized, has_candidate, acknowledged):
        if authorized and has_candidate and (not acknowledged):
            return 'SwapModel'
        return 'Idle'
