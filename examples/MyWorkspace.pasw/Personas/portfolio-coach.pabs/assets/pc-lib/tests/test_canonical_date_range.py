"""date_range_for_table must span MinDate through MaxDate for manifests."""

from __future__ import annotations

import unittest

from pc_lib.canonical import date_range_for_table


class DateRangeForTableTests(unittest.TestCase):
    def test_ingestion_manifest_spans_min_to_max_date(self) -> None:
        rows = [
            {"MinDate": "2026-01-15", "MaxDate": "2026-03-01"},
            {"MinDate": "2026-02-01", "MaxDate": "2026-06-30"},
        ]
        lo, hi = date_range_for_table(rows, "ingestion_manifest.csv")
        self.assertEqual(lo, "2026-01-15")
        self.assertEqual(hi, "2026-06-30")

    def test_single_row_is_not_mindate_to_mindate(self) -> None:
        rows = [{"MinDate": "2026-01-01", "MaxDate": "2026-12-31"}]
        lo, hi = date_range_for_table(rows, "ingestion_manifest.csv")
        self.assertEqual(lo, "2026-01-01")
        self.assertEqual(hi, "2026-12-31")
        self.assertNotEqual(lo, hi)

    def test_orders_still_uses_date_column(self) -> None:
        rows = [
            {"Date": "2026-04-01"},
            {"Date": "2026-04-20"},
        ]
        lo, hi = date_range_for_table(rows, "orders.csv")
        self.assertEqual(lo, "2026-04-01")
        self.assertEqual(hi, "2026-04-20")

    def test_empty_rows(self) -> None:
        self.assertEqual(date_range_for_table([], "ingestion_manifest.csv"), ("", ""))


if __name__ == "__main__":
    unittest.main()
