"""Fail-closed composition pipeline and ordered runner (synthetic data only)."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from pc_lib.canonical import (
    POSITION_LOT_LEVEL_FIELDS,
    ROW_TYPE_POSITION_SUMMARY,
    write_csv,
)
from pc_lib.cli import SkillArgs
from pc_lib.composition_runner import run_composition_pipeline
from pc_lib.reference_data import ReferenceDataError, equity_gics_seed, etf_catalog
from pc_lib.skills import portfolio_weights_table, theme_map_inference


def _args(root: Path, **kwargs) -> SkillArgs:
    datastore = root / "datastore"
    workspace = root / "workspace"
    datastore.mkdir(parents=True, exist_ok=True)
    workspace.mkdir(parents=True, exist_ok=True)
    (datastore / "data" / "canonical").mkdir(parents=True, exist_ok=True)
    return SkillArgs(datastore=datastore, workspace=workspace, **kwargs)


def _write_positions(datastore: Path, rows: list[dict[str, str]]) -> None:
    canon = datastore / "data" / "canonical"
    canon.mkdir(parents=True, exist_ok=True)
    filled = []
    for row in rows:
        base = {k: "" for k in POSITION_LOT_LEVEL_FIELDS}
        base.update(row)
        filled.append(base)
    write_csv(canon / "positions_lot_level.csv", POSITION_LOT_LEVEL_FIELDS, filled)
    write_csv(canon / "orders.csv", ["Symbol"], [])


class ThemeMapInferenceFailClosedTests(unittest.TestCase):
    def test_missing_holdings_map_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            args = _args(Path(td))
            result = theme_map_inference.run(args)
            self.assertEqual(result.status, "error")
            self.assertTrue(any("HoldingsMap.csv is missing" in m for m in result.messages))

    def test_empty_holdings_map_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            args = _args(Path(td))
            confirm = args.workspace / "holdings-map-confirmation"
            confirm.mkdir()
            write_csv(confirm / "HoldingsMap.csv", ["Symbol", "GICSSector"], [])
            result = theme_map_inference.run(args)
            self.assertEqual(result.status, "error")
            self.assertTrue(any("HoldingsMap.csv is empty" in m for m in result.messages))


class PortfolioWeightsFailClosedTests(unittest.TestCase):
    def test_missing_theme_map_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            args = _args(Path(td), rollup_lens="theme")
            weights_src = args.workspace / "period-weight-reconstruction"
            weights_src.mkdir()
            write_csv(
                weights_src / "SymbolWeights.csv",
                ["Symbol", "PeriodStartMV", "PeriodEndMV"],
                [{"Symbol": "SYNTH1", "PeriodStartMV": "1000", "PeriodEndMV": "1100"}],
            )
            result = portfolio_weights_table.run(args)
            self.assertEqual(result.status, "error")
            self.assertFalse(result.metrics["validationPass"])
            self.assertTrue(result.metrics["mapMissing"])
            self.assertTrue(any("ThemeMap.csv is missing" in m for m in result.messages))

    def test_empty_theme_map_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            args = _args(Path(td), rollup_lens="theme")
            weights_src = args.workspace / "period-weight-reconstruction"
            weights_src.mkdir()
            write_csv(
                weights_src / "SymbolWeights.csv",
                ["Symbol", "PeriodStartMV", "PeriodEndMV"],
                [{"Symbol": "SYNTH1", "PeriodStartMV": "1000", "PeriodEndMV": "1100"}],
            )
            tdir = args.workspace / "theme-map-confirmation"
            tdir.mkdir()
            write_csv(tdir / "ThemeMap.csv", ["Symbol", "ThemeId"], [])
            result = portfolio_weights_table.run(args)
            self.assertEqual(result.status, "error")
            self.assertTrue(result.metrics["mapEmpty"])
            self.assertTrue(any("ThemeMap.csv is empty" in m for m in result.messages))

    def test_unmapped_held_symbol_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            args = _args(Path(td), rollup_lens="theme")
            weights_src = args.workspace / "period-weight-reconstruction"
            weights_src.mkdir()
            write_csv(
                weights_src / "SymbolWeights.csv",
                ["Symbol", "PeriodStartMV", "PeriodEndMV"],
                [
                    {"Symbol": "SYNTH1", "PeriodStartMV": "1000", "PeriodEndMV": "1100"},
                    {"Symbol": "SYNTH2", "PeriodStartMV": "500", "PeriodEndMV": "500"},
                ],
            )
            tdir = args.workspace / "theme-map-confirmation"
            tdir.mkdir()
            write_csv(
                tdir / "ThemeMap.csv",
                ["Symbol", "ThemeId"],
                [{"Symbol": "SYNTH1", "ThemeId": "THEME_TECH_AI"}],
            )
            result = portfolio_weights_table.run(args)
            self.assertEqual(result.status, "error")
            self.assertTrue(any("SYNTH2" in m for m in result.messages))


class ReferenceCatalogFailClosedTests(unittest.TestCase):
    def test_missing_reference_catalog_fails_closed(self) -> None:
        etf_catalog.cache_clear()
        equity_gics_seed.cache_clear()
        try:
            with tempfile.TemporaryDirectory() as td:
                with patch("pc_lib.reference_data.assets_dir", return_value=Path(td)):
                    with self.assertRaises(ReferenceDataError):
                        etf_catalog()
                    with self.assertRaises(ReferenceDataError):
                        equity_gics_seed()
        finally:
            etf_catalog.cache_clear()
            equity_gics_seed.cache_clear()


class OrderedCompositionRunnerTests(unittest.TestCase):
    def test_runner_succeeds_on_synthetic_positions(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            args = _args(
                root,
                period_start="20260701",
                period_end="20260701",
                rollup_lens="theme",
            )
            _write_positions(
                args.datastore,
                [
                    {
                        "AsOfLocal": "2026-07-01",
                        "Symbol": "MSFT",
                        "RowType": ROW_TYPE_POSITION_SUMMARY,
                        "PositionRaw": "MSFT +10 Shares",
                        "MarketValue": "10000.00",
                    },
                    {
                        "AsOfLocal": "2026-07-01",
                        "Symbol": "VGSH",
                        "RowType": ROW_TYPE_POSITION_SUMMARY,
                        "PositionRaw": "VGSH +100 Shares",
                        "MarketValue": "8000.00",
                    },
                ],
            )
            result = run_composition_pipeline(args, auto_confirm=True)
            self.assertEqual(result.status, "ok", result.messages)
            self.assertTrue(result.metrics.get("themeMapNonEmpty"))
            self.assertTrue(result.metrics.get("weightsTableNonEmpty"))
            theme_map = (args.workspace / "theme-map-confirmation" / "ThemeMap.csv").read_text(
                encoding="utf-8"
            )
            self.assertIn("MSFT", theme_map)
            self.assertIn("VGSH", theme_map)
            weights = (args.workspace / "portfolio-weights-table" / "ThemeExposure.csv").read_text(
                encoding="utf-8"
            )
            self.assertTrue(weights.strip())
            self.assertNotIn("\r\n", weights)
            self.assertGreater(len(weights.splitlines()), 1)


if __name__ == "__main__":
    unittest.main()
