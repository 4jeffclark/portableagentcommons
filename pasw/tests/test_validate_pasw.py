#!/usr/bin/env python3
"""Unit tests for PASW workspace validation, including persona instance state."""

from __future__ import annotations

import importlib.util
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
SCHEMAS = Path(__file__).resolve().parents[1] / "schemas"
TEMPLATES = Path(__file__).resolve().parents[1] / "templates"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

_SPEC = importlib.util.spec_from_file_location(
    "validate_pasw", SCRIPTS / "validate-pasw.py"
)
assert _SPEC is not None and _SPEC.loader is not None
validate_pasw = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(validate_pasw)

INSTANCE = (
    TEMPLATES / "Personas" / "example-persona" / "example-persona.001"
)
PACK_SCHEMA = SCHEMAS / "pac.manifest.schema.json"


def _deps():
    return validate_pasw._load_deps()


def _validate_dir(workspace: Path, *, kit_mode: bool = False) -> list[str]:
    yaml, Draft202012Validator = _deps()
    return validate_pasw.validate_workspace(
        workspace, yaml, Draft202012Validator, kit_mode=kit_mode
    )


class TemplateInstanceStateTests(unittest.TestCase):
    def test_kit_instance_folder_is_state_only(self) -> None:
        self.assertTrue((INSTANCE / "MEMORY.md").is_file())
        self.assertTrue((INSTANCE / "memory").is_dir())
        names = {path.name for path in INSTANCE.iterdir()}
        self.assertNotIn("BINDING.md", names)
        self.assertIn("MEMORY.md", names)
        self.assertIn("memory", names)

    def test_binding_md_is_forbidden_in_templates_not_required(self) -> None:
        required = {path.name for path in validate_pasw.REQUIRED_TEMPLATE_FILES}
        forbidden = {path.name for path in validate_pasw.FORBIDDEN_TEMPLATE_FILES}
        self.assertNotIn("BINDING.md", required)
        self.assertIn("BINDING.md", forbidden)
        self.assertIn("MEMORY.md", required)

    def test_kit_workspace_validates_without_binding_md(self) -> None:
        errors = _validate_dir(TEMPLATES, kit_mode=True)
        self.assertEqual(errors, [])
        self.assertFalse((INSTANCE / "BINDING.md").exists())


class WorkspaceInstanceStateTests(unittest.TestCase):
    def _copy_kit(self, tmp: str) -> Path:
        dest = Path(tmp) / "workspace"
        shutil.copytree(TEMPLATES, dest)
        self.assertFalse(
            (
                dest
                / "Personas"
                / "example-persona"
                / "example-persona.001"
                / "BINDING.md"
            ).exists()
        )
        return dest

    def test_valid_instance_folder_with_only_state_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            instance = (
                workspace
                / "Personas"
                / "example-persona"
                / "example-persona.001"
            )
            (instance / "REQUISITIONS.md").write_text(
                "# REQUISITIONS.md\n\n- (none yet)\n", encoding="utf-8"
            )
            names = {path.name for path in instance.iterdir()}
            self.assertEqual(
                names,
                {"MEMORY.md", "memory", "REQUISITIONS.md"},
            )
            self.assertNotIn("BINDING.md", names)
            errors = _validate_dir(workspace)
            self.assertEqual(errors, [])

    def test_missing_memory_md_is_invalid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            (
                workspace
                / "Personas"
                / "example-persona"
                / "example-persona.001"
                / "MEMORY.md"
            ).unlink()
            errors = _validate_dir(workspace)
            self.assertTrue(any("missing MEMORY.md" in e for e in errors))


class SchemaBindingFieldTests(unittest.TestCase):
    def test_persona_instance_rejects_binding_property(self) -> None:
        yaml, Draft202012Validator = _deps()
        schema = json.loads(PACK_SCHEMA.read_text(encoding="utf-8"))
        validator = Draft202012Validator(schema)
        manifest = yaml.safe_load(
            (TEMPLATES / "pac.manifest.yaml").read_text(encoding="utf-8")
        )
        instance = manifest["personas"]["lines"][0]["instances"][0]
        instance["binding"] = (
            "Personas/example-persona/example-persona.001/BINDING.md"
        )
        messages = [error.message for error in validator.iter_errors(manifest)]
        self.assertTrue(
            any(
                "binding" in message.lower()
                or "additional properties" in message.lower()
                for message in messages
            ),
            msg=messages,
        )


if __name__ == "__main__":
    unittest.main()
