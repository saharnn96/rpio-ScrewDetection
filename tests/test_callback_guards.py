import json
from pathlib import Path

from maplek.bindings import guards


def test_anomaly_requires_a_full_window_above_threshold():
    observations = dict(adaptive=True, has_entropy=True, samples=10, window_size=10,
                        average=0.36, threshold=0.35, planning=False)
    assert guards.evaluate_window(**observations) == "anomaly_detected"
    for change in (dict(average=0.35), dict(samples=9), dict(planning=True),
                   dict(adaptive=False), dict(has_entropy=False)):
        assert guards.evaluate_window(**(observations | change)) == "cycle_completed"


def test_candidate_and_retry_boundaries():
    assert guards.select_candidate(candidates=0) == "adaptation_aborted"
    assert guards.select_candidate(candidates=1) == "plan_generated"
    verdict = dict(has_score=True, has_current=True, score=0.35, current=0.35,
                   threshold=0.35, retry_count=3, budget=3)
    assert guards.rescore_window(**verdict) == "plan_rejected"
    assert guards.rescore_window(**(verdict | dict(retry_count=4))) == "adaptation_aborted"
    assert guards.rescore_window(**(verdict | dict(score=0.34))) == "plan_validated"
    assert guards.rescore_window(**(verdict | dict(current=0.36))) == "plan_validated"
    assert guards.rescore_window(**(verdict | dict(has_score=False, score=None))) == "plan_rejected"


def test_only_fresh_authorized_candidates_can_swap():
    trace = Path(__file__).resolve().parents[1] / "models/aadl/Adaptation_Execute.trace.json"
    fallback = json.loads(trace.read_text())["elements"]["Adaptation_Execute.impl.t1"]
    assert fallback["decision"] == guards.check_authorization.__name__
    assert fallback["guard"] == "else" and fallback["to"] == "Idle" and "publications" not in fallback
    attempt = dict(authorized=True, has_candidate=True, acknowledged=False)
    assert guards.check_authorization(**attempt) == "SwapModel"
    for change in (dict(authorized=False), dict(has_candidate=False), dict(acknowledged=True)):
        assert guards.check_authorization(**(attempt | change)) == fallback["to"]
