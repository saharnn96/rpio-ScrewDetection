from managing_system.bindings.analysis import Analysis
from managing_system.bindings.execute import Execute
from managing_system.bindings.legitimate import Legitimate
from managing_system.bindings.plan import Plan


def test_anomaly_requires_a_full_window_above_threshold():
    observations = dict(adaptive=True, has_entropy=True, samples=10, window_size=10,
                        average=0.36, threshold=0.35, planning=False)
    assert Analysis.evaluate_window(**observations) == "anomaly_detected"
    for change in (dict(average=0.35), dict(samples=9), dict(planning=True),
                   dict(adaptive=False), dict(has_entropy=False)):
        assert Analysis.evaluate_window(**(observations | change)) == "cycle_completed"


def test_candidate_and_retry_boundaries():
    assert Plan.select_candidate(candidates=0) == "adaptation_aborted"
    assert Plan.select_candidate(candidates=1) == "plan_generated"
    verdict = dict(has_score=True, has_current=True, score=0.35, current=0.35,
                   threshold=0.35, retry_count=3, budget=3)
    assert Legitimate.rescore_window(**verdict) == "plan_rejected"
    assert Legitimate.rescore_window(**(verdict | dict(retry_count=4))) == "adaptation_aborted"
    assert Legitimate.rescore_window(**(verdict | dict(score=0.34))) == "plan_validated"
    assert Legitimate.rescore_window(**(verdict | dict(current=0.36))) == "plan_validated"
    assert Legitimate.rescore_window(**(verdict | dict(has_score=False, score=None))) == "plan_rejected"


def test_only_fresh_authorized_candidates_can_swap():
    attempt = dict(authorized=True, has_candidate=True, acknowledged=False)
    assert Execute.check_authorization(**attempt) == "SwapModel"
    for change in (dict(authorized=False), dict(has_candidate=False), dict(acknowledged=True)):
        assert Execute.check_authorization(**(attempt | change)) == "Idle"
