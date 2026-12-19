#!/usr/bin/env python3
"""Validate PASW templates, schemas, required files, and leakage guardrails."""
from __future__ import annotations

import csv
import json
import os
import re
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PASW_DIR = SCRIPT_DIR.parent
COMMONS_ROOT = PASW_DIR.parent
TEMPLATES = PASW_DIR / "templates"
SCHEMAS = PASW_DIR / "schemas"
ADAPTERS = PASW_DIR / "adapters"

PACK_SCHEMA = SCHEMAS / "pac.manifest.schema.json"
PROJECT_SCHEMA = SCHEMAS / "project.schema.json"
MANIFEST = TEMPLATES / "pac.manifest.yaml"
PROJECT_YAML = TEMPLATES / "Projects" / "example-project" / "project.yaml"
ROSTER = TEMPLATES / "roster.csv"

REQUIRED_TEMPLATE_FILES = [
    TEMPLATES / "README.md",
    TEMPLATES / "pac.manifest.yaml",
    TEMPLATES / "roster.csv",
    TEMPLATES / "AGENTS.md",
    TEMPLATES / "USER.md",
    TEMPLATES / "AGENTS.platform.template.md",
    TEMPLATES / "Projects" / "example-project" / "project.yaml",
    TEMPLATES / "Projects" / "example-project" / "AGENTS.md",
    TEMPLATES / "Projects" / "example-project" / "MEMORY.md",
    TEMPLATES / "Personas" / "AGENTS.md",
    TEMPLATES / "Personas" / "example-persona" / "SOUL.md",
    TEMPLATES / "Personas" / "example-persona" / "IDENTITY.md",
    TEMPLATES / "Personas" / "example-persona" / "AGENTS.md",
    TEMPLATES / "Templates" / "GUEST-ORIENTATION.md",
    TEMPLATES / "Setup" / "SETUP.platform.template.md",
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

LEAKAGE_SCAN_PATHS = [
    PASW_DIR / "SPEC.md",
    PASW_DIR / "README.md",
    COMMONS_ROOT / "README.md",
    COMMONS_ROOT / "SPEC.md",
    COMMONS_ROOT / "AGENTS.md",
    TEMPLATES,
    ADAPTERS,
]

LEAKAGE_NEEDLES = [
    re.compile(r"myfirstprojects\.pac", re.IGNORECASE),
    re.compile(r"AgentsProjectsShare", re.IGNORECASE),
    re.compile(r"grokbot\.001\.alfred", re.IGNORECASE),
    re.compile(r"alfred\.001", re.IGNORECASE),
    re.compile(r"\bNagsHeader\b"),
    re.compile(r"Dev/homelab"),
    re.compile(r"Dev/SysML"),
    re.compile(r"Dev/teamfoundry"),
    re.compile(r"Dev/openagentworkbench"),
    re.compile(r"4jeffclark/teamfoundry\.ai"),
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


def validate_schemas(yaml, Draft202012Validator) -> list[str]:
    errors: list[str] = []
    pack_schema = json.loads(PACK_SCHEMA.read_text(encoding="utf-8"))
    project_schema = json.loads(PROJECT_SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(pack_schema)
    Draft202012Validator.check_schema(project_schema)

    pack_validator = Draft202012Validator(pack_schema)
    project_validator = Draft202012Validator(project_schema)

    try:
        manifest = _load_yaml(MANIFEST, yaml)
    except Exception as exc:  # noqa: BLE001
        return [f"{MANIFEST}: {exc}"]
    for error in sorted(pack_validator.iter_errors(manifest), key=lambda e: list(e.path)):
        loc = ".".join(str(p) for p in error.path) or "(root)"
        errors.append(f"{MANIFEST}: {loc}: {error.message}")

    try:
        project = _load_yaml(PROJECT_YAML, yaml)
    except Exception as exc:  # noqa: BLE001
        errors.append(f"{PROJECT_YAML}: {exc}")
        return errors
    for error in sorted(project_validator.iter_errors(project), key=lambda e: list(e.path)):
        loc = ".".join(str(p) for p in error.path) or "(root)"
        errors.append(f"{PROJECT_YAML}: {loc}: {error.message}")
    return errors


def validate_roster() -> list[str]:
    errors: list[str] = []
    with ROSTER.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None:
            return [f"{ROSTER}: missing header row"]
        headers = list(reader.fieldnames)
        if headers != ROSTER_REQUIRED_COLUMNS:
            errors.append(
                f"{ROSTER}: header must be {ROSTER_REQUIRED_COLUMNS}, got {headers}"
            )
        rows = list(reader)
    if len(rows) < 2:
        errors.append(f"{ROSTER}: need at least two placeholder rows (owner + agent)")
    forbidden = {"persona_line", "instance_id"}
    if set(headers) & forbidden:
        errors.append(f"{ROSTER}: forbidden columns {sorted(set(headers) & forbidden)}")
    for i, row in enumerate(rows, start=2):
        if not (row.get("participant_id") or "").strip():
            errors.append(f"{ROSTER}: line {i}: participant_id is empty")
        if not (row.get("participant_name") or "").strip():
            errors.append(f"{ROSTER}: line {i}: participant_name is empty")
        if not (row.get("type") or "").strip():
            errors.append(f"{ROSTER}: line {i}: type is empty")
    return errors


def validate_required_files() -> list[str]:
    errors: list[str] = []
    for path in REQUIRED_TEMPLATE_FILES:
        if not path.is_file():
            errors.append(f"missing required template file: {path.relative_to(COMMONS_ROOT)}")
    return errors


def validate_leakage() -> list[str]:
    errors: list[str] = []
    for root in LEAKAGE_SCAN_PATHS:
        if not root.exists():
            errors.append(f"leakage scan path missing: {root}")
            continue
        for path in _iter_files(root):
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


def main() -> int:
    yaml, Draft202012Validator = _load_deps()
    errors: list[str] = []
    errors.extend(validate_required_files())
    errors.extend(validate_schemas(yaml, Draft202012Validator))
    errors.extend(validate_roster())
    errors.extend(validate_leakage())

    if errors:
        print("PASW validation failed:")
        for line in errors:
            print(f"  {line}")
        return 1
    print(
        "OK: PASW templates, schemas, roster, required files, and leakage guardrails"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
