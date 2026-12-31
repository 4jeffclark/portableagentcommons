#!/usr/bin/env python3
"""Unit tests for PAC manifest validation, including repo units."""

from __future__ import annotations

import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

COMMONS_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = COMMONS_ROOT / "scripts"
EXAMPLE_ARCHIVE = COMMONS_ROOT / "examples" / "example-archive"

_SPEC = importlib.util.spec_from_file_location(
    "validate_pac", SCRIPTS / "validate-pac.py"
)
assert _SPEC is not None and _SPEC.loader is not None
validate_pac = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(validate_pac)

REPO_URL = "https://github.com/4jeffclark/portableagentcommons"


def _joined(errors: list[str]) -> str:
    return "\n".join(errors)


def _load_manifest(root: Path) -> dict:
    return json.loads((root / "pac.manifest.json").read_text(encoding="utf-8"))


def _write_manifest(root: Path, manifest: dict) -> None:
    (root / "pac.manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )


def _write_project_repos(root: Path, repos: list[str]) -> None:
    path = (
        root
        / "example-workspace.pasw"
        / "Projects"
        / "example-project"
        / "project.json"
    )
    data = json.loads(path.read_text(encoding="utf-8"))
    data.pop("repo", None)
    data["repos"] = repos
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


class ExampleArchiveTests(unittest.TestCase):
    def test_example_archive_validates(self) -> None:
        errors = validate_pac.validate_pac_root(EXAMPLE_ARCHIVE)
        self.assertEqual(errors, [])

    def test_example_archive_declares_ro_repo_unit(self) -> None:
        manifest = _load_manifest(EXAMPLE_ARCHIVE)
        repos = [u for u in manifest["units"] if u.get("standard") == "repo"]
        self.assertEqual(len(repos), 1)
        unit = repos[0]
        self.assertEqual(unit["uri"], REPO_URL)
        self.assertEqual(unit["access"], "ro")
        self.assertEqual(unit["source"], "uri")


class RepoUnitTests(unittest.TestCase):
    def _copy_archive(self, tmp: str) -> Path:
        dest = Path(tmp) / "pac"
        shutil.copytree(EXAMPLE_ARCHIVE, dest)
        return dest

    def _assert_fails(self, root: Path, needle: str) -> None:
        errors = validate_pac.validate_pac_root(root)
        self.assertTrue(
            any(needle in e for e in errors),
            msg=f"expected {needle!r} in:\n{_joined(errors)}",
        )

    def test_valid_ro_repo_unit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._copy_archive(tmp)
            errors = validate_pac.validate_pac_root(root)
            self.assertEqual(errors, [])

    def test_valid_rw_repo_unit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._copy_archive(tmp)
            manifest = _load_manifest(root)
            for unit in manifest["units"]:
                if unit.get("standard") == "repo":
                    unit["access"] = "rw"
            _write_manifest(root, manifest)
            errors = validate_pac.validate_pac_root(root)
            self.assertEqual(errors, [])

    def test_missing_https_file_uri(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._copy_archive(tmp)
            manifest = _load_manifest(root)
            for unit in manifest["units"]:
                if unit.get("standard") == "repo":
                    unit["uri"] = "file:///tmp/some-repo"
            _write_manifest(root, manifest)
            errors = validate_pac.validate_pac_root(root)
            blob = _joined(errors)
            self.assertTrue("https://" in blob, msg=blob)
            self.assertTrue(errors)

    def test_missing_https_ssh_uri(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._copy_archive(tmp)
            manifest = _load_manifest(root)
            for unit in manifest["units"]:
                if unit.get("standard") == "repo":
                    unit["uri"] = "ssh://github.com/4jeffclark/portableagentcommons.git"
            _write_manifest(root, manifest)
            errors = validate_pac.validate_pac_root(root)
            blob = _joined(errors)
            self.assertTrue("https://" in blob, msg=blob)
            self.assertTrue(errors)

    def test_bad_access_value(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._copy_archive(tmp)
            manifest = _load_manifest(root)
            for unit in manifest["units"]:
                if unit.get("standard") == "repo":
                    unit["access"] = "write"
            _write_manifest(root, manifest)
            errors = validate_pac.validate_pac_root(root)
            blob = _joined(errors).lower()
            self.assertTrue("access" in blob, msg=_joined(errors))
            self.assertTrue(
                "ro" in blob or "rw" in blob or "enum" in blob or "not one of" in blob,
                msg=_joined(errors),
            )

    def test_undeclared_project_cross_reference(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._copy_archive(tmp)
            _write_project_repos(
                root,
                [
                    REPO_URL,
                    "https://github.com/example/undeclared",
                ],
            )
            self._assert_fails(root, "is not declared as a repo unit")

    def test_inline_repo_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._copy_archive(tmp)
            manifest = _load_manifest(root)
            for unit in manifest["units"]:
                if unit.get("standard") == "repo":
                    unit["source"] = "inline"
                    unit["path"] = "some-repo"
                    unit.pop("uri", None)
            _write_manifest(root, manifest)
            errors = validate_pac.validate_pac_root(root)
            self.assertTrue(errors, msg="inline repo unit must fail")


class PersonaUnitTests(unittest.TestCase):
    def _copy_archive(self, tmp: str) -> Path:
        dest = Path(tmp) / "pac"
        shutil.copytree(EXAMPLE_ARCHIVE, dest)
        return dest

    def test_persona_uri_to_hosted_line_is_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._copy_archive(tmp)
            manifest = _load_manifest(root)
            for unit in manifest["units"]:
                if unit.get("standard") == "persona":
                    unit["source"] = "uri"
                    unit.pop("path", None)
                    unit["uri"] = (
                        "file:///shares/example-workspace.pasw/Personas/example-persona"
                    )
                    unit["access"] = "ro"
            _write_manifest(root, manifest)
            errors = validate_pac.validate_pac_root(root)
            self.assertEqual(errors, [])

    def test_snapshot_persona_inline_validates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._copy_archive(tmp)
            path = root / "example-persona.persona" / "persona.manifest.json"
            data = json.loads(path.read_text(encoding="utf-8"))
            data["derivedFrom"] = {
                "uri": "file:///shares/example-workspace.pasw/Personas/example-persona",
                "date": "2026-12-30",
            }
            path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
            errors = validate_pac.validate_pac_root(root)
            self.assertEqual(errors, [])


class PacRootAgentsTests(unittest.TestCase):
    def test_example_archive_has_orientation_agents_md(self) -> None:
        text = (EXAMPLE_ARCHIVE / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("learn the PAC standard from <https://github.com/4jeffclark/portableagentcommons/tree/v0.2.2>", text)
        self.assertIn("follow the `AGENTS.md` of each declared PASW, PABS, and Persona unit", text)
        self.assertEqual(validate_pac.validate_pac_root(EXAMPLE_ARCHIVE), [])

    def test_pac_without_root_agents_md_stays_valid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "pac"
            shutil.copytree(EXAMPLE_ARCHIVE, root)
            (root / "AGENTS.md").unlink()
            self.assertEqual(validate_pac.validate_pac_root(root), [])

    def test_inline_units_carry_orientation(self) -> None:
        persona = (EXAMPLE_ARCHIVE / "example-persona.persona" / "AGENTS.md").read_text(encoding="utf-8")
        pack = (EXAMPLE_ARCHIVE / "hello-world.pabs" / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("persona/SPEC.md", persona)
        self.assertIn("pabs/standard/pabs-execution.md", pack)


if __name__ == "__main__":
    unittest.main()
