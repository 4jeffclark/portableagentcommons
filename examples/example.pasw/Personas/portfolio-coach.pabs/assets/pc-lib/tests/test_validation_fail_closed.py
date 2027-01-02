"""Fail-closed validation: 0-row parse, missing canonical positions, $0 MV."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from pc_lib.canonical import (
    ROW_TYPE_POSITION_SUMMARY,
    is_placeholder_bytes,
    read_csv,
    verify_csv_readback,
    verify_text_readback,
    write_csv,
)
from pc_lib.cli import SkillArgs
from pc_lib.etrade_rebuild import parse_portfolio_export, rebuild_canonical
from pc_lib.skills import datastore_ingest, datastore_inventory
from pc_lib.validation import collect_fail_closed_errors, validation_metrics

from synthetic_fixtures import (
    VIEW_SUMMARY_ALL_POSITIONS_CSV,
    VIEW_SUMMARY_EMPTY_HOLDINGS_CSV,
    VIEW_SUMMARY_TWO_LINE_CASH_CSV,
)


def _layout_dirs(root: Path) -> tuple[Path, Path]:
    raw = root / "data" / "raw" / "etrade"
    canon = root / "data" / "canonical"
    (raw / "portfolio_lot_level").mkdir(parents=True, exist_ok=True)
    canon.mkdir(parents=True, exist_ok=True)
    return raw, canon


class CollectFailClosedErrorsTests(unittest.TestCase):
    def test_zero_row_parse(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            raw, canon = _layout_dirs(root)
            errors = collect_fail_closed_errors(
                raw_etrade=raw,
                canonical=canon,
                positions=[],
                manifest_rows=[{"RawStoredPath": "data/raw/etrade/portfolio_lot_level/empty.csv", "RowCount": "0"}],
            )
            self.assertTrue(any("parsed to 0 rows" in e for e in errors))

    def test_missing_positions_when_portfolio_raw_exists(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            raw, canon = _layout_dirs(root)
            (raw / "portfolio_lot_level" / "synth.csv").write_text("x", encoding="utf-8")
            errors = collect_fail_closed_errors(
                raw_etrade=raw,
                canonical=canon,
                positions=[],
                manifest_rows=[],
            )
            self.assertTrue(any("positions_lot_level.csv is missing" in e for e in errors))

    def test_zero_mv_on_nonempty_positions(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            raw, canon = _layout_dirs(root)
            positions = [
                {
                    "RowType": ROW_TYPE_POSITION_SUMMARY,
                    "PositionRaw": "SYNTH1 +10 Shares",
                    "Symbol": "SYNTH1",
                    "MarketValue": "0",
                    "AsOfLocal": "2026-07-01",
                }
            ]
            errors = collect_fail_closed_errors(
                raw_etrade=raw,
                canonical=canon,
                positions=positions,
                manifest_rows=[],
            )
            self.assertTrue(any("MarketValue is 0" in e for e in errors))
            metrics = validation_metrics(errors, 0, 0)
            self.assertEqual(metrics["validationPass"], "False")
            self.assertTrue(metrics["validationErrors"])

    def test_reported_total_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            raw, canon = _layout_dirs(root)
            positions = [
                {
                    "RowType": ROW_TYPE_POSITION_SUMMARY,
                    "PositionRaw": "SYNTH1 +10 Shares",
                    "Symbol": "SYNTH1",
                    "MarketValue": "100.00",
                    "AsOfLocal": "2026-07-01",
                }
            ]
            errors = collect_fail_closed_errors(
                raw_etrade=raw,
                canonical=canon,
                positions=positions,
                manifest_rows=[],
                reported_totals=[("synth.csv", 100.00, 999.00)],
            )
            self.assertTrue(any("does not reconcile" in e for e in errors))

    def test_healthy_positions_pass_closed_checks(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            raw, canon = _layout_dirs(root)
            positions = [
                {
                    "RowType": ROW_TYPE_POSITION_SUMMARY,
                    "PositionRaw": "SYNTH1 +10 Shares",
                    "Symbol": "SYNTH1",
                    "MarketValue": "100.00",
                    "AsOfLocal": "2026-07-01",
                }
            ]
            write_csv(
                canon / "positions_lot_level.csv",
                ["Symbol", "MarketValue", "RowType", "PositionRaw", "AsOfLocal"],
                positions,
            )
            errors = collect_fail_closed_errors(
                raw_etrade=raw,
                canonical=canon,
                positions=positions,
                manifest_rows=[{"RawStoredPath": "data/raw/etrade/portfolio_lot_level/ok.csv", "RowCount": "1"}],
                reported_totals=[("ok.csv", 100.00, 100.00)],
            )
            self.assertEqual(errors, [])
            self.assertEqual(validation_metrics(errors, 0, 0)["validationPass"], "True")


class IngestInventoryFailClosedTests(unittest.TestCase):
    def test_ingest_empty_view_summary_fails_validation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            raw, _canon = _layout_dirs(root)
            (raw / "portfolio_lot_level" / "empty-view-summary.csv").write_text(
                VIEW_SUMMARY_EMPTY_HOLDINGS_CSV, encoding="utf-8"
            )
            ws = root / "workspace"
            ws.mkdir()
            result = datastore_ingest.run(SkillArgs(datastore=root, workspace=ws))
            self.assertEqual(result.metrics["validationPass"], "False")
            self.assertTrue(result.metrics["validationErrors"])

    def test_ingest_valid_view_summary_has_nonzero_mv(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            raw, _canon = _layout_dirs(root)
            (raw / "portfolio_lot_level" / "view-summary.csv").write_text(
                VIEW_SUMMARY_ALL_POSITIONS_CSV, encoding="utf-8"
            )
            ws = root / "workspace"
            ws.mkdir()
            result = datastore_ingest.run(SkillArgs(datastore=root, workspace=ws))
            self.assertGreater(int(result.metrics["positionRowsAfter"]), 0)
            self.assertEqual(result.metrics["localValidationPass"], "True")
            self.assertEqual(result.metrics["persistenceVerified"], "False")
            self.assertEqual(result.metrics["validationPass"], "False")
            self.assertEqual(result.status, "ok", result.messages)
            self.assertTrue(result.metrics.get("personaVersion"))
            self.assertTrue(result.metrics.get("personaCommitSha"))

    def test_inventory_missing_positions_file_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            raw, canon = _layout_dirs(root)
            (raw / "portfolio_lot_level" / "view-summary.csv").write_text(
                VIEW_SUMMARY_ALL_POSITIONS_CSV, encoding="utf-8"
            )
            write_csv(canon / "accounts.csv", ["AccountId"], [])
            write_csv(canon / "orders.csv", ["Symbol"], [])
            write_csv(canon / "account_history.csv", ["AccountId"], [])
            write_csv(canon / "balances.csv", ["AccountId"], [])
            write_csv(canon / "cash.csv", ["AccountId"], [])
            write_csv(
                canon / "ingestion_manifest.csv",
                ["ExportType", "SourceHash", "RawStoredPath", "OriginalFileName", "ExportTitle",
                 "ExportedAtLocal", "ExportedAtTimeZone", "RowCount", "MinDate", "MaxDate", "RebuiltAtLocal"],
                [{
                    "ExportType": "portfolio_lot_level",
                    "SourceHash": "deadbeef",
                    "RawStoredPath": "data/raw/etrade/portfolio_lot_level/view-summary.csv",
                    "OriginalFileName": "view-summary.csv",
                    "ExportTitle": "Account Summary",
                    "ExportedAtLocal": "2026-07-01 10:00:00",
                    "ExportedAtTimeZone": "EST",
                    "RowCount": "3",
                    "MinDate": "2026-07-01",
                    "MaxDate": "2026-07-01",
                    "RebuiltAtLocal": "2026-07-01 10:00:00",
                }],
            )
            ws = root / "workspace"
            ws.mkdir()
            result = datastore_inventory.run(SkillArgs(datastore=root, workspace=ws))
            self.assertEqual(result.metrics["validationPass"], "False")
            self.assertIn("positions_lot_level.csv is missing", result.metrics["validationErrors"])

    def test_rebuild_view_summary_populates_accounts_cash_positions(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            raw, _canon = _layout_dirs(root)
            (raw / "portfolio_lot_level" / "view-summary.csv").write_text(
                VIEW_SUMMARY_ALL_POSITIONS_CSV, encoding="utf-8"
            )
            from pc_lib.canonical import resolve_layout

            layout = resolve_layout(root)
            stats = rebuild_canonical(root, layout)
            self.assertGreater(stats["positionRows"], 0)
            self.assertGreater(stats["accountRows"], 0)
            parsed = parse_portfolio_export(
                raw / "portfolio_lot_level" / "view-summary.csv", "h", "p"
            )
            self.assertEqual(parsed["reportedTotalMarketValue"], 15000.00)

    def test_inventory_empty_cash_fails_when_raw_has_cash(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            raw, canon = _layout_dirs(root)
            (raw / "portfolio_lot_level" / "view-summary.csv").write_text(
                VIEW_SUMMARY_TWO_LINE_CASH_CSV, encoding="utf-8"
            )
            write_csv(
                canon / "positions_lot_level.csv",
                ["Symbol", "MarketValue", "RowType", "PositionRaw", "AsOfLocal", "RawStoredPath"],
                [
                    {
                        "Symbol": "SYNTH1",
                        "MarketValue": "5000.00",
                        "RowType": ROW_TYPE_POSITION_SUMMARY,
                        "PositionRaw": "SYNTH1 +50 Shares",
                        "AsOfLocal": "2026-07-01",
                        "RawStoredPath": "data/raw/etrade/portfolio_lot_level/view-summary.csv",
                    }
                ],
            )
            write_csv(canon / "accounts.csv", ["AccountId"], [])
            write_csv(canon / "orders.csv", ["Symbol"], [])
            write_csv(canon / "account_history.csv", ["AccountId"], [])
            write_csv(canon / "balances.csv", ["AccountId"], [])
            write_csv(canon / "cash.csv", ["AccountId", "CashConcept", "Amount"], [])
            write_csv(
                canon / "ingestion_manifest.csv",
                ["ExportType", "SourceHash", "RawStoredPath", "OriginalFileName", "ExportTitle",
                 "ExportedAtLocal", "ExportedAtTimeZone", "RowCount", "MinDate", "MaxDate", "RebuiltAtLocal"],
                [{
                    "ExportType": "portfolio_lot_level",
                    "SourceHash": "deadbeef",
                    "RawStoredPath": "data/raw/etrade/portfolio_lot_level/view-summary.csv",
                    "OriginalFileName": "view-summary.csv",
                    "ExportTitle": "Account Summary",
                    "ExportedAtLocal": "2026-07-01 10:00:00",
                    "ExportedAtTimeZone": "EST",
                    "RowCount": "3",
                    "MinDate": "2026-07-01",
                    "MaxDate": "2026-07-01",
                    "RebuiltAtLocal": "2026-07-01 10:00:00",
                }],
            )
            ws = root / "workspace"
            ws.mkdir()
            result = datastore_inventory.run(SkillArgs(datastore=root, workspace=ws))
            self.assertEqual(result.metrics["validationPass"], "False")
            self.assertIn("PortfolioCashOnDeposit", result.metrics["validationErrors"])

    def test_ingest_two_line_cash_recon_and_labels(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            raw, canon = _layout_dirs(root)
            (raw / "portfolio_lot_level" / "view-summary.csv").write_text(
                VIEW_SUMMARY_TWO_LINE_CASH_CSV, encoding="utf-8"
            )
            ws = root / "workspace"
            ws.mkdir()
            result = datastore_ingest.run(SkillArgs(datastore=root, workspace=ws))
            self.assertEqual(result.metrics["localValidationPass"], "True", result.metrics.get("validationErrors"))
            self.assertEqual(result.metrics["persistenceVerified"], "False")
            self.assertEqual(result.metrics["validationPass"], "False")
            self.assertEqual(result.status, "ok", result.messages)
            cash_rows = read_csv(canon / "cash.csv")
            self.assertTrue(any(r["CashConcept"] == "PortfolioCashOnDeposit" for r in cash_rows))
            self.assertTrue(all(r["MaskedAccount"] == "x9001" for r in cash_rows))
            self.assertTrue(all(r["AccountId"] == "MASKED_X9001" for r in cash_rows))
            pos_rows = read_csv(canon / "positions_lot_level.csv")
            lots = [r for r in pos_rows if r.get("DateAcquired")]
            self.assertTrue(lots)
            for row in lots:
                self.assertRegex(row["DateAcquired"], r"^\d{4}-\d{2}-\d{2}$")
            self.assertTrue(all(r["AccountId"] == "MASKED_X9001" for r in pos_rows))
            self.assertTrue(all(r["MaskedAccount"] == "x9001" for r in pos_rows))


class CashExpectedAndPersistTests(unittest.TestCase):
    def test_fail_closed_when_cash_expected_but_missing_deposits(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            raw, canon = _layout_dirs(root)
            (raw / "portfolio_lot_level" / "synth.csv").write_text(
                "CASH\nTOTAL,100\n", encoding="utf-8"
            )
            write_csv(
                canon / "positions_lot_level.csv",
                ["Symbol", "MarketValue", "RowType", "PositionRaw"],
                [
                    {
                        "Symbol": "SYNTH1",
                        "MarketValue": "100.00",
                        "RowType": ROW_TYPE_POSITION_SUMMARY,
                        "PositionRaw": "SYNTH1 +1 Shares",
                    }
                ],
            )
            write_csv(canon / "cash.csv", ["CashConcept", "Amount"], [])
            errors = collect_fail_closed_errors(
                raw_etrade=raw,
                canonical=canon,
                positions=[
                    {
                        "Symbol": "SYNTH1",
                        "MarketValue": "100.00",
                        "RowType": ROW_TYPE_POSITION_SUMMARY,
                        "PositionRaw": "SYNTH1 +1 Shares",
                    }
                ],
                manifest_rows=[],
                cash_rows=[],
            )
            self.assertTrue(any("PortfolioCashOnDeposit" in e for e in errors))

    def test_placeholder_csv_and_report_fail_readback(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            stub = root / "cash.csv"
            stub.write_bytes(b"placeholder")
            self.assertEqual(len(stub.read_bytes()), 11)
            self.assertTrue(is_placeholder_bytes(stub.read_bytes()))
            errors = verify_csv_readback(stub, ["CashConcept", "Amount"], 1)
            self.assertTrue(any("placeholder-only" in e for e in errors))
            report = root / "DatastoreIngest.md"
            report.write_bytes(b"placeholder")
            report_errors = verify_text_readback(report)
            self.assertTrue(any("placeholder-only" in e for e in report_errors))

    def test_good_csv_readback_checks_headers_rows_and_hash(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            path = write_csv(
                Path(td) / "cash.csv",
                ["CashConcept", "Amount"],
                [{"CashConcept": "PortfolioCashOnDeposit", "Amount": "2500.00"}],
            )
            self.assertEqual(verify_csv_readback(path, ["CashConcept", "Amount"], 1), [])
            self.assertNotIn(b"\r\n", path.read_bytes())

    def test_zero_byte_destination_fails_readback(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "account_history.csv"
            path.write_bytes(b"")
            errors = verify_csv_readback(path, ["AccountId"], 0)
            self.assertTrue(any("0 bytes" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
