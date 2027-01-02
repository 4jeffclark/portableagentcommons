"""Synthetic View Summary - All Positions parser and MV aggregation tests."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from pc_lib.analytics import (
    _parse_asof,
    positions_at_snapshot,
    symbol_market_values,
    total_market_value,
)
from pc_lib.canonical import (
    ROW_TYPE_LOT_DETAIL,
    ROW_TYPE_POSITION_SUMMARY,
    iso_date_acquired,
    is_position_summary_row,
)
from pc_lib.etrade_ingest import classify_raw_subfolder, masked_account_from_label
from pc_lib.etrade_rebuild import parse_portfolio_export
from pc_lib.validation import market_value_reconciles, portfolio_cash_on_deposit

from synthetic_fixtures import (
    EXPECTED_CASH_DEPOSIT,
    EXPECTED_NAV,
    EXPECTED_SYMBOL_MV,
    EXPECTED_TOTAL_MV,
    LEGACY_LOT_LEVEL_CSV,
    VIEW_SUMMARY_ALL_POSITIONS_CSV,
    VIEW_SUMMARY_TWO_LINE_CASH_CSV,
)


def _write(tmp: Path, name: str, text: str) -> Path:
    path = tmp / name
    path.write_text(text, encoding="utf-8")
    return path


class ViewSummaryParseTests(unittest.TestCase):
    def setUp(self) -> None:
        self._ctx = tempfile.TemporaryDirectory()
        self.tmp = Path(self._ctx.name)
        self.path = _write(self.tmp, "view-summary-all-positions.csv", VIEW_SUMMARY_ALL_POSITIONS_CSV)
        self.parsed = parse_portfolio_export(self.path, "abc123", "data/raw/etrade/portfolio_lot_level/view-summary-all-positions.csv")

    def tearDown(self) -> None:
        self._ctx.cleanup()

    def test_classify_filename_and_content(self) -> None:
        self.assertEqual(classify_raw_subfolder(self.path), "portfolio_lot_level")
        renamed = _write(self.tmp, "AccountSummary.csv", VIEW_SUMMARY_ALL_POSITIONS_CSV)
        self.assertEqual(classify_raw_subfolder(renamed), "portfolio_lot_level")

    def test_footer_asof_and_account_id_fallback(self) -> None:
        self.assertTrue(self.parsed["asOfLocal"].startswith("2026-07-01"))
        accounts = self.parsed["accounts"]
        self.assertEqual(len(accounts), 1)
        self.assertEqual(accounts[0]["MaskedAccount"], "x9001")
        self.assertEqual(accounts[0]["AccountId"], "MASKED_X9001")
        self.assertTrue(accounts[0]["AccountId"])
        cash = self.parsed["cash"]
        self.assertTrue(cash)
        for row in cash:
            self.assertEqual(row["AccountId"], "MASKED_X9001")
            self.assertTrue(row["AccountId"])

    def test_parent_and_lot_row_types(self) -> None:
        positions = self.parsed["positions"]
        summaries = [r for r in positions if r["RowType"] == ROW_TYPE_POSITION_SUMMARY]
        lots = [r for r in positions if r["RowType"] == ROW_TYPE_LOT_DETAIL]
        self.assertEqual({r["Symbol"] for r in summaries}, {"SYNTH1", "SYNTH2", "DEMOETF"})
        self.assertGreaterEqual(len(lots), 3)
        for row in summaries:
            self.assertTrue(is_position_summary_row(row))
            self.assertIn("Share", row["PositionRaw"])
        for row in lots:
            self.assertFalse(is_position_summary_row(row))
            self.assertIn(row["Symbol"], {"SYNTH1", "SYNTH2", "DEMOETF"})

    def test_symbol_market_values_once_per_symbol_nonzero(self) -> None:
        mv = symbol_market_values(self.parsed["positions"])
        self.assertEqual(mv, EXPECTED_SYMBOL_MV)
        self.assertEqual(total_market_value(self.parsed["positions"]), EXPECTED_TOTAL_MV)
        self.assertEqual(self.parsed["reportedTotalMarketValue"], EXPECTED_NAV)
        nav = EXPECTED_TOTAL_MV + portfolio_cash_on_deposit(self.parsed["cash"])
        self.assertEqual(nav, EXPECTED_NAV)
        self.assertTrue(market_value_reconciles(nav, EXPECTED_NAV))
        # Lot MV sums to parent MV for SYNTH1 (2000+3000) but must not be double-counted.
        synth1_lots = [
            float(r["MarketValue"])
            for r in self.parsed["positions"]
            if r["Symbol"] == "SYNTH1" and r["RowType"] == ROW_TYPE_LOT_DETAIL
        ]
        self.assertEqual(sum(synth1_lots), 5000.00)
        self.assertEqual(mv["SYNTH1"], 5000.00)

    def test_cash_not_in_symbol_mv(self) -> None:
        mv = symbol_market_values(self.parsed["positions"])
        self.assertNotIn("CASH", mv)
        self.assertNotIn("TOTAL", mv)
        cash_concepts = {r["CashConcept"] for r in self.parsed["cash"]}
        self.assertIn("PortfolioCashOnDeposit", cash_concepts)
        self.assertEqual(portfolio_cash_on_deposit(self.parsed["cash"]), EXPECTED_CASH_DEPOSIT)


class TwoLineCashAndMaskedLabelTests(unittest.TestCase):
    def setUp(self) -> None:
        self._ctx = tempfile.TemporaryDirectory()
        self.tmp = Path(self._ctx.name)
        self.path = _write(self.tmp, "view-summary-two-line-cash.csv", VIEW_SUMMARY_TWO_LINE_CASH_CSV)
        self.parsed = parse_portfolio_export(
            self.path, "abc123", "data/raw/etrade/portfolio_lot_level/view-summary-two-line-cash.csv"
        )

    def tearDown(self) -> None:
        self._ctx.cleanup()

    def test_two_line_cash_populates_deposit_not_a_lot(self) -> None:
        deposits = [
            r for r in self.parsed["cash"] if r["CashConcept"] == "PortfolioCashOnDeposit"
        ]
        self.assertEqual(len(deposits), 1)
        self.assertEqual(float(deposits[0]["Amount"]), EXPECTED_CASH_DEPOSIT)
        lots = [r for r in self.parsed["positions"] if r["RowType"] == ROW_TYPE_LOT_DETAIL]
        self.assertEqual(len(lots), 3)
        self.assertNotIn("CASH", {r["Symbol"] for r in self.parsed["positions"]})
        demo_lots = [r for r in lots if r["Symbol"] == "DEMOETF"]
        self.assertEqual(demo_lots, [])
        positions_mv = total_market_value(self.parsed["positions"])
        self.assertEqual(positions_mv, EXPECTED_TOTAL_MV)
        nav = positions_mv + portfolio_cash_on_deposit(self.parsed["cash"])
        self.assertEqual(nav, EXPECTED_NAV)
        self.assertEqual(self.parsed["reportedTotalMarketValue"], EXPECTED_NAV)
        self.assertTrue(market_value_reconciles(nav, self.parsed["reportedTotalMarketValue"]))

    def test_traditional_ira_hyphen_label_populates_masked_and_account_id(self) -> None:
        accounts = self.parsed["accounts"]
        self.assertEqual(len(accounts), 1)
        self.assertEqual(accounts[0]["AccountLabel"], "Traditional IRA -9001")
        self.assertEqual(accounts[0]["MaskedAccount"], "x9001")
        self.assertEqual(accounts[0]["AccountId"], "MASKED_X9001")
        for row in self.parsed["cash"]:
            self.assertEqual(row["MaskedAccount"], "x9001")
            self.assertEqual(row["AccountId"], "MASKED_X9001")
        for row in self.parsed["positions"]:
            self.assertEqual(row["MaskedAccount"], "x9001")
            self.assertEqual(row["AccountId"], "MASKED_X9001")

    def test_date_acquired_normalized_to_iso(self) -> None:
        lots = [r for r in self.parsed["positions"] if r["RowType"] == ROW_TYPE_LOT_DETAIL]
        dates = sorted(r["DateAcquired"] for r in lots)
        self.assertEqual(dates, ["2020-09-01", "2021-01-10", "2022-03-15"])
        for d in dates:
            self.assertRegex(d, r"^\d{4}-\d{2}-\d{2}$")
            self.assertNotRegex(d, r"/")


class MaskedAccountLabelTests(unittest.TestCase):
    def test_x_prefix_and_hyphen_four_digits(self) -> None:
        self.assertEqual(masked_account_from_label("Traditional IRA - x9001"), "x9001")
        self.assertEqual(masked_account_from_label("Traditional IRA -9001"), "x9001")
        self.assertEqual(masked_account_from_label("Roth IRA -9002"), "x9002")
        self.assertEqual(masked_account_from_label("Individual -9003"), "x9003")
        self.assertEqual(masked_account_from_label("Demo Brokerage"), "")


class DateAcquiredNormalizeTests(unittest.TestCase):
    def test_mmddyyyy_to_iso(self) -> None:
        self.assertEqual(iso_date_acquired("09/01/2020"), "2020-09-01")
        self.assertEqual(iso_date_acquired("3/15/2022"), "2022-03-15")
        self.assertEqual(iso_date_acquired("2020-09-01"), "2020-09-01")
        self.assertEqual(iso_date_acquired(""), "")


class CompactAsOfTests(unittest.TestCase):
    def test_compact_yyyymmdd_matches_iso_snapshot(self) -> None:
        rows = [
            {
                "AsOfLocal": "20260701",
                "RowType": ROW_TYPE_POSITION_SUMMARY,
                "PositionRaw": "SYNTH1 +10 Shares",
                "Symbol": "SYNTH1",
                "MarketValue": "1234.50",
            }
        ]
        self.assertEqual(_parse_asof(rows[0]), "2026-07-01")
        snap = positions_at_snapshot(rows, "2026-07-01")
        self.assertEqual(len(snap), 1)
        mv = symbol_market_values(snap)
        self.assertEqual(mv["SYNTH1"], 1234.50)

    def test_iso_datetime_still_works(self) -> None:
        row = {"AsOfLocal": "2026-07-01 10:00:00"}
        self.assertEqual(_parse_asof(row), "2026-07-01")


class LegacyPortfolioStillWorksTests(unittest.TestCase):
    def test_indented_share_rows_and_lots(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            path = _write(Path(td), "legacy-positions.csv", LEGACY_LOT_LEVEL_CSV)
            parsed = parse_portfolio_export(path, "def456", "data/raw/etrade/portfolio_lot_level/legacy-positions.csv")
            mv = symbol_market_values(parsed["positions"])
            self.assertEqual(mv["SYNTH1"], 5000.00)
            lots = [r for r in parsed["positions"] if r["RowType"] == ROW_TYPE_LOT_DETAIL]
            self.assertEqual(len(lots), 2)
            cash = parsed["cash"]
            self.assertTrue(any(r["CashConcept"] == "PortfolioCashOnDeposit" for r in cash))
            self.assertEqual(parsed["accounts"][0]["AccountId"], "900001001")
            self.assertEqual(parsed["accounts"][0]["MaskedAccount"], "x9001")


if __name__ == "__main__":
    unittest.main()
