#!/usr/bin/env python3
"""Unit tests for PASW workspace validation, including negative MUST cases."""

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
    TEMPLATES / "Personas" / "example-persona" / "owner-example.example-bot"
)
PASW_SCHEMA = SCHEMAS / "pasw.manifest.schema.json"
PROJECT_SCHEMA = SCHEMAS / "project.schema.json"


def _deps():
    return validate_pasw._load_deps()


def _validate_dir(workspace: Path, *, kit_mode: bool = False) -> list[str]:
    yaml, Draft202012Validator = _deps()
    return validate_pasw.validate_workspace(
        workspace, yaml, Draft202012Validator, kit_mode=kit_mode
    )


def _joined(errors: list[str]) -> str:
    return "\n".join(errors)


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
        return dest

    def test_valid_instance_folder_with_only_state_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            instance = (
                workspace
                / "Personas"
                / "example-persona"
                / "owner-example.example-bot"
            )
            (instance / "REQUISITIONS.md").write_text(
                "# REQUISITIONS.md\n\n- (none yet)\n", encoding="utf-8"
            )
            names = {path.name for path in instance.iterdir()}
            self.assertEqual(
                names,
                {"MEMORY.md", "memory", "REQUISITIONS.md"},
            )
            errors = _validate_dir(workspace)
            self.assertEqual(errors, [])

    def test_missing_memory_md_is_invalid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            (
                workspace
                / "Personas"
                / "example-persona"
                / "owner-example.example-bot"
                / "MEMORY.md"
            ).unlink()
            errors = _validate_dir(workspace)
            self.assertTrue(any("missing MEMORY.md" in e for e in errors), errors)


class SchemaSlimTests(unittest.TestCase):
    def test_manifest_rejects_personas_property(self) -> None:
        yaml, Draft202012Validator = _deps()
        schema = json.loads(PASW_SCHEMA.read_text(encoding="utf-8"))
        validator = Draft202012Validator(schema)
        manifest = json.loads(
            (TEMPLATES / "pasw.manifest.json").read_text(encoding="utf-8")
        )
        manifest["personas"] = {"lines": []}
        messages = [error.message for error in validator.iter_errors(manifest)]
        self.assertTrue(
            any("additional properties" in message.lower() for message in messages),
            msg=messages,
        )

    def test_project_rejects_id_property(self) -> None:
        yaml, Draft202012Validator = _deps()
        schema = json.loads(PROJECT_SCHEMA.read_text(encoding="utf-8"))
        validator = Draft202012Validator(schema)
        project = json.loads(
            (TEMPLATES / "Projects" / "example-project" / "project.json").read_text(
                encoding="utf-8"
            )
        )
        project["id"] = "example-project"
        messages = [error.message for error in validator.iter_errors(project)]
        self.assertTrue(
            any("additional properties" in message.lower() for message in messages),
            msg=messages,
        )


class NegativeMustTests(unittest.TestCase):
    def _copy_kit(self, tmp: str) -> Path:
        dest = Path(tmp) / "workspace"
        shutil.copytree(TEMPLATES, dest)
        return dest

    def _assert_fails(self, workspace: Path, needle: str) -> None:
        errors = _validate_dir(workspace)
        self.assertTrue(
            any(needle in e for e in errors),
            msg=f"expected {needle!r} in:\n{_joined(errors)}",
        )

    def test_missing_agents_md(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            (workspace / "AGENTS.md").unlink()
            self._assert_fails(workspace, "missing required root file AGENTS.md")

    def test_missing_user_md(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            (workspace / "USER.md").unlink()
            self._assert_fails(workspace, "missing required root file USER.md")

    def test_missing_archive_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            shutil.rmtree(workspace / "Archive")
            self._assert_fails(workspace, "missing required root folder Archive/")

    def test_missing_skills_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            shutil.rmtree(workspace / "Skills")
            self._assert_fails(workspace, "missing required root folder Skills/")

    def test_missing_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            (workspace / "pasw.manifest.json").unlink()
            self._assert_fails(workspace, "missing required root file pasw.manifest.json")

    def test_missing_roster(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            (workspace / "roster.csv").unlink()
            self._assert_fails(workspace, "missing required root file roster.csv")

    def test_missing_access_scope(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            data = json.loads((workspace / "pasw.manifest.json").read_text(encoding="utf-8"))
            data["access"].pop("scope", None)
            (workspace / "pasw.manifest.json").write_text(
                json.dumps(data, indent=2) + "\n", encoding="utf-8"
            )
            errors = _validate_dir(workspace)
            blob = _joined(errors)
            self.assertTrue(
                "access.scope" in blob or "'scope' is a required property" in blob,
                msg=blob,
            )

    def test_missing_access_roster(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            data = json.loads((workspace / "pasw.manifest.json").read_text(encoding="utf-8"))
            data["access"].pop("roster", None)
            (workspace / "pasw.manifest.json").write_text(
                json.dumps(data, indent=2) + "\n", encoding="utf-8"
            )
            errors = _validate_dir(workspace)
            blob = _joined(errors)
            self.assertTrue(
                "access.roster" in blob or "'roster' is a required property" in blob,
                msg=blob,
            )

    def test_forbidden_root_platform_folder(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            (workspace / "platform").mkdir()
            self._assert_fails(workspace, "forbidden root folder platform/")

    def test_forbidden_root_project_folder(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            (workspace / "project").mkdir()
            self._assert_fails(workspace, "forbidden root folder project/")

    def test_totrash_anywhere(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            (workspace / "Archive" / "_ToTrash").mkdir()
            self._assert_fails(workspace, "_ToTrash is forbidden")

    def test_forbidden_filename_character(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            (workspace / "Archive" / "bad:name.md").write_text("x\n", encoding="utf-8")
            self._assert_fails(workspace, "forbidden character in file name")

    def test_project_missing_agents_md(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            (
                workspace / "Projects" / "example-project" / "AGENTS.md"
            ).unlink()
            self._assert_fails(workspace, "project folder missing AGENTS.md")

    def test_project_missing_archive(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            shutil.rmtree(workspace / "Projects" / "example-project" / "Archive")
            self._assert_fails(workspace, "project folder missing Archive/")

    def test_project_missing_project_yaml(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            (
                workspace / "Projects" / "example-project" / "project.json"
            ).unlink()
            self._assert_fails(workspace, "project folder missing project.json")

    def test_project_yaml_missing_title(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            path = workspace / "Projects" / "example-project" / "project.json"
            path.write_text(
                json.dumps({"sensitivity": "standard", "repos": []}, indent=2) + "\n",
                encoding="utf-8",
            )
            errors = _validate_dir(workspace)
            blob = _joined(errors)
            self.assertTrue("title" in blob, msg=blob)

    def test_empty_projects_root_is_valid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            shutil.rmtree(workspace / "Projects")
            (workspace / "Projects").mkdir()
            errors = _validate_dir(workspace)
            self.assertEqual(errors, [])

    def test_omitted_projects_root_is_valid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            shutil.rmtree(workspace / "Projects")
            errors = _validate_dir(workspace)
            self.assertEqual(errors, [])

    def test_project_repos_empty_is_valid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            path = workspace / "Projects" / "example-project" / "project.json"
            path.write_text(
                json.dumps(
                    {
                        "title": "Example Project",
                        "sensitivity": "standard",
                        "repos": [],
                    },
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
            errors = _validate_dir(workspace)
            self.assertEqual(errors, [])

    def test_project_repos_https_without_pac_is_valid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            path = workspace / "Projects" / "example-project" / "project.json"
            path.write_text(
                json.dumps(
                    {
                        "title": "Example Project",
                        "sensitivity": "standard",
                        "repos": [
                            "https://github.com/4jeffclark/portableagentcommons"
                        ],
                    },
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
            errors = _validate_dir(workspace)
            self.assertEqual(errors, [])

    def test_project_repos_missing_https(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            path = workspace / "Projects" / "example-project" / "project.json"
            path.write_text(
                json.dumps(
                    {
                        "title": "Example Project",
                        "sensitivity": "standard",
                        "repos": ["ssh://github.com/example/repo.git"],
                    },
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
            errors = _validate_dir(workspace)
            blob = _joined(errors)
            self.assertTrue("https://" in blob, msg=blob)

    def test_legacy_repo_null_is_valid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            path = workspace / "Projects" / "example-project" / "project.json"
            path.write_text(
                json.dumps(
                    {
                        "title": "Example Project",
                        "sensitivity": "standard",
                        "repo": None,
                    },
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
            errors = _validate_dir(workspace)
            self.assertEqual(errors, [])

    def test_legacy_repo_https_is_valid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            path = workspace / "Projects" / "example-project" / "project.json"
            path.write_text(
                json.dumps(
                    {
                        "title": "Example Project",
                        "sensitivity": "standard",
                        "repo": "https://github.com/4jeffclark/portableagentcommons",
                    },
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
            errors = _validate_dir(workspace)
            self.assertEqual(errors, [])

    def test_legacy_repo_slug_is_invalid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            path = workspace / "Projects" / "example-project" / "project.json"
            path.write_text(
                json.dumps(
                    {
                        "title": "Example Project",
                        "sensitivity": "standard",
                        "repo": "4jeffclark/portableagentcommons",
                    },
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
            self._assert_fails(workspace, "not a full https:// URL")

    def test_undeclared_project_cross_reference(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            pac = dest / "pac"
            pac.mkdir()
            workspace = pac / "workspace"
            shutil.copytree(TEMPLATES, workspace)
            (pac / "pac.manifest.json").write_text(
                json.dumps(
                    {
                        "pacVersion": "0.2",
                        "kind": "pac",
                        "name": "Test PAC",
                        "units": [
                            {
                                "standard": "pasw",
                                "id": "workspace",
                                "source": "inline",
                                "path": "workspace",
                                "access": "rw",
                            }
                        ],
                    },
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
            path = workspace / "Projects" / "example-project" / "project.json"
            path.write_text(
                json.dumps(
                    {
                        "title": "Example Project",
                        "sensitivity": "standard",
                        "repos": [
                            "https://github.com/example/undeclared"
                        ],
                    },
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
            self._assert_fails(workspace, "is not declared as a repo unit")

    def test_project_level_skills_forbidden(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            (
                workspace / "Projects" / "example-project" / "Skills"
            ).mkdir()
            self._assert_fails(workspace, "Skills/ is allowed only at the storage root")

    def test_persona_level_skills_forbidden(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            (
                workspace / "Personas" / "example-persona" / "Skills"
            ).mkdir()
            self._assert_fails(workspace, "Skills/ is forbidden under a persona line")

    def test_persona_instance_must_match_participant_id(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            bad = workspace / "Personas" / "example-persona" / "example-persona.001"
            shutil.copytree(
                workspace
                / "Personas"
                / "example-persona"
                / "owner-example.example-bot",
                bad,
            )
            self._assert_fails(workspace, "must match an exact participant_id")

    def test_instance_binding_md_forbidden(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            (
                workspace
                / "Personas"
                / "example-persona"
                / "owner-example.example-bot"
                / "BINDING.md"
            ).write_text("no\n", encoding="utf-8")
            self._assert_fails(workspace, "forbidden in a persona instance folder")

    def test_instance_user_md_forbidden(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            (
                workspace
                / "Personas"
                / "example-persona"
                / "owner-example.example-bot"
                / "USER.md"
            ).write_text("no\n", encoding="utf-8")
            self._assert_fails(workspace, "forbidden in a persona instance folder")

    def test_skill_missing_version(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            path = workspace / "Skills" / "project-startup-rescan" / "SKILL.md"
            text = path.read_text(encoding="utf-8")
            text = text.replace('  version: "1.3"\n', "")
            path.write_text(text, encoding="utf-8")
            self._assert_fails(workspace, "metadata.version must be x.y")

    def test_skill_missing_portability(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            path = workspace / "Skills" / "project-startup-rescan" / "SKILL.md"
            text = path.read_text(encoding="utf-8")
            text = text.replace("  portability: core\n", "")
            path.write_text(text, encoding="utf-8")
            self._assert_fails(workspace, "metadata.portability must be core or platform")

    def test_skill_missing_scope(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            path = workspace / "Skills" / "project-startup-rescan" / "SKILL.md"
            text = path.read_text(encoding="utf-8")
            text = text.replace("  scope: global\n", "")
            path.write_text(text, encoding="utf-8")
            self._assert_fails(workspace, "metadata.scope must be global")

    def test_root_agents_names_platform(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            path = workspace / "AGENTS.md"
            path.write_text(path.read_text(encoding="utf-8") + "\nGrok Build\n", encoding="utf-8")
            self._assert_fails(workspace, "must not name specific AI platform Grok Build")

    def test_root_agents_names_gemini(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            path = workspace / "AGENTS.md"
            path.write_text(path.read_text(encoding="utf-8") + "\nGemini\n", encoding="utf-8")
            self._assert_fails(workspace, "must not name specific AI platform Gemini")

    def test_root_agents_forbidden_platforms_include_gemini(self) -> None:
        names = [name for name, _ in validate_pasw.ROOT_AGENTS_FORBIDDEN_PLATFORMS]
        self.assertIn("Gemini", names)

    def test_root_agents_missing_precedence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            path = workspace / "AGENTS.md"
            text = path.read_text(encoding="utf-8").replace("Precedence", "Ranking")
            path.write_text(text, encoding="utf-8")
            self._assert_fails(workspace, "missing required section: precedence")

    def test_root_agents_missing_start_order(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            path = workspace / "AGENTS.md"
            text = path.read_text(encoding="utf-8").replace(
                "How agents should start", "Startup"
            )
            path.write_text(text, encoding="utf-8")
            self._assert_fails(workspace, "missing required section: start order")

    def test_root_agents_missing_irreversible_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            path = workspace / "AGENTS.md"
            text = path.read_text(encoding="utf-8").replace(
                "Irreversible-action approval", "Approval"
            )
            path.write_text(text, encoding="utf-8")
            self._assert_fails(
                workspace, "missing required section: irreversible-action approval gate"
            )

    def test_root_agents_missing_pac_sovereignty(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            path = workspace / "AGENTS.md"
            text = path.read_text(encoding="utf-8").replace(
                "PAC sovereignty", "Workspace isolation"
            )
            path.write_text(text, encoding="utf-8")
            self._assert_fails(workspace, "missing required section: PAC sovereignty")

    def test_agent_platform_not_in_manifest_platforms(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            data = json.loads((workspace / "pasw.manifest.json").read_text(encoding="utf-8"))
            data["platforms"] = ["grokbuild"]
            (workspace / "pasw.manifest.json").write_text(
                json.dumps(data, indent=2) + "\n", encoding="utf-8"
            )
            self._assert_fails(workspace, "is not listed in pasw.manifest.json platforms")

    def test_two_pac_owners_fail_workspace(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            roster = workspace / "roster.csv"
            extra = (
                "other-owner,Other,Human,human,other@example.com,,PASW Owner\n"
            )
            roster.write_text(roster.read_text(encoding="utf-8") + extra, encoding="utf-8")
            self._assert_fails(workspace, "exactly one PASW Owner")

    def test_sync_owner_not_on_roster(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = self._copy_kit(tmp)
            path = workspace / "Setup" / "SYNC-LOG.md"
            text = path.read_text(encoding="utf-8").replace(
                "`owner-example.example-bot`", "`missing.agent`"
            )
            path.write_text(text, encoding="utf-8")
            self._assert_fails(workspace, "is not a participant_id on roster.csv")


class OrientationTests(unittest.TestCase):
    def _copy_kit(self, tmp: str) -> Path:
        dest = Path(tmp) / "workspace"
        shutil.copytree(TEMPLATES, dest)
        return dest

    def test_kit_carries_orientation_after_roster_check(self) -> None:
        self.assertEqual(validate_pasw.orientation_warnings(TEMPLATES), [])
        root = (TEMPLATES / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("2. Read `roster.csv`", root)
        self.assertIn("3. Before continuing, learn the PASW standard", root)
        self.assertIn("https://github.com/4jeffclark/portableagentcommons/tree/v0.2.2", root)
        self.assertIn("pasw/SPEC.md", root)
        self.assertIn("Reference access and provenance", root)

    def test_hosted_line_agents_md_is_forbidden(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = self._copy_kit(tmp)
            (ws / "Personas" / "example-persona" / "AGENTS.md").write_text(
                "# AGENTS.md\n", encoding="utf-8"
            )
            errors = _validate_dir(ws)
            self.assertTrue(
                any("forbidden inside a persona line" in e for e in errors),
                msg=_joined(errors),
            )

    def test_workspace_without_orientation_step_or_rule13_stays_valid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = self._copy_kit(tmp)
            path = ws / "AGENTS.md"
            lines = [
                line
                for line in path.read_text(encoding="utf-8").splitlines()
                if "Before continuing, learn the PASW standard" not in line
                and "Reference access and provenance" not in line
            ]
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            self.assertEqual(_validate_dir(ws), [])
            warnings = validate_pasw.orientation_warnings(ws)
            self.assertEqual(len(warnings), 2, msg=_joined(warnings))

    def test_legacy_raw_orientation_link_remains_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = self._copy_kit(tmp)
            path = ws / "AGENTS.md"
            text = path.read_text(encoding="utf-8").replace(
                "https://github.com/4jeffclark/portableagentcommons/tree/v0.2.2",
                "https://raw.githubusercontent.com/4jeffclark/portableagentcommons/v0.2.1/pasw/SPEC.md",
            )
            path.write_text(text, encoding="utf-8")
            self.assertEqual(validate_pasw.orientation_warnings(ws), [])


if __name__ == "__main__":
    unittest.main()
