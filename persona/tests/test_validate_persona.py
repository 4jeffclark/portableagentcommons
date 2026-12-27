#!/usr/bin/env python3
"""Unit tests for Persona unit validation."""

from __future__ import annotations

import importlib.util
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
TEMPLATES = Path(__file__).resolve().parents[1] / "templates" / "example-persona.persona"

_SPEC = importlib.util.spec_from_file_location(
    "validate_persona", SCRIPTS / "validate-persona.py"
)
assert _SPEC is not None and _SPEC.loader is not None
validate_persona = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(validate_persona)


def _copy_template(tmp: str) -> Path:
    dest = Path(tmp) / "example-persona.persona"
    shutil.copytree(TEMPLATES, dest)
    return dest


def _joined(errors: list[str]) -> str:
    return "\n".join(errors)


class TemplateTests(unittest.TestCase):
    def test_template_validates(self) -> None:
        errors = validate_persona.validate_persona_dir(TEMPLATES)
        self.assertEqual(errors, [])

    def test_template_has_required_files(self) -> None:
        for name in ("persona.manifest.json", "SOUL.md", "IDENTITY.md"):
            self.assertTrue((TEMPLATES / name).is_file(), name)

    def test_template_has_optional_memory(self) -> None:
        self.assertTrue((TEMPLATES / "MEMORY.md").is_file())
        self.assertTrue((TEMPLATES / "memory").is_dir())

    def test_template_does_not_require_roster(self) -> None:
        self.assertFalse((TEMPLATES / "roster.csv").exists())


class NegativeTests(unittest.TestCase):
    def _assert_fails(self, root: Path, needle: str) -> None:
        errors = validate_persona.validate_persona_dir(root)
        self.assertTrue(
            any(needle in e for e in errors),
            msg=f"expected {needle!r} in:\n{_joined(errors)}",
        )

    def test_missing_soul(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _copy_template(tmp)
            (root / "SOUL.md").unlink()
            self._assert_fails(root, "missing required file SOUL.md")

    def test_missing_identity(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _copy_template(tmp)
            (root / "IDENTITY.md").unlink()
            self._assert_fails(root, "missing required file IDENTITY.md")

    def test_missing_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _copy_template(tmp)
            (root / "persona.manifest.json").unlink()
            self._assert_fails(root, "missing required file persona.manifest.json")

    def test_invalid_version(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _copy_template(tmp)
            path = root / "persona.manifest.json"
            data = json.loads(path.read_text(encoding="utf-8"))
            data["personaVersion"] = "0.1"
            path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
            errors = validate_persona.validate_persona_dir(root)
            blob = _joined(errors)
            self.assertTrue("0.2" in blob or "personaVersion" in blob, msg=blob)

    def test_forbidden_roster_at_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _copy_template(tmp)
            (root / "roster.csv").write_text(
                "participant_id,participant_name,type,platform,share_identity,owner,role\n",
                encoding="utf-8",
            )
            self._assert_fails(root, "forbidden in a Persona unit root")

    def test_instance_subdir_is_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _copy_template(tmp)
            instance = root / "owner-example.example-bot"
            instance.mkdir()
            (instance / "MEMORY.md").write_text("# MEMORY.md\n", encoding="utf-8")
            errors = validate_persona.validate_persona_dir(root)
            self.assertEqual(errors, [])

    def test_bad_memory_filename(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _copy_template(tmp)
            (root / "memory" / "notes.md").write_text("no\n", encoding="utf-8")
            self._assert_fails(root, "memory/ files must be YYYY-MM-DD.md")

    def test_cli_template_ok(self) -> None:
        self.assertEqual(validate_persona.main([]), 0)


if __name__ == "__main__":
    unittest.main()
