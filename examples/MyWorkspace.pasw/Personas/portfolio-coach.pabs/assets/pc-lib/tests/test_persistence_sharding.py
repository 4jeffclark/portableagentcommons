"""Sharded canonical CSVs, TransferPlan, and remote verify-persistence (synthetic only)."""

from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from pc_lib.canonical import (
    CANONICAL_TABLES,
    CanonicalShardError,
    DEFAULT_MAX_FILE_BYTES,
    POSITION_LOT_LEVEL_FIELDS,
    ROW_TYPE_POSITION_SUMMARY,
    canonical_physical_files,
    canonical_row_count,
    canonical_table_exists,
    logical_canonical_bytes,
    parts_manifest_path,
    read_csv,
    sha256_hex,
    write_canonical_csv,
    write_csv,
)
from pc_lib.cli import SkillArgs, parse_args, verify_persistence_main
from pc_lib.composition_runner import main as composition_main
from pc_lib.composition_runner import run_composition_pipeline
from pc_lib.skills import datastore_ingest, datastore_inventory
from pc_lib.transfer_plan import (
    PERSISTENCE_VERIFICATION_FIELDS,
    build_transfer_plan,
    dest_folder_relative,
    load_transfer_plan,
    verify_transfer_plan,
)
from synthetic_fixtures import VIEW_SUMMARY_ALL_POSITIONS_CSV


def _position_row(index: int) -> dict[str, str]:
    row = {k: "" for k in POSITION_LOT_LEVEL_FIELDS}
    row.update(
        {
            "AsOfLocal": "2026-07-01",
            "Symbol": f"SYNTH{index % 50:02d}",
            "RowType": ROW_TYPE_POSITION_SUMMARY,
            "PositionRaw": f"SYNTH{index % 50:02d} +10 Shares",
            "Quantity": "10",
            "MarketValue": "1000.00",
            "AccountId": "MASKED_X9001",
            "MaskedAccount": "x9001",
        }
    )
    return row


def _write_large_positions(directory: Path, n_rows: int = 80, max_file_bytes: int = 800) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "positions_lot_level.csv"
    write_canonical_csv(
        path,
        POSITION_LOT_LEVEL_FIELDS,
        [_position_row(i) for i in range(n_rows)],
        max_file_bytes=max_file_bytes,
    )
    return path


class ShardedCsvRoundTripTests(unittest.TestCase):
    def test_default_max_file_bytes_is_zero(self) -> None:
        self.assertEqual(DEFAULT_MAX_FILE_BYTES, 0)
        self.assertEqual(SkillArgs(datastore=Path("."), workspace=Path(".")).max_file_bytes, 0)
        with tempfile.TemporaryDirectory() as td:
            args = parse_args(
                "datastore-ingest",
                ["--datastore", td, "--workspace", td],
            )
            self.assertEqual(args.max_file_bytes, 0)

    def test_small_file_stays_single(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "accounts.csv"
            rows = [{"AccountId": "MASKED_X9001", "MaskedAccount": "x9001"}]
            write_canonical_csv(path, ["AccountId", "MaskedAccount"], rows, max_file_bytes=40000)
            self.assertTrue(path.is_file())
            self.assertFalse(parts_manifest_path(Path(td), "accounts.csv").is_file())
            self.assertEqual(read_csv(path), rows)

    def test_default_write_never_shards(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            rows = [_position_row(i) for i in range(80)]
            path = Path(td) / "positions_lot_level.csv"
            write_canonical_csv(path, POSITION_LOT_LEVEL_FIELDS, rows)
            self.assertTrue(path.is_file())
            self.assertFalse(parts_manifest_path(Path(td), "positions_lot_level.csv").is_file())
            self.assertEqual(len(read_csv(path)), 80)

    def test_none_or_zero_budget_never_shards(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            rows = [_position_row(i) for i in range(40)]
            path = Path(td) / "positions_lot_level.csv"
            write_canonical_csv(path, POSITION_LOT_LEVEL_FIELDS, rows, max_file_bytes=None)
            self.assertTrue(path.is_file())
            write_canonical_csv(path, POSITION_LOT_LEVEL_FIELDS, rows, max_file_bytes=0)
            self.assertTrue(path.is_file())
            self.assertFalse(parts_manifest_path(Path(td), "positions_lot_level.csv").is_file())

    def test_round_trip_byte_for_byte_and_row_parity(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            directory = Path(td)
            rows = [_position_row(i) for i in range(80)]
            logical = write_csv(
                directory / "_expected.csv", POSITION_LOT_LEVEL_FIELDS, rows
            ).read_bytes()
            write_canonical_csv(
                directory / "positions_lot_level.csv",
                POSITION_LOT_LEVEL_FIELDS,
                rows,
                max_file_bytes=800,
            )
            self.assertFalse((directory / "positions_lot_level.csv").is_file())
            manifest = parts_manifest_path(directory, "positions_lot_level.csv")
            self.assertTrue(manifest.is_file())
            reconstructed = logical_canonical_bytes(directory, "positions_lot_level.csv")
            self.assertEqual(reconstructed, logical)
            loaded = read_csv(directory / "positions_lot_level.csv")
            self.assertEqual(len(loaded), len(rows))
            self.assertEqual(loaded[0]["Symbol"], rows[0]["Symbol"])
            self.assertEqual(loaded[-1]["Symbol"], rows[-1]["Symbol"])
            self.assertEqual(canonical_row_count(directory, "positions_lot_level.csv"), 80)
            payload = json.loads(manifest.read_text(encoding="utf-8"))
            self.assertEqual(payload["table"], "positions_lot_level.csv")
            self.assertEqual(payload["totalDataRows"], 80)
            self.assertEqual(payload["logicalSha256"], sha256_hex(logical))
            self.assertGreaterEqual(len(payload["parts"]), 2)
            physical = canonical_physical_files(directory, "positions_lot_level.csv")
            self.assertEqual(physical[-1], manifest)
            self.assertTrue(all(p.name.endswith(".csv") for p in physical[:-1]))

    def test_fail_closed_missing_part(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            directory = Path(td)
            _write_large_positions(directory)
            manifest = json.loads(
                parts_manifest_path(directory, "positions_lot_level.csv").read_text(encoding="utf-8")
            )
            (directory / manifest["parts"][0]["filename"]).unlink()
            with self.assertRaises(CanonicalShardError) as ctx:
                read_csv(directory / "positions_lot_level.csv")
            self.assertIn("missing part file", str(ctx.exception))

    def test_fail_closed_corrupted_sha256(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            directory = Path(td)
            _write_large_positions(directory)
            manifest = json.loads(
                parts_manifest_path(directory, "positions_lot_level.csv").read_text(encoding="utf-8")
            )
            part = directory / manifest["parts"][0]["filename"]
            part.write_bytes(part.read_bytes()[:-1] + b"X")
            with self.assertRaises(CanonicalShardError) as ctx:
                read_csv(directory / "positions_lot_level.csv")
            self.assertIn("SHA-256 mismatch", str(ctx.exception))

    def test_fail_closed_truncated_part(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            directory = Path(td)
            _write_large_positions(directory)
            manifest = json.loads(
                parts_manifest_path(directory, "positions_lot_level.csv").read_text(encoding="utf-8")
            )
            part = directory / manifest["parts"][-1]["filename"]
            part.write_bytes(part.read_bytes()[:20])
            with self.assertRaises(CanonicalShardError) as ctx:
                read_csv(directory / "positions_lot_level.csv")
            self.assertTrue(
                "byte-size mismatch" in str(ctx.exception) or "header" in str(ctx.exception).lower()
            )

    def test_fail_closed_bad_header(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            directory = Path(td)
            _write_large_positions(directory)
            manifest = json.loads(
                parts_manifest_path(directory, "positions_lot_level.csv").read_text(encoding="utf-8")
            )
            part = directory / manifest["parts"][0]["filename"]
            body = part.read_bytes().split(b"\n", 1)[1]
            part.write_bytes(b"NotTheHeader\n" + body)
            with self.assertRaises(CanonicalShardError) as ctx:
                read_csv(directory / "positions_lot_level.csv")
            self.assertIn("header", str(ctx.exception).lower())

    def test_fail_closed_conflicting_single_and_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            directory = Path(td)
            _write_large_positions(directory)
            write_csv(
                directory / "positions_lot_level.csv",
                POSITION_LOT_LEVEL_FIELDS,
                [_position_row(0)],
            )
            with self.assertRaises(CanonicalShardError) as ctx:
                read_csv(directory / "positions_lot_level.csv")
            self.assertIn("conflicting", str(ctx.exception))


class TransferPlanAndVerifyPersistenceTests(unittest.TestCase):
    def _ingest(self, root: Path, max_file_bytes: int = 0) -> object:
        (root / "inputs").mkdir(parents=True, exist_ok=True)
        (root / "data" / "canonical").mkdir(parents=True, exist_ok=True)
        (root / "inputs" / "PortfolioDownload7732.csv").write_text(
            VIEW_SUMMARY_ALL_POSITIONS_CSV, encoding="utf-8"
        )
        ws = root / "workspace"
        ws.mkdir()
        args = SkillArgs(datastore=root, workspace=ws, max_file_bytes=max_file_bytes)
        return datastore_ingest.run(args)

    def test_ingest_emits_transfer_plan_and_persistence_false(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            result = self._ingest(root, max_file_bytes=200)
            self.assertEqual(result.metrics["persistenceVerified"], "False")
            self.assertEqual(result.metrics["localValidationPass"], "True", result.messages)
            self.assertEqual(result.metrics["validationPass"], "False")
            self.assertEqual(result.status, "ok", result.messages)
            plan_path = root / "workspace" / "datastore-ingest" / "TransferPlan.json"
            self.assertTrue(plan_path.is_file())
            plan = json.loads(plan_path.read_text(encoding="utf-8"))
            self.assertFalse(plan["persistenceVerified"])
            files = plan["files"]
            copy_raw = [f for f in files if f.get("action") == "copy_from_input"]
            self.assertTrue(copy_raw)
            self.assertTrue(
                all(f["sourceRelativePath"].startswith("inputs/") for f in copy_raw)
            )
            self.assertTrue(
                all(f["destRelativePath"].startswith("data/raw/etrade/") for f in copy_raw)
            )
            self.assertTrue(
                all(f["destFolderRelativePath"].startswith("data/raw/etrade/") for f in copy_raw)
            )
            self.assertTrue(all("needsUserAssistedUpload" not in f for f in files))
            self.assertNotIn("inlineThresholdBytes", plan)
            tables = {f.get("table") for f in files if f.get("table")}
            self.assertEqual(tables, set(CANONICAL_TABLES))
            for table in CANONICAL_TABLES:
                table_files = [f for f in files if f.get("table") == table]
                self.assertTrue(table_files, table)
                for entry in table_files:
                    self.assertEqual(entry["destFolderRelativePath"], "data/canonical")
                    self.assertTrue(entry["destFileName"])
                    self.assertIn("destRelativePath", entry)
                    self.assertIn("bytes", entry)
                    self.assertIn("sha256", entry)
                    self.assertIn("action", entry)
                if any(f["kind"] == "canonical_manifest" for f in table_files):
                    self.assertEqual(table_files[-1]["kind"], "canonical_manifest")
                    self.assertTrue(table_files[-1]["destRelativePath"].endswith(".parts.json"))
                    self.assertTrue(all(p["kind"] != "canonical_manifest" for p in table_files[:-1]))

    def test_default_ingest_writes_single_file_csv(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            result = self._ingest(root)
            self.assertEqual(result.status, "ok", result.messages)
            self.assertEqual(result.metrics["maxFileBytes"], "0")
            canon = root / "data" / "canonical"
            positions = canon / "positions_lot_level.csv"
            self.assertTrue(positions.is_file())
            self.assertFalse(parts_manifest_path(canon, "positions_lot_level.csv").is_file())
            plan = json.loads(
                (root / "workspace" / "datastore-ingest" / "TransferPlan.json").read_text(
                    encoding="utf-8"
                )
            )
            self.assertEqual(plan["maxFileBytes"], 0)
            pos_entries = [f for f in plan["files"] if f.get("table") == "positions_lot_level.csv"]
            self.assertEqual(len(pos_entries), 1)
            self.assertEqual(pos_entries[0]["destRelativePath"], "data/canonical/positions_lot_level.csv")
            self.assertEqual(pos_entries[0]["destFolderRelativePath"], "data/canonical")
            self.assertEqual(pos_entries[0]["destFileName"], "positions_lot_level.csv")

    def test_transfer_plan_landing_folder_for_large_generated_file(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            canon = root / "data" / "canonical"
            raw = root / "data" / "raw" / "etrade" / "portfolio_lot_level"
            canon.mkdir(parents=True)
            raw.mkdir(parents=True)
            (raw / "synth.csv").write_text(VIEW_SUMMARY_ALL_POSITIONS_CSV, encoding="utf-8")
            path = _write_large_positions(canon, n_rows=200, max_file_bytes=0)
            self.assertTrue(path.is_file())
            self.assertGreater(path.stat().st_size, 5120)
            self.assertFalse(parts_manifest_path(canon, "positions_lot_level.csv").is_file())
            plan = build_transfer_plan(
                datastore=root,
                raw_root=root / "data" / "raw" / "etrade",
                canonical=canon,
                max_file_bytes=0,
            )
            self.assertNotIn("inlineThresholdBytes", plan)
            pos = [f for f in plan["files"] if f.get("destFileName") == "positions_lot_level.csv"]
            self.assertEqual(len(pos), 1)
            entry = pos[0]
            self.assertEqual(entry["destFolderRelativePath"], "data/canonical")
            self.assertEqual(dest_folder_relative(entry["destRelativePath"]), "data/canonical")
            self.assertNotIn("needsUserAssistedUpload", entry)
            self.assertGreater(entry["bytes"], 5120)
            self.assertTrue(all("needsUserAssistedUpload" not in f for f in plan["files"]))

    def test_verify_persistence_pass_and_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            result = self._ingest(root, max_file_bytes=40000)
            self.assertEqual(result.status, "ok", result.messages)
            plan_path = root / "workspace" / "datastore-ingest" / "TransferPlan.json"
            snapshot = root / "remote-snapshot"
            shutil.copytree(root, snapshot, ignore=shutil.ignore_patterns("workspace"))
            # Pass
            code = verify_persistence_main(
                ["--plan", str(plan_path), "--remote-snapshot", str(snapshot),
                 "--output", str(root / "PersistenceVerification.csv")]
            )
            self.assertEqual(code, 0)
            out = (root / "PersistenceVerification.csv").read_text(encoding="utf-8")
            self.assertIn("RelativePath,ExpectedBytes,RemoteBytes,ExpectedSha256,RemoteSha256,Match", out)
            self.assertIn("True", out)

            plan = load_transfer_plan(plan_path)
            ok, rows, errors = verify_transfer_plan(plan, snapshot)
            self.assertTrue(ok)
            self.assertEqual(list(rows[0].keys()), PERSISTENCE_VERIFICATION_FIELDS)

            # Missing file
            rel = plan["files"][0]["destRelativePath"]
            missing_snap = root / "snap-missing"
            shutil.copytree(snapshot, missing_snap)
            (missing_snap / rel).unlink()
            code = verify_persistence_main(
                ["--plan", str(plan_path), "--remote-snapshot", str(missing_snap)]
            )
            self.assertEqual(code, 1)

            # 0-byte
            zero_snap = root / "snap-zero"
            shutil.copytree(snapshot, zero_snap)
            (zero_snap / rel).write_bytes(b"")
            code = verify_persistence_main(
                ["--plan", str(plan_path), "--remote-snapshot", str(zero_snap)]
            )
            self.assertEqual(code, 1)

            # placeholder $(cat ...)
            cat_snap = root / "snap-cat"
            shutil.copytree(snapshot, cat_snap)
            (cat_snap / rel).write_text("$(cat local.csv)\n", encoding="utf-8")
            code = verify_persistence_main(
                ["--plan", str(plan_path), "--remote-snapshot", str(cat_snap)]
            )
            self.assertEqual(code, 1)

            # hash mismatch
            bad_snap = root / "snap-hash"
            shutil.copytree(snapshot, bad_snap)
            (bad_snap / rel).write_bytes((bad_snap / rel).read_bytes() + b"x")
            code = verify_persistence_main(
                ["--plan", str(plan_path), "--remote-snapshot", str(bad_snap)]
            )
            self.assertEqual(code, 1)


class InventoryAndCompositionShardedTests(unittest.TestCase):
    def test_inventory_on_sharded_datastore(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "inputs").mkdir(parents=True)
            (root / "data" / "canonical").mkdir(parents=True)
            (root / "inputs" / "view-summary.csv").write_text(
                VIEW_SUMMARY_ALL_POSITIONS_CSV, encoding="utf-8"
            )
            ws = root / "workspace"
            ws.mkdir()
            ingest = datastore_ingest.run(
                SkillArgs(datastore=root, workspace=ws, max_file_bytes=200)
            )
            self.assertEqual(ingest.status, "ok", ingest.messages)
            self.assertEqual(ingest.metrics["persistenceVerified"], "False")
            inv_ws = root / "inv-ws"
            inv_ws.mkdir()
            inv = datastore_inventory.run(SkillArgs(datastore=root, workspace=inv_ws))
            self.assertEqual(inv.metrics["localValidationPass"], "True", inv.messages)
            self.assertEqual(inv.metrics["persistenceVerified"], "False")
            self.assertEqual(inv.metrics["validationPass"], "False")
            self.assertEqual(inv.status, "error", inv.messages)
            verified = datastore_inventory.run(
                SkillArgs(datastore=root, workspace=root / "inv-ws-verified", remote_verified=True)
            )
            self.assertEqual(verified.metrics["localValidationPass"], "True", verified.messages)
            self.assertEqual(verified.metrics["persistenceVerified"], "True")
            self.assertEqual(verified.metrics["validationPass"], "True")
            self.assertEqual(verified.status, "ok", verified.messages)
            self.assertGreaterEqual(int(inv.metrics["canonicalTableCount"]), 7)
            self.assertEqual(int(inv.metrics["derivedTableCount"]), 3)

    def test_inventory_fails_closed_on_corrupt_shard(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            canon = root / "data" / "canonical"
            raw = root / "data" / "raw" / "etrade" / "portfolio_lot_level"
            raw.mkdir(parents=True)
            canon.mkdir(parents=True)
            (raw / "synth.csv").write_text(VIEW_SUMMARY_ALL_POSITIONS_CSV, encoding="utf-8")
            _write_large_positions(canon)
            write_csv(canon / "accounts.csv", ["AccountId"], [])
            write_csv(canon / "orders.csv", ["Symbol"], [])
            write_csv(canon / "account_history.csv", ["AccountId"], [])
            write_csv(canon / "balances.csv", ["AccountId"], [])
            write_csv(canon / "cash.csv", ["CashConcept", "Amount"], [])
            write_csv(canon / "ingestion_manifest.csv", ["RawStoredPath", "RowCount"], [])
            manifest = json.loads(
                parts_manifest_path(canon, "positions_lot_level.csv").read_text(encoding="utf-8")
            )
            part = canon / manifest["parts"][0]["filename"]
            part.write_bytes(part.read_bytes() + b"CORRUPT")
            ws = root / "workspace"
            ws.mkdir()
            result = datastore_inventory.run(SkillArgs(datastore=root, workspace=ws))
            self.assertEqual(result.status, "error")
            self.assertEqual(result.metrics["localValidationPass"], "False")
            self.assertTrue(result.metrics["validationErrors"])

    def test_inventory_fails_closed_on_corrupt_raw_hash(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            raw_dir = root / "data" / "raw" / "etrade" / "orders"
            canon = root / "data" / "canonical"
            raw_dir.mkdir(parents=True)
            canon.mkdir(parents=True)
            path = raw_dir / "synth-orders.csv"
            path.write_bytes(b"Symbol,Status\nSYNTH1,Filled\n")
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
            self.assertEqual(result.metrics["localValidationPass"], "False")
            self.assertEqual(result.metrics["persistenceVerified"], "False")
            self.assertEqual(result.status, "error")

    def test_composition_on_sharded_positions(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            datastore = root / "datastore"
            workspace = root / "workspace"
            datastore.mkdir()
            workspace.mkdir()
            canon = datastore / "data" / "canonical"
            rows = [
                {
                    **_position_row(0),
                    "Symbol": "MSFT",
                    "PositionRaw": "MSFT +10 Shares",
                    "MarketValue": "10000.00",
                },
                {
                    **_position_row(1),
                    "Symbol": "VGSH",
                    "PositionRaw": "VGSH +100 Shares",
                    "MarketValue": "8000.00",
                },
            ]
            lots = []
            for i in range(30):
                lot = {**rows[i % 2], "RowType": "lot_detail", "DateAcquired": f"2020-01-{(i % 28) + 1:02d}"}
                lots.append(lot)
            write_canonical_csv(
                canon / "positions_lot_level.csv",
                POSITION_LOT_LEVEL_FIELDS,
                rows + lots,
                max_file_bytes=400,
            )
            write_csv(canon / "orders.csv", ["Symbol"], [])
            self.assertTrue(canonical_table_exists(canon, "positions_lot_level.csv"))
            args = SkillArgs(
                datastore=datastore,
                workspace=workspace,
                period_start="20260701",
                period_end="20260701",
                rollup_lens="theme",
            )
            result = run_composition_pipeline(args, auto_confirm=True)
            self.assertEqual(result.status, "ok", result.messages)
            self.assertTrue(result.metrics.get("validationPass"))

    def test_composition_fails_closed_on_corrupt_shard(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            datastore = root / "datastore"
            workspace = root / "workspace"
            datastore.mkdir()
            workspace.mkdir()
            canon = datastore / "data" / "canonical"
            _write_large_positions(canon)
            write_csv(canon / "orders.csv", ["Symbol"], [])
            manifest = json.loads(
                parts_manifest_path(canon, "positions_lot_level.csv").read_text(encoding="utf-8")
            )
            (canon / manifest["parts"][0]["filename"]).write_bytes(b"truncated")
            args = SkillArgs(datastore=datastore, workspace=workspace)
            result = run_composition_pipeline(args, auto_confirm=True)
            self.assertEqual(result.status, "error")
            self.assertFalse(result.metrics.get("validationPass"))
            code = composition_main(
                [
                    "--datastore", str(datastore),
                    "--workspace", str(workspace),
                    "--auto-confirm", "true",
                ]
            )
            self.assertEqual(code, 1)

    def test_composition_fails_closed_on_corrupt_raw_hash(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            datastore = root / "datastore"
            workspace = root / "workspace"
            datastore.mkdir()
            workspace.mkdir()
            raw_dir = datastore / "data" / "raw" / "etrade" / "orders"
            canon = datastore / "data" / "canonical"
            raw_dir.mkdir(parents=True)
            canon.mkdir(parents=True)
            path = raw_dir / "synth-orders.csv"
            path.write_bytes(b"Symbol,Status\nSYNTH1,Filled\n")
            write_csv(canon / "positions_lot_level.csv", POSITION_LOT_LEVEL_FIELDS, [_position_row(0)])
            write_csv(canon / "orders.csv", ["Symbol"], [])
            write_csv(
                canon / "ingestion_manifest.csv",
                ["ExportType", "SourceHash", "RawStoredPath"],
                [{
                    "ExportType": "orders",
                    "SourceHash": "0" * 64,
                    "RawStoredPath": "data/raw/etrade/orders/synth-orders.csv",
                }],
            )
            args = SkillArgs(datastore=datastore, workspace=workspace)
            result = run_composition_pipeline(args, auto_confirm=True)
            self.assertEqual(result.status, "error")
            self.assertTrue(any("SourceHash" in m or "SHA-256" in m for m in result.messages))


if __name__ == "__main__":
    unittest.main()
