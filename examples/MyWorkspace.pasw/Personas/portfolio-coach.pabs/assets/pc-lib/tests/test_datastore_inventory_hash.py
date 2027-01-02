"""Content-hash drift detection for ingestion_manifest vs on-disk raw files."""

from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path

from pc_lib.canonical import write_csv
from pc_lib.cli import SkillArgs
from pc_lib.etrade_ingest import full_file_sha256
from pc_lib.skills.datastore_inventory import _detect_manifest_drift
from pc_lib.skills import datastore_inventory
from pc_lib.validation import hashes_match


class HashMatchTests(unittest.TestCase):
    def test_full_and_prefix_match(self) -> None:
        digest = hashlib.sha256(b"synth-bytes").hexdigest()
        self.assertTrue(hashes_match(digest, digest))
        self.assertTrue(hashes_match(digest[:16], digest))
        self.assertFalse(hashes_match("0" * 64, digest))
        self.assertFalse(hashes_match("", digest))


class ContentHashDriftTests(unittest.TestCase):
    def test_same_path_different_bytes_is_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            raw_dir = root / "data" / "raw" / "etrade" / "orders"
            raw_dir.mkdir(parents=True)
            path = raw_dir / "synth-orders.csv"
            path.write_bytes(b"symbol,qty\nSYNTH1,1\n")
            actual = full_file_sha256(path)
            wrong = hashlib.sha256(b"different-bytes").hexdigest()
            self.assertNotEqual(actual, wrong)
            drift, messages = _detect_manifest_drift(
                root,
                root / "data" / "raw" / "etrade",
                [
                    {
                        "RawStoredPath": "data/raw/etrade/orders/synth-orders.csv",
                        "SourceHash": wrong,
                        "ExportType": "orders",
                    }
                ],
            )
            types = {r["DriftType"] for r in drift}
            self.assertIn("content_hash_mismatch", types)
            self.assertTrue(messages)

    def test_matching_hash_is_not_drift(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            raw_dir = root / "data" / "raw" / "etrade" / "orders"
            raw_dir.mkdir(parents=True)
            path = raw_dir / "synth-orders.csv"
            path.write_bytes(b"symbol,qty\nSYNTH1,1\n")
            actual = full_file_sha256(path)
            drift, messages = _detect_manifest_drift(
                root,
                root / "data" / "raw" / "etrade",
                [
                    {
                        "RawStoredPath": "data/raw/etrade/orders/synth-orders.csv",
                        "SourceHash": actual,
                        "ExportType": "orders",
                    }
                ],
            )
            self.assertEqual(drift, [])
            self.assertEqual(messages, [])

    def test_crlf_vs_lf_is_drift_because_raw_bytes_are_hashed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            raw_dir = root / "data" / "raw" / "etrade" / "orders"
            raw_dir.mkdir(parents=True)
            path = raw_dir / "synth-orders.csv"
            path.write_bytes(b"symbol,qty\r\nSYNTH1,1\r\n")
            lf_hash = hashlib.sha256(b"symbol,qty\nSYNTH1,1\n").hexdigest()
            drift, _ = _detect_manifest_drift(
                root,
                root / "data" / "raw" / "etrade",
                [
                    {
                        "RawStoredPath": "data/raw/etrade/orders/synth-orders.csv",
                        "SourceHash": lf_hash,
                        "ExportType": "orders",
                    }
                ],
            )
            self.assertEqual(drift[0]["DriftType"], "content_hash_mismatch")

    def test_inventory_skill_records_hash_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            raw_dir = root / "data" / "raw" / "etrade" / "orders"
            canon = root / "data" / "canonical"
            raw_dir.mkdir(parents=True)
            canon.mkdir(parents=True)
            path = raw_dir / "synth-orders.csv"
            path.write_bytes(b"Symbol,Status,Fill,Description,Time,AccountId\nSYNTH1,Filled,1 @ 1,Buy,2026-01-01,MASKED_X9001\n")
            write_csv(canon / "orders.csv", ["Symbol"], [{"Symbol": "SYNTH1"}])
            write_csv(canon / "accounts.csv", ["AccountId"], [])
            write_csv(canon / "account_history.csv", ["AccountId"], [])
            write_csv(canon / "balances.csv", ["AccountId"], [])
            write_csv(canon / "cash.csv", ["AccountId"], [])
            write_csv(canon / "positions_lot_level.csv", ["Symbol"], [])
            write_csv(
                canon / "ingestion_manifest.csv",
                ["ExportType", "SourceHash", "RawStoredPath", "OriginalFileName", "ExportTitle",
                 "ExportedAtLocal", "ExportedAtTimeZone", "RowCount", "MinDate", "MaxDate", "RebuiltAtLocal"],
                [{
                    "ExportType": "orders",
                    "SourceHash": "0" * 64,
                    "RawStoredPath": "data/raw/etrade/orders/synth-orders.csv",
                    "OriginalFileName": "synth-orders.csv",
                    "ExportTitle": "Orders",
                    "ExportedAtLocal": "2026-01-01 00:00:00",
                    "ExportedAtTimeZone": "EST",
                    "RowCount": "1",
                    "MinDate": "2026-01-01",
                    "MaxDate": "2026-01-01",
                    "RebuiltAtLocal": "2026-01-01 00:00:00",
                }],
            )
            ws = root / "workspace"
            ws.mkdir()
            result = datastore_inventory.run(SkillArgs(datastore=root, workspace=ws))
            self.assertEqual(result.metrics["contentHashMismatchCount"], "1")
            self.assertEqual(result.metrics["manifestDriftDetected"], "True")
            self.assertEqual(result.metrics["validationPass"], "False")
            self.assertEqual(result.metrics["contentHashNewlineNormalization"], "none")


if __name__ == "__main__":
    unittest.main()
