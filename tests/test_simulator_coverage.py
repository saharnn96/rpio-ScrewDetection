"""Exercise the packaged nodes against every modelled transition."""
import json
import sys

from docs.tools.simulator_coverage import main
from docs.tools.trace_journal import AADL


def test_simulator_covers_all_modelled_transitions(tmp_path, monkeypatch):
    output = tmp_path / "trial"
    monkeypatch.setattr(sys, "argv", ["simulator_coverage", str(output)])
    main()
    coverage = json.loads((output / "coverage.json").read_text())
    expected = {
        transition
        for trace in AADL.glob("*.trace.json")
        for transition in json.loads(trace.read_text(encoding="utf-8"))["elements"]
    }
    assert expected and coverage.keys() == expected
    assert all(count > 0 for count in coverage.values())
