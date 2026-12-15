import sys
from functools import partial

import pytest

from docs.tools.export import export_rpio
from maplek import nodes
from screw_app.config import load_config
from docs.tools import simulator_coverage as coverage


def test_rpio_export(tmp_path, monkeypatch):
    output = tmp_path / "rpio"
    export_rpio(output)
    with pytest.raises(FileExistsError):
        export_rpio(output)
    monkeypatch.syspath_prepend(str(output))
    from Resources import main
    assert main.deployment() == load_config()
    monkeypatch.setattr(nodes, "build_nodes", partial(nodes.build_nodes, role_builder=main.build_roles))
    monkeypatch.setattr(coverage, "load_config", main.deployment)
    monkeypatch.setattr(coverage.simulation, "load_config", main.deployment)
    monkeypatch.setattr(sys, "argv", ["simulator_coverage", str(tmp_path / "trial")])
    coverage.main()
