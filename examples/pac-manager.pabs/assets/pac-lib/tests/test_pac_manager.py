"""Tests for PAC Manager validate and reindex."""

from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from pac_lib.reindex import reindex_package, reindex_persona
from pac_lib.validate import validate_path
from pac_lib.version_gate import version_gate

HERE = Path(__file__).resolve().parent
FIXTURE = None
FIXTURE_ROOT = None
_TMP = None


def setUpModule():
    global FIXTURE, FIXTURE_ROOT, _TMP
    _TMP = tempfile.TemporaryDirectory()
    FIXTURE_ROOT = Path(_TMP.name) / "fixtures"
    data = json.loads((HERE / "fixtures.json").read_text(encoding="utf-8"))
    for rel, text in data.items():
        path = FIXTURE_ROOT / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    FIXTURE = FIXTURE_ROOT / "valid"
    globals()["FIXTURE"] = FIXTURE


def tearDownModule():
    if _TMP is not None:
        _TMP.cleanup()
PERSONA = HERE.parents[2]


class SyntheticFixtureTests(unittest.TestCase):
    def test_example_container_passes(self) -> None:
        result = validate_path(FIXTURE)
        self.assertEqual(result["kind"], "container")
        self.assertTrue(result["ok"], result["errors"])

    def test_example_units_pass(self) -> None:
        for name, kind in (
            ("tiny.pac", "package"),
            ("tiny.pasw", "workspace"),
            ("tiny.pabs", "persona"),
        ):
            result = validate_path(FIXTURE / name)
            self.assertEqual(result["kind"], kind)
            self.assertTrue(result["ok"], result["errors"])

    def test_pac_manager_persona_passes(self) -> None:
        result = validate_path(PERSONA)
        self.assertEqual(result["kind"], "persona")
        self.assertTrue(result["ok"], result["errors"])


class ValidateRuleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)

    def copy_persona(self) -> Path:
        dest = self.tmp / "tiny.pabs"
        shutil.copytree(FIXTURE / "tiny.pabs", dest)
        return dest

    def test_missing_layer_fails(self) -> None:
        dest = self.copy_persona()
        shutil.rmtree(dest / "overlays")
        result = validate_path(dest)
        self.assertFalse(result["ok"])
        self.assertTrue(any("overlays" in e for e in result["errors"]))

    def test_layer_list_drift_fails(self) -> None:
        dest = self.copy_persona()
        manifest = json.loads((dest / "manifest.json").read_text())
        manifest["workflows"] = []
        (dest / "manifest.json").write_text(json.dumps(manifest))
        result = validate_path(dest)
        self.assertFalse(result["ok"])
        self.assertTrue(any("workflows" in e for e in result["errors"]))

    def test_nested_archive_fails(self) -> None:
        dest = self.copy_persona()
        (dest / "Archive").mkdir()
        result = validate_path(dest)
        self.assertFalse(result["ok"])
        self.assertTrue(any("Archive" in e for e in result["errors"]))

    def test_google_shortcut_fails(self) -> None:
        dest = self.copy_persona()
        (dest / "notes.gdoc").write_text("{}")
        result = validate_path(dest)
        self.assertFalse(result["ok"])

    def test_wide_code_line_warns_only(self) -> None:
        dest = self.copy_persona()
        path = dest / "AGENTS.md"
        path.write_text(path.read_text() + "\n```text\n" + ("x" * 60) + "\n```\n")
        result = validate_path(dest)
        self.assertTrue(result["ok"], result["errors"])
        self.assertTrue(any("50 characters" in w for w in result["warnings"]))

    def test_missing_relative_location_fails(self) -> None:
        dest = self.copy_persona()
        manifest = json.loads((dest / "manifest.json").read_text())
        manifest["contracts"].append({
            "name": "missing",
            "location": "contracts/missing.md",
        })
        (dest / "manifest.json").write_text(json.dumps(manifest))
        result = validate_path(dest)
        self.assertFalse(result["ok"])
        self.assertTrue(any("missing.md" in e for e in result["errors"]))

    def test_lineage_parent_object_ok(self) -> None:
        dest = self.copy_persona()
        manifest = json.loads((dest / "manifest.json").read_text())
        manifest["lineage"] = {
            "name": "tiny",
            "location": "https://example.invalid/tiny",
        }
        (dest / "manifest.json").write_text(json.dumps(manifest))
        result = validate_path(dest)
        self.assertTrue(result["ok"], result["errors"])

    def test_missing_lineage_fails(self) -> None:
        dest = self.copy_persona()
        manifest = json.loads((dest / "manifest.json").read_text())
        del manifest["lineage"]
        (dest / "manifest.json").write_text(json.dumps(manifest))
        result = validate_path(dest)
        self.assertFalse(result["ok"])
        self.assertTrue(any("missing lineage" in e for e in result["errors"]))

    def test_bad_lineage_fails(self) -> None:
        dest = self.copy_persona()
        manifest = json.loads((dest / "manifest.json").read_text())
        manifest["lineage"] = {"name": "parent"}
        (dest / "manifest.json").write_text(json.dumps(manifest))
        result = validate_path(dest)
        self.assertFalse(result["ok"])
        self.assertTrue(any("lineage" in e for e in result["errors"]))

    def test_readme_does_not_make_workspace(self) -> None:
        dest = self.tmp / "notes"
        dest.mkdir()
        (dest / "README.md").write_text("# notes\n")
        result = validate_path(dest)
        self.assertNotEqual(result.get("kind"), "workspace")
        self.assertFalse(result["ok"])

    def test_suffix_must_match_kind(self) -> None:
        dest = self.tmp / "tiny.pac"
        shutil.copytree(FIXTURE / "tiny.pabs", dest)
        result = validate_path(dest)
        self.assertFalse(result["ok"])
        self.assertTrue(
            any("folder suffix" in e for e in result["errors"])
        )


class ReindexTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)

    def test_reindex_preserves_descriptions(self) -> None:
        dest = self.tmp / "tiny.pabs"
        shutil.copytree(FIXTURE / "tiny.pabs", dest)
        before = json.loads((dest / "manifest.json").read_text())
        desc = {
            item["location"]: item.get("description")
            for item in before["skills"]
        }
        before["skills"] = []
        (dest / "manifest.json").write_text(json.dumps(before))
        # restore descriptions by writing them back through previous? 
        # The cleared list has no descriptions. Re-seed one description.
        seeded = json.loads((dest / "manifest.json").read_text())
        sample = next(iter(desc))
        seeded["skills"] = [{"name": Path(sample).name, "location": sample, "description": desc[sample]}]
        (dest / "manifest.json").write_text(json.dumps(seeded))
        result = reindex_persona(dest, write=True)
        after = json.loads((dest / "manifest.json").read_text())
        found = {item["location"]: item.get("description") for item in after["skills"]}
        self.assertEqual(found[sample], desc[sample])
        self.assertEqual(set(found), set(desc))
        self.assertTrue(result["written"])
        checked = validate_path(dest)
        self.assertTrue(checked["ok"], checked["errors"])

    def test_reindex_package(self) -> None:
        dest = self.tmp / "tiny.pac"
        shutil.copytree(FIXTURE / "tiny.pac", dest)
        units = self.tmp / "units.json"
        units.write_text(json.dumps({
            "workspaces": [{"name": "tiny.pasw", "location": "https://example.invalid/ws"}],
            "personas": [{"name": "pacmanager", "location": "https://example.invalid/pm"}],
            "projects": [],
        }))
        reindex_package(dest, units, write=True)
        after = json.loads((dest / "manifest.json").read_text())
        self.assertEqual(after["personas"][0]["name"], "pacmanager")
        self.assertEqual(after["projects"], [])
        self.assertEqual(after["kind"], "package")



class BrokenFixtureTests(unittest.TestCase):
    def check(self, name, expected):
        result = validate_path(FIXTURE_ROOT / "broken" / name)
        self.assertFalse(result["ok"])
        for text in expected:
            self.assertTrue(
                any(text in e for e in result["errors"]),
                result["errors"],
            )

    def test_bad_manifest(self):
        self.check("bad-manifest.pac", ["manifest does not parse"])

    def test_missing_archive(self):
        self.check("no-archive.pasw", ["missing Archive/"])

    def test_nested_archive_and_missing_roster(self):
        self.check("nested.pasw", [
            "Archive/ exists only",
            "roster does not exist",
            "missing required file AGENTS.md",
        ])


class VersionGateTests(unittest.TestCase):
    def test_legacy_spec_stops(self):
        result = version_gate("legacy", "0.2")
        self.assertEqual(result["status"], "stop")
        self.assertIn("requires the aligned spec", result["message"])

    def test_same_version(self):
        self.assertEqual(
            version_gate("aligned", "0.1.0")["status"], "match"
        )

    def test_older_spec_stops(self):
        self.assertEqual(
            version_gate("aligned", "0.0-draft")["status"], "stop"
        )
        self.assertEqual(
            version_gate("aligned", "0.0")["status"], "stop"
        )

    def test_newer_spec_wins(self):
        self.assertEqual(
            version_gate("aligned", "0.2.0")["status"], "spec-wins"
        )
        self.assertEqual(
            version_gate("aligned", "0.3")["status"], "spec-wins"
        )


if __name__ == "__main__":
    unittest.main()
