#!/usr/bin/env python3
"""Validate PASW templates, schemas, required files, and leakage guardrails.

Default (no args): validate the starter kit under pasw/templates.

With a workspace root argument: validate that PASW instance (manifest, roster,
project descriptors, configurable projects.root, persona AGENTS.md rule).
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PASW_DIR = SCRIPT_DIR.parent
COMMONS_ROOT = PASW_DIR.parent
TEMPLATES = PASW_DIR / "templates"
SCHEMAS = PASW_DIR / "schemas"

PACK_SCHEMA = SCHEMAS / "pac.manifest.schema.json"
PROJECT_SCHEMA = SCHEMAS / "project.schema.json"

DEFAULT_PROJECTS_ROOT = "Projects"

REQUIRED_TEMPLATE_FILES = [
    TEMPLATES / "README.md",
    TEMPLATES / "pac.manifest.yaml",
    TEMPLATES / "roster.csv",
    TEMPLATES / "AGENTS.md",
    TEMPLATES / "USER.md",
    TEMPLATES / "AGENTS.platform.template.md",
    TEMPLATES / "AGENTS.example-bot.md",
    TEMPLATES / "AGENTS.Cursor.md",
    TEMPLATES / "Archive" / "README.md",
    TEMPLATES / "Skills" / "README.md",
    TEMPLATES / "Skills" / "Archive" / ".gitkeep",
    TEMPLATES / "Skills" / "project-startup-rescan" / "SKILL.md",
    TEMPLATES / "Skills" / "project-startup-rescan" / "references" / "platform-cursor.md",
    TEMPLATES / "Skills" / "project-startup-rescan" / "references" / "platform-example-bot.md",
    TEMPLATES / "Projects" / "example-project" / "project.yaml",
    TEMPLATES / "Projects" / "example-project" / "AGENTS.md",
    TEMPLATES / "Projects" / "example-project" / "MEMORY.md",
    TEMPLATES / "Projects" / "example-project" / "Archive" / ".gitkeep",
    TEMPLATES / "Personas" / "AGENTS.md",
    TEMPLATES / "Personas" / "example-persona" / "SOUL.md",
    TEMPLATES / "Personas" / "example-persona" / "IDENTITY.md",
    TEMPLATES / "Personas" / "example-persona" / "Archive" / ".gitkeep",
    TEMPLATES / "Personas" / "example-persona" / "example-persona.001" / "BINDING.md",
    TEMPLATES / "Personas" / "example-persona" / "example-persona.001" / "MEMORY.md",
    TEMPLATES / "Personas" / "example-persona" / "example-persona.001" / "memory" / ".gitkeep",
    TEMPLATES
    / "Personas"
    / "example-persona"
    / "example-persona.001"
    / "memory"
    / "2026-01-01.example-bot.md",
    TEMPLATES / "Templates" / "project.yaml",
    TEMPLATES / "Setup" / "SETUP.platform.template.md",
    TEMPLATES / "Setup" / "SETUP.example-bot.md",
    TEMPLATES / "Setup" / "SETUP.Cursor.md",
    TEMPLATES / "Setup" / "SYNC-LOG.md",
]

FORBIDDEN_TEMPLATE_FILES = [
    TEMPLATES / "Personas" / "example-persona" / "AGENTS.md",
]

ROSTER_REQUIRED_COLUMNS = [
    "participant_id",
    "participant_name",
    "type",
    "platform",
    "share_identity",
    "owner",
    "role",
]

ROSTER_REQUIRED_NONEMPTY = [
    "participant_id",
    "participant_name",
    "type",
    "platform",
    "share_identity",
    "role",
]

LEAKAGE_SCAN_ROOTS = [COMMONS_ROOT]
LEAKAGE_SKIP_NAMES = {"validate-pasw.py"}

LEAKAGE_NEEDLES = [
    re.compile(r"myfirstprojects\.pac", re.IGNORECASE),
    re.compile(r"AgentsProjectsShare", re.IGNORECASE),
    re.compile(r"openagentworkbench", re.IGNORECASE),
    re.compile(r"teamfoundry", re.IGNORECASE),
    re.compile(r"grokbot\.001\.alfred", re.IGNORECASE),
    re.compile(r"alfred\.001", re.IGNORECASE),
    re.compile(r"\bNagsHeader\b"),
    re.compile(r"Dev/homelab"),
    re.compile(r"Dev/SysML"),
]

# Live-looking emails; RFC 2606 example domains are allowed.
EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)
EXAMPLE_EMAIL_DOMAINS = {"example.com", "example.org", "example.net"}

SKIP_DIRS = {".git", "__pycache__"}


def _load_deps():
    try:
        import yaml  # type: ignore
        from jsonschema import Draft202012Validator  # type: ignore
    except ImportError as exc:
        raise SystemExit(
            "Missing dependencies. Install with: pip install -r pabs/standard/requirements.txt"
        ) from exc
    return yaml, Draft202012Validator


def _load_yaml(path: Path, yaml):
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path}: YAML root must be a mapping")
    return data


def _iter_files(root: Path):
    if root.is_file():
        yield root
        return
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            yield Path(dirpath) / name


def _is_example_email(addr: str) -> bool:
    domain = addr.lower().rsplit("@", 1)[-1]
    return domain in EXAMPLE_EMAIL_DOMAINS or any(
        domain.endswith("." + reserved) for reserved in EXAMPLE_EMAIL_DOMAINS
    )


def _posix(path: str) -> str:
    return path.replace("\\", "/").strip()


def _strip_slash(path: str) -> str:
    return _posix(path).rstrip("/")


def projects_root_from_manifest(manifest: dict) -> str:
    projects = manifest.get("projects")
    if isinstance(projects, dict):
        raw = projects.get("root") or DEFAULT_PROJECTS_ROOT
        return _strip_slash(str(raw))
    return DEFAULT_PROJECTS_ROOT


def path_under_root(path: str, root: str) -> bool:
    p = _strip_slash(path)
    r = _strip_slash(root)
    return p == r or p.startswith(r + "/")


def validate_json_file(path: Path, validator, label: str) -> list[str]:
    errors: list[str] = []
    try:
        import yaml  # type: ignore

        data = _load_yaml(path, yaml)
    except Exception as exc:  # noqa: BLE001
        return [f"{label}: {exc}"]
    for error in sorted(validator.iter_errors(data), key=lambda e: list(e.path)):
        loc = ".".join(str(p) for p in error.path) or "(root)"
        errors.append(f"{label}: {loc}: {error.message}")
    return errors


def validate_roster_file(path: Path, *, min_rows: int = 1) -> list[str]:
    errors: list[str] = []
    if not path.is_file():
        return [f"{path}: missing roster.csv"]
    with path.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None:
            return [f"{path}: missing header row"]
        headers = list(reader.fieldnames)
        rows = list(reader)
    if headers != ROSTER_REQUIRED_COLUMNS:
        errors.append(
            f"{path}: header must be exactly {ROSTER_REQUIRED_COLUMNS}, got {headers}"
        )
    if len(rows) < min_rows:
        errors.append(f"{path}: need at least {min_rows} data row(s)")

    ids: list[str] = []
    for i, row in enumerate(rows, start=2):
        for col in ROSTER_REQUIRED_NONEMPTY:
            if not (row.get(col) or "").strip():
                errors.append(f"{path}: line {i}: {col} is empty")
        pid = (row.get("participant_id") or "").strip()
        if pid:
            ids.append(pid)

    seen: set[str] = set()
    for i, pid in enumerate(ids):
        if pid in seen:
            errors.append(f"{path}: duplicate participant_id {pid!r}")
        seen.add(pid)
    id_set = set(ids)

    human_owners: list[str] = []
    for i, row in enumerate(rows, start=2):
        typ = (row.get("type") or "").strip()
        pid = (row.get("participant_id") or "").strip()
        owner = (row.get("owner") or "").strip()
        if typ == "Human" and (not owner or owner == pid):
            human_owners.append(pid)
        if not owner:
            if typ != "Human":
                errors.append(
                    f"{path}: line {i}: empty owner is only allowed on a Human PAC owner row"
                )
        elif owner not in id_set:
            errors.append(
                f"{path}: line {i}: owner {owner!r} is not a participant_id in this roster"
            )

    if not human_owners:
        errors.append(
            f"{path}: need at least one Human owner row "
            "(type Human with empty owner, or owner equal to participant_id)"
        )
    return errors


def validate_persona_agents_md(workspace: Path) -> list[str]:
    errors: list[str] = []
    personas = workspace / "Personas"
    if not personas.is_dir():
        return errors
    allowed = (personas / "AGENTS.md").resolve()
    for path in personas.rglob("AGENTS.md"):
        if path.resolve() != allowed:
            errors.append(
                f"{path}: AGENTS.md is forbidden inside a persona line or instance folder"
            )
    return errors


def validate_workspace(
    workspace: Path,
    yaml,
    Draft202012Validator,
    *,
    kit_mode: bool,
) -> list[str]:
    errors: list[str] = []
    pack_schema = json.loads(PACK_SCHEMA.read_text(encoding="utf-8"))
    project_schema = json.loads(PROJECT_SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(pack_schema)
    Draft202012Validator.check_schema(project_schema)
    pack_validator = Draft202012Validator(pack_schema)
    project_validator = Draft202012Validator(project_schema)

    manifest_path = workspace / "pac.manifest.yaml"
    if not manifest_path.is_file():
        return [f"{manifest_path}: missing pac.manifest.yaml"]

    errors.extend(
        validate_json_file(manifest_path, pack_validator, str(manifest_path))
    )
    try:
        manifest = _load_yaml(manifest_path, yaml)
    except Exception as exc:  # noqa: BLE001
        errors.append(f"{manifest_path}: {exc}")
        return errors

    if manifest.get("kind") == "pasw-workspace":
        root_name = projects_root_from_manifest(manifest)
        projects = manifest.get("projects") or {}
        items = projects.get("items") if isinstance(projects, dict) else []
        if not isinstance(items, list):
            errors.append(f"{manifest_path}: projects.items must be a list")
            items = []
        for i, item in enumerate(items):
            if not isinstance(item, dict):
                errors.append(f"{manifest_path}: projects.items[{i}] must be a mapping")
                continue
            item_path = str(item.get("path") or "")
            descriptor = str(item.get("descriptor") or "")
            if item_path and not path_under_root(item_path, root_name):
                errors.append(
                    f"{manifest_path}: projects.items[{i}].path {item_path!r} "
                    f"is not under projects.root {root_name!r}"
                )
            if descriptor and not path_under_root(descriptor, root_name):
                errors.append(
                    f"{manifest_path}: projects.items[{i}].descriptor {descriptor!r} "
                    f"is not under projects.root {root_name!r}"
                )
            if descriptor:
                desc_path = workspace / descriptor
                if not desc_path.is_file():
                    errors.append(
                        f"{manifest_path}: projects.items[{i}] descriptor missing: {descriptor}"
                    )
                else:
                    errors.extend(
                        validate_json_file(
                            desc_path, project_validator, str(desc_path)
                        )
                    )

        platforms = manifest.get("platforms")
        if isinstance(platforms, list):
            for i, platform in enumerate(platforms):
                if not isinstance(platform, dict):
                    continue
                for key in ("adapter", "setup"):
                    rel = str(platform.get(key) or "")
                    if rel and not (workspace / rel).is_file():
                        errors.append(
                            f"{manifest_path}: platforms[{i}].{key} missing: {rel}"
                        )

        behaviors = manifest.get("behaviors")
        items = behaviors.get("items") if isinstance(behaviors, dict) else []
        if isinstance(items, list):
            for i, item in enumerate(items):
                if not isinstance(item, dict):
                    continue
                rel = str(item.get("path") or "")
                if rel and not (workspace / rel).exists():
                    errors.append(
                        f"{manifest_path}: behaviors.items[{i}].path missing: {rel}"
                    )

        containers = projects.get("containers") if isinstance(projects, dict) else []
        if isinstance(containers, list):
            for i, container in enumerate(containers):
                if not isinstance(container, dict):
                    continue
                cpath = str(container.get("path") or "")
                if cpath and not path_under_root(cpath, root_name):
                    errors.append(
                        f"{manifest_path}: projects.containers[{i}].path {cpath!r} "
                        f"is not under projects.root {root_name!r}"
                    )

    roster_path = workspace / "roster.csv"
    errors.extend(
        validate_roster_file(roster_path, min_rows=2 if kit_mode else 1)
    )
    errors.extend(validate_persona_agents_md(workspace))

    if kit_mode:
        template_project = workspace / "Templates" / "project.yaml"
        if template_project.is_file():
            errors.extend(
                validate_json_file(
                    template_project, project_validator, str(template_project)
                )
            )
    return errors


def validate_required_files() -> list[str]:
    errors: list[str] = []
    for path in REQUIRED_TEMPLATE_FILES:
        if not path.is_file():
            errors.append(
                f"missing required template file: {path.relative_to(COMMONS_ROOT)}"
            )
    for path in FORBIDDEN_TEMPLATE_FILES:
        if path.exists():
            errors.append(
                f"forbidden template file present: {path.relative_to(COMMONS_ROOT)}"
            )
    return errors


def validate_leakage() -> list[str]:
    errors: list[str] = []
    for root in LEAKAGE_SCAN_ROOTS:
        if not root.exists():
            errors.append(f"leakage scan path missing: {root}")
            continue
        for path in _iter_files(root):
            if path.name in LEAKAGE_SKIP_NAMES:
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            rel = path.relative_to(COMMONS_ROOT)
            for needle in LEAKAGE_NEEDLES:
                if needle.search(text):
                    errors.append(f"{rel}: live-instance leakage ({needle.pattern})")
            for match in EMAIL_RE.findall(text):
                if not _is_example_email(match):
                    errors.append(f"{rel}: non-example email {match}")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate PASW templates or a workspace root."
    )
    parser.add_argument(
        "workspace",
        nargs="?",
        default=None,
        help=(
            "PASW workspace root (pac.manifest.yaml, roster.csv, project trees). "
            "Omit to validate the starter kit under pasw/templates."
        ),
    )
    args = parser.parse_args(argv)

    yaml, Draft202012Validator = _load_deps()
    errors: list[str] = []
    kit_mode = args.workspace is None
    workspace = TEMPLATES if kit_mode else Path(args.workspace).resolve()

    if not workspace.is_dir():
        print(f"PASW validation failed:\n  {workspace}: not a directory")
        return 1

    if kit_mode:
        errors.extend(validate_required_files())
        errors.extend(validate_leakage())

    errors.extend(
        validate_workspace(
            workspace, yaml, Draft202012Validator, kit_mode=kit_mode
        )
    )

    if errors:
        print("PASW validation failed:")
        for line in errors:
            print(f"  {line}")
        return 1
    if kit_mode:
        print(
            "OK: PASW templates, schemas, roster, required files, and leakage guardrails"
        )
    else:
        print(f"OK: PASW workspace {workspace}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
