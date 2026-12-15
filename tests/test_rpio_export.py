import sys
from functools import partial
from pathlib import Path
from unittest.mock import patch

import pytest

from docs.tools.export import export_rpio
from Realization.ManagingSystem import startup as nodes
from Resources.config import load_config
from docs.tools import simulator_coverage as coverage


def test_rpio_export(tmp_path, monkeypatch):
    output = tmp_path / "rpio"
    export_rpio(output)
    with pytest.raises(FileExistsError):
        export_rpio(output)
    expected = load_config()
    monkeypatch.syspath_prepend(str(output))
    with patch.dict(sys.modules):
        for name in tuple(sys.modules):
            if name.split(".")[0] in {"Realization", "Resources"}:
                del sys.modules[name]
        from Resources import main
        assert Path(main.Monitor.__init__.__code__.co_filename).is_relative_to(output)
        assert main.deployment() == expected
    monkeypatch.setattr(nodes, "build_nodes", partial(nodes.build_nodes, role_builder=main.build_roles))
    monkeypatch.setattr(coverage, "load_config", main.deployment)
    monkeypatch.setattr(coverage.simulation, "load_config", main.deployment)
    monkeypatch.setattr(sys, "argv", ["simulator_coverage", str(tmp_path / "trial")])
    coverage.main()
