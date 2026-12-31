#!/usr/bin/env python3
"""Validate a Persona unit (persona.manifest.json plus required files)."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PERSONA_DIR = SCRIPT_DIR.parent
COMMONS_ROOT = PERSONA_DIR.parent
SCHEMAS = PERSONA_DIR / "schemas"
TEMPLATES = PERSONA_DIR / "templates"
MANIFEST_SCHEMA = SCHEMAS / "persona.manifest.schema.json"
MANIFEST_NAME = "persona.manifest.json"

REQUIRED_FILES = [MANIFEST_NAME, "SOUL.md", "IDENTITY.md"]
OPTIONAL_FILES = {"MEMORY.md", "AGENTS.md"}
OPTIONAL_DIRS = {"memory", "Archive"}
SNAPSHOT_ALLOWED_DIRS = {"memory", "Archive"}
DAY_NOTE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}\.md$")
SKIP_NAMES = {".gitkeep", ".gitignore"}

SKIP_DIRS = {
    ".git",
    "__pycache__",
    ".venv",
    "venv",
    "node_modules",
    ".pytest_cache",
    ".mypy_cache",
    ".tox",
    ".cursor",
}

FORBIDDEN_ROOT_NAMES = {"USER.md", "BINDING.md", "roster.csv"}


def _load_deps():
    try:
        from jsonschema import Draft202012Validator  # type: ignore
    except ImportError as exc:
        raise SystemExit(
            "Missing dependencies. Install with: pip install -r pabs/standard/requirements.txt"
        ) from exc
    return Draft202012Validator


def _load_json(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path}: JSON root must be an object")
    return data


def validate_persona_dir(root: Path) -> list[str]:
    """Validate one Persona unit directory. Extra subdirectories are allowed (PASW instance folders)."""
    errors: list[str] = []
    Draft202012Validator = _load_deps()

    if not root.is_dir():
        return [f"{root}: not a directory"]

    for name in REQUIRED_FILES:
        path = root / name
        if not path.is_file():
            errors.append(f"{path}: missing required file {name}")

    for name in FORBIDDEN_ROOT_NAMES:
        path = root / name
        if path.exists():
            errors.append(f"{path}: forbidden in a Persona unit root")

    manifest_path = root / MANIFEST_NAME
    if not manifest_path.is_file():
        return errors

    try:
        schema = json.loads(MANIFEST_SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        data = _load_json(manifest_path)
    except Exception as exc:  # noqa: BLE001
        errors.append(f"{manifest_path}: {exc}")
        return errors

    for error in sorted(validator.iter_errors(data), key=lambda e: list(e.path)):
        loc = ".".join(str(p) for p in error.path) or "(root)"
        errors.append(f"{manifest_path}: {loc}: {error.message}")

    if isinstance(data.get("derivedFrom"), dict):
        for child in sorted(p for p in root.iterdir() if p.is_dir()):
            if child.name.startswith(".") or child.name in SKIP_DIRS:
                continue
            if child.name not in SNAPSHOT_ALLOWED_DIRS:
                errors.append(
                    f"{child}: snapshot units may hold only memory/ and Archive/ "
                    "beside the required line files (no participant instance folders)"
                )

    memory_dir = root / "memory"
    if memory_dir.is_dir():
        for entry in sorted(memory_dir.iterdir()):
            if entry.name.startswith(".") or entry.name in SKIP_NAMES:
                continue
            if entry.is_file() and not DAY_NOTE_RE.fullmatch(entry.name):
                errors.append(
                    f"{entry}: memory/ files must be YYYY-MM-DD.md (or .gitkeep)"
                )

    return errors


def validate_required_template_files() -> list[str]:
    errors: list[str] = []
    template = TEMPLATES / "example-persona.persona"
    if not template.is_dir():
        return [f"missing persona template: {template}"]
    errors.extend(validate_persona_dir(template))
    if not (template / "MEMORY.md").is_file():
        errors.append(f"{template / 'MEMORY.md'}: template should include bundled MEMORY.md")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate a Persona unit directory.")
    parser.add_argument(
        "persona",
        nargs="?",
        default=None,
        help=(
            "Persona unit root (persona.manifest.json, SOUL.md, IDENTITY.md). "
            "Omit to validate persona/templates/example-persona.persona."
        ),
    )
    args = parser.parse_args(argv)

    if args.persona is None:
        errors = validate_required_template_files()
        label = "persona template"
        root = TEMPLATES / "example-persona.persona"
    else:
        root = Path(args.persona).resolve()
        errors = validate_persona_dir(root)
        label = str(root)

    if root.is_dir() and not (root / "AGENTS.md").is_file():
        print(f"Warning: {root / 'AGENTS.md'}: recommended orientation file is missing", file=sys.stderr)
    if errors:
        print("Persona validation failed:")
        for line in errors:
            print(f"  {line}")
        return 1
    print(f"OK: Persona unit {label}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
