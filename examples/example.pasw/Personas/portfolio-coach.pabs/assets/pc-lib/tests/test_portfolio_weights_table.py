"""portfolio_weights_table fail-closed behavior on empty upstream input."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from pc_lib.canonical import write_csv
from pc_lib.cli import SkillArgs
from pc_lib.skills import portfolio_weights_table


class EmptyWeightsInputTests(unittest.TestCase):
    def test_empty_symbol_weights_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            datastore = root / "datastore"
            workspace = root / "workspace"
            datastore.mkdir()
            workspace.mkdir()
            weights_src = workspace / "period-weight-reconstruction"
            weights_src.mkdir()
            write_csv(
                weights_src / "SymbolWeights.csv",
                ["Symbol", "PeriodStartMV", "PeriodEndMV"],
                [],
            )
            (workspace / "theme-map-confirmation").mkdir()
            write_csv(
                workspace / "theme-map-confirmation" / "ThemeMap.csv",
                ["Symbol", "ThemeId"],
                [],
            )
            result = portfolio_weights_table.run(
                SkillArgs(datastore=datastore, workspace=workspace, rollup_lens="theme")
            )
            self.assertEqual(result.status, "error")
            self.assertFalse(result.metrics["validationPass"])
            self.assertTrue(result.metrics["emptyInput"])
            self.assertTrue(any("empty" in m.lower() for m in result.messages))

    def test_nonzero_weights_pass(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            datastore = root / "datastore"
            workspace = root / "workspace"
            datastore.mkdir()
            workspace.mkdir()
            weights_src = workspace / "period-weight-reconstruction"
            weights_src.mkdir()
            write_csv(
                weights_src / "SymbolWeights.csv",
                ["Symbol", "PeriodStartMV", "PeriodEndMV"],
                [{"Symbol": "SYNTH1", "PeriodStartMV": "1000", "PeriodEndMV": "1100"}],
            )
            (workspace / "theme-map-confirmation").mkdir()
            write_csv(
                workspace / "theme-map-confirmation" / "ThemeMap.csv",
                ["Symbol", "ThemeId"],
                [{"Symbol": "SYNTH1", "ThemeId": "demo-theme"}],
            )
            result = portfolio_weights_table.run(
                SkillArgs(datastore=datastore, workspace=workspace, rollup_lens="theme")
            )
            self.assertTrue(result.metrics["validationPass"])
            self.assertFalse(result.metrics["emptyInput"])


if __name__ == "__main__":
    unittest.main()
