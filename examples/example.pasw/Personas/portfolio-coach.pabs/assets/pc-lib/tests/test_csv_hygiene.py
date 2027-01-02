"""Canonical CSV hygiene: headers, LF endings, OriginalFileName, persona SHA."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from pc_lib.canonical import (
    ACCOUNT_HISTORY_FIELDS,
    BALANCES_FIELDS,
    CSV_LINE_TERMINATOR,
    persistence_compare_row,
    sha256_hex,
    verify_csv_readback,
    write_csv,
)
from pc_lib.etrade_ingest import original_filename_from_stored
from pc_lib.etrade_rebuild import rebuild_canonical
from pc_lib.persona_meta import persona_commit_sha, persona_version


class LineEndingTests(unittest.TestCase):
    def test_write_csv_emits_lf_only(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            path = write_csv(
                Path(td) / "sample.csv",
                ["A", "B"],
                [{"A": "1", "B": "2"}],
            )
            data = path.read_bytes()
            self.assertNotIn(b"\r\n", data)
            self.assertNotIn(b"\r", data)
            self.assertTrue(data.endswith(b"\n"))
            self.assertEqual(CSV_LINE_TERMINATOR, "\n")
            self.assertIn(b"A,B\n", data)


class EmptyCanonicalHeaderTests(unittest.TestCase):
    def test_empty_account_history_and_balances_have_headers_and_lf(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            raw = root / "data" / "raw" / "etrade"
            (raw / "orders").mkdir(parents=True)
            (raw / "account_history").mkdir(parents=True)
            (raw / "balances").mkdir(parents=True)
            (raw / "portfolio_lot_level").mkdir(parents=True)
            (root / "data" / "canonical").mkdir(parents=True)
            from pc_lib.canonical import resolve_layout

            layout = resolve_layout(root)
            rebuild_canonical(root, layout)
            history = layout.canonical / "account_history.csv"
            balances = layout.canonical / "balances.csv"
            hist_bytes = history.read_bytes()
            bal_bytes = balances.read_bytes()
            self.assertGreater(len(hist_bytes), 2)
            self.assertGreater(len(bal_bytes), 2)
            self.assertNotIn(b"\r\n", hist_bytes)
            self.assertNotIn(b"\r\n", bal_bytes)
            hist_header = history.read_text(encoding="utf-8").splitlines()[0].split(",")
            bal_header = balances.read_text(encoding="utf-8").splitlines()[0].split(",")
            for col in ACCOUNT_HISTORY_FIELDS:
                self.assertIn(col, hist_header)
            for col in BALANCES_FIELDS:
                self.assertIn(col, bal_header)
            self.assertEqual(verify_csv_readback(history, ACCOUNT_HISTORY_FIELDS, 0), [])
            self.assertEqual(verify_csv_readback(balances, BALANCES_FIELDS, 0), [])


class OriginalFileNameTests(unittest.TestCase):
    def test_staged_name_strips_timestamp_and_hash(self) -> None:
        stored = Path(
            "data/raw/etrade/portfolio_lot_level/"
            "20260701-101500-abcdef123456-PortfolioDownload7732.csv"
        )
        self.assertEqual(original_filename_from_stored(stored), "PortfolioDownload7732.csv")

    def test_unstaged_name_preserved(self) -> None:
        self.assertEqual(original_filename_from_stored("view-summary.csv"), "view-summary.csv")

    def test_ingest_from_inputs_preserves_original_filename(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "inputs").mkdir()
            (root / "data" / "canonical").mkdir(parents=True)
            from synthetic_fixtures import VIEW_SUMMARY_ALL_POSITIONS_CSV

            (root / "inputs" / "PortfolioDownload7732.csv").write_text(
                VIEW_SUMMARY_ALL_POSITIONS_CSV, encoding="utf-8"
            )
            from pc_lib.canonical import read_csv
            from pc_lib.cli import SkillArgs
            from pc_lib.skills import datastore_ingest

            ws = root / "workspace"
            ws.mkdir()
            result = datastore_ingest.run(SkillArgs(datastore=root, workspace=ws))
            self.assertEqual(result.status, "ok", result.messages)
            rows = read_csv(root / "data" / "canonical" / "ingestion_manifest.csv")
            self.assertTrue(rows)
            self.assertEqual(rows[0]["OriginalFileName"], "PortfolioDownload7732.csv")

    def test_rebuild_manifest_keeps_original_upload_name(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            folder = root / "data" / "raw" / "etrade" / "portfolio_lot_level"
            folder.mkdir(parents=True)
            from synthetic_fixtures import VIEW_SUMMARY_ALL_POSITIONS_CSV

            staged = folder / "20260701-100000-aabbccddeeff-PortfolioDownload7732.csv"
            staged.write_text(VIEW_SUMMARY_ALL_POSITIONS_CSV, encoding="utf-8")
            from pc_lib.canonical import read_csv, resolve_layout

            layout = resolve_layout(root)
            rebuild_canonical(root, layout)
            rows = read_csv(layout.canonical / "ingestion_manifest.csv")
            self.assertTrue(rows)
            self.assertEqual(rows[0]["OriginalFileName"], "PortfolioDownload7732.csv")
            self.assertNotIn("20260701-100000", rows[0]["OriginalFileName"])


class PersistenceCompareTests(unittest.TestCase):
    def test_zero_byte_destination_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            local = write_csv(root / "local.csv", ["A"], [{"A": "1"}])
            dest = root / "dest.csv"
            dest.write_bytes(b"")
            row = persistence_compare_row(
                destination=dest,
                local_source=local,
                expected_headers=["A"],
                expected_row_count=1,
            )
            self.assertEqual(row["Verified"], "False")
            self.assertIn("0 bytes", row["Errors"])

    def test_hash_and_size_match_passes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            data_path = write_csv(root / "src.csv", ["A"], [{"A": "1"}])
            dest = root / "dest.csv"
            dest.write_bytes(data_path.read_bytes())
            row = persistence_compare_row(
                destination=dest,
                local_source=data_path,
                expected_headers=["A"],
                expected_row_count=1,
            )
            self.assertEqual(row["Verified"], "True", row["Errors"])
            self.assertEqual(row["SizeMatch"], "True")
            self.assertEqual(row["HashMatch"], "True")
            self.assertEqual(row["LocalSha256"], sha256_hex(data_path.read_bytes()))
            self.assertEqual(row["LocalSha256"], row["DestinationSha256"])

    def test_mismatch_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            local = write_csv(root / "src.csv", ["A"], [{"A": "1"}])
            dest = write_csv(root / "dest.csv", ["A"], [{"A": "2"}])
            row = persistence_compare_row(
                destination=dest,
                local_source=local,
                expected_headers=["A"],
                expected_row_count=1,
            )
            self.assertEqual(row["Verified"], "False")
            self.assertIn("SHA-256 mismatch", row["Errors"])


class PersonaMetadataTests(unittest.TestCase):
    def test_persona_version_and_commit_sha(self) -> None:
        version = persona_version()
        sha = persona_commit_sha()
        self.assertTrue(version)
        self.assertNotEqual(version, "")
        self.assertTrue(sha)
        self.assertNotEqual(sha, "")
        # This checkout has .git, so SHA should not be unknown.
        self.assertNotEqual(sha, "unknown")
        self.assertGreaterEqual(len(sha), 7)


if __name__ == "__main__":
    unittest.main()
