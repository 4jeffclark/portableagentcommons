"""test01c — platform-neutral TransferPlan and honest validationPass (synthetic only)."""

from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from pc_lib.cli import SkillArgs, run_main
from pc_lib.skills import datastore_ingest, datastore_inventory
from pc_lib.transfer_plan import build_transfer_plan, dest_folder_relative
from synthetic_fixtures import VIEW_SUMMARY_ALL_POSITIONS_CSV

TRANSFER_PLAN_FILE_FIELDS = (
    "destRelativePath",
    "destFolderRelativePath",
    "destFileName",
    "bytes",
    "sha256",
    "action",
)
BANNED_TRANSFER_PLAN_KEYS = (
    "needsUserAssistedUpload",
    "inlineThresholdBytes",
)


def _ingest(root: Path, max_file_bytes: int = 0) -> object:
    (root / "inputs").mkdir(parents=True, exist_ok=True)
    (root / "data" / "canonical").mkdir(parents=True, exist_ok=True)
    (root / "inputs" / "PortfolioDownload7732.csv").write_text(
        VIEW_SUMMARY_ALL_POSITIONS_CSV, encoding="utf-8"
    )
    ws = root / "workspace"
    ws.mkdir(exist_ok=True)
    args = SkillArgs(datastore=root, workspace=ws, max_file_bytes=max_file_bytes)
    return datastore_ingest.run(args)


class Test01cPlatformNeutralPersistence(unittest.TestCase):
    def test_01c_transfer_plan_has_no_inline_connector_heuristic(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            result = _ingest(root)
            self.assertEqual(result.status, "ok", result.messages)
            plan_path = root / "workspace" / "datastore-ingest" / "TransferPlan.json"
            plan = json.loads(plan_path.read_text(encoding="utf-8"))
            self.assertNotIn("inlineThresholdBytes", plan)
            self.assertNotIn("needsUserAssistedUpload", plan)
            files = plan["files"]
            self.assertTrue(files)
            for entry in files:
                for banned in BANNED_TRANSFER_PLAN_KEYS:
                    self.assertNotIn(banned, entry)
                for field in TRANSFER_PLAN_FILE_FIELDS:
                    self.assertIn(field, entry)
                self.assertEqual(
                    dest_folder_relative(entry["destRelativePath"]),
                    entry["destFolderRelativePath"],
                )
            copy_raw = [f for f in files if f.get("action") == "copy_from_input"]
            self.assertTrue(copy_raw)
            self.assertTrue(all(f.get("sourceRelativePath", "").startswith("inputs/") for f in copy_raw))

    def test_01c_ingest_pre_upload_state_is_honest(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            result = _ingest(root)
            self.assertEqual(result.metrics["localValidationPass"], "True", result.messages)
            self.assertEqual(result.metrics["persistenceVerified"], "False")
            self.assertEqual(result.metrics["validationPass"], "False")
            self.assertEqual(result.status, "ok", result.messages)
            fragments = json.loads(
                (root / "workspace" / "datastore-ingest" / "ReportSectionFragments.json").read_text(
                    encoding="utf-8"
                )
            )
            self.assertIn("validationPass: **false**", fragments["section3_validation"])
            self.assertNotIn("needsUserAssistedUpload", fragments["section_persistence"])
            self.assertNotIn("inlineThresholdBytes", fragments["section_persistence"])
            self.assertNotIn("5 KB", fragments["section_persistence"])

    def test_01c_ingest_cli_exit_zero_when_local_pass(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "inputs").mkdir(parents=True)
            (root / "data" / "canonical").mkdir(parents=True)
            (root / "inputs" / "view-summary.csv").write_text(
                VIEW_SUMMARY_ALL_POSITIONS_CSV, encoding="utf-8"
            )
            ws = root / "cli-ws"
            ws.mkdir()
            code = run_main(
                "datastore-ingest",
                datastore_ingest.run,
                ["--datastore", str(root), "--workspace", str(ws)],
            )
            self.assertEqual(code, 0)
            payload = json.loads((ws / "skill-result.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["status"], "ok")
            self.assertEqual(payload["metrics"]["localValidationPass"], "True")
            self.assertEqual(payload["metrics"]["persistenceVerified"], "False")
            self.assertEqual(payload["metrics"]["validationPass"], "False")

    def test_01c_inventory_unverified_never_overall_pass(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            ingest = _ingest(root)
            self.assertEqual(ingest.status, "ok", ingest.messages)
            inv = datastore_inventory.run(
                SkillArgs(datastore=root, workspace=root / "inv-ws")
            )
            self.assertEqual(inv.metrics["localValidationPass"], "True", inv.messages)
            self.assertEqual(inv.metrics["persistenceVerified"], "False")
            self.assertEqual(inv.metrics["validationPass"], "False")
            self.assertEqual(inv.status, "error", inv.messages)

    def test_01c_inventory_remote_verified_sets_overall_pass(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _ingest(root)
            inv = datastore_inventory.run(
                SkillArgs(
                    datastore=root,
                    workspace=root / "inv-verified",
                    remote_verified=True,
                )
            )
            self.assertEqual(inv.metrics["localValidationPass"], "True", inv.messages)
            self.assertEqual(inv.metrics["persistenceVerified"], "True")
            self.assertEqual(inv.metrics["validationPass"], "True")
            self.assertEqual(inv.status, "ok", inv.messages)

    def test_01c_inventory_fresh_readback_sets_overall_pass(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            ingest = _ingest(root)
            self.assertEqual(ingest.status, "ok", ingest.messages)
            plan_path = root / "workspace" / "datastore-ingest" / "TransferPlan.json"
            snapshot = root / "remote-snapshot"
            shutil.copytree(root, snapshot, ignore=shutil.ignore_patterns("workspace", "remote-snapshot"))
            inv = datastore_inventory.run(
                SkillArgs(
                    datastore=root,
                    workspace=root / "inv-snap",
                    transfer_plan=plan_path,
                    remote_snapshot=snapshot,
                )
            )
            self.assertEqual(inv.metrics["localValidationPass"], "True", inv.messages)
            self.assertEqual(inv.metrics["persistenceVerified"], "True")
            self.assertEqual(inv.metrics["validationPass"], "True")
            self.assertEqual(inv.status, "ok", inv.messages)
            persist_csv = root / "inv-snap" / "datastore-inventory" / "PersistenceVerification.csv"
            self.assertTrue(persist_csv.is_file())
            self.assertIn("Match", persist_csv.read_text(encoding="utf-8"))

    def test_01c_inventory_mismatch_keeps_local_pass_separate(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            ingest = _ingest(root)
            self.assertEqual(ingest.status, "ok", ingest.messages)
            plan_path = root / "workspace" / "datastore-ingest" / "TransferPlan.json"
            plan = json.loads(plan_path.read_text(encoding="utf-8"))
            snapshot = root / "remote-snapshot"
            shutil.copytree(root, snapshot, ignore=shutil.ignore_patterns("workspace", "remote-snapshot"))
            rel = plan["files"][0]["destRelativePath"]
            (snapshot / rel).write_bytes((snapshot / rel).read_bytes() + b"x")
            inv = datastore_inventory.run(
                SkillArgs(
                    datastore=root,
                    workspace=root / "inv-mismatch",
                    transfer_plan=plan_path,
                    remote_snapshot=snapshot,
                )
            )
            self.assertEqual(inv.metrics["localValidationPass"], "True", inv.messages)
            self.assertEqual(inv.metrics["persistenceVerified"], "False")
            self.assertEqual(inv.metrics["validationPass"], "False")
            self.assertEqual(inv.status, "error", inv.messages)

    def test_01c_build_transfer_plan_omits_size_threshold_fields(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _ingest(root)
            plan = build_transfer_plan(
                datastore=root,
                raw_root=root / "data" / "raw" / "etrade",
                canonical=root / "data" / "canonical",
                max_file_bytes=0,
            )
            self.assertEqual(plan["maxFileBytes"], 0)
            self.assertFalse(plan["persistenceVerified"])
            self.assertNotIn("inlineThresholdBytes", plan)
            self.assertTrue(all("needsUserAssistedUpload" not in f for f in plan["files"]))


if __name__ == "__main__":
    unittest.main()
