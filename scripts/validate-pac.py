#!/usr/bin/env python3
"""Validate a PAC root (pac.manifest.json) and dispatch to member-standard validators."""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
COMMONS_ROOT = SCRIPT_DIR.parent
PAC_SCHEMA = COMMONS_ROOT / "schemas" / "pac.manifest.schema.json"
MANIFEST_NAME = "pac.manifest.json"

FIRST_PARTY = {"persona", "pasw", "pabs"}
PABS_ALWAYS_RO = "pabs"
REPO_STANDARD = "repo"


def _load_deps():
    try:
        from jsonschema import Draft202012Validator  # type: ignore
    except ImportError as exc:
        raise SystemExit(
            "Missing dependencies. Install with: pip install -r pabs/standard/requirements.txt"
        ) from exc
    return Draft202012Validator


def _load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _load_json(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path}: JSON root must be an object")
    return data


def _posix_rel(path: str) -> str:
    return path.replace("\\", "/").strip().lstrip("/")


def _dispatch_inline(
    standard: str,
    unit_root: Path,
    *,
    declared_repo_identities: set[str] | None = None,
    pac_label: str | None = None,
) -> list[str]:
    errors: list[str] = []
    if standard == "persona":
        persona = _load_module(
            COMMONS_ROOT / "persona" / "scripts" / "validate-persona.py",
            "validate_persona",
        )
        errors.extend(persona.validate_persona_dir(unit_root))
    elif standard == "pasw":
        pasw = _load_module(
            COMMONS_ROOT / "pasw" / "scripts" / "validate-pasw.py",
            "validate_pasw",
        )
        yaml, Draft202012Validator = pasw._load_deps()
        errors.extend(
            pasw.validate_workspace(
                unit_root,
                yaml,
                Draft202012Validator,
                kit_mode=False,
                declared_repo_identities=declared_repo_identities,
                pac_label=pac_label,
            )
        )
    elif standard == "pabs":
        pabs = _load_module(
            COMMONS_ROOT / "pabs" / "standard" / "validate-manifests.py",
            "validate_pabs_manifests",
        )
        errors.extend(pabs.validate_pack_tree(unit_root))
    return errors


def validate_pac_root(root: Path) -> list[str]:
    errors: list[str] = []
    Draft202012Validator = _load_deps()
    if not root.is_dir():
        return [f"{root}: not a directory"]

    manifest_path = root / MANIFEST_NAME
    if not manifest_path.is_file():
        return [f"{manifest_path}: missing {MANIFEST_NAME}"]

    try:
        schema = json.loads(PAC_SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        manifest = _load_json(manifest_path)
    except Exception as exc:  # noqa: BLE001
        return [f"{manifest_path}: {exc}"]

    for error in sorted(validator.iter_errors(manifest), key=lambda e: list(e.path)):
        loc = ".".join(str(p) for p in error.path) or "(root)"
        errors.append(f"{manifest_path}: {loc}: {error.message}")
    if errors:
        return errors

    units = manifest.get("units") or []
    pasw = _load_module(
        COMMONS_ROOT / "pasw" / "scripts" / "validate-pasw.py",
        "validate_pasw",
    )
    declared_repo_identities = pasw.repo_identities_from_pac(manifest)
    pac_label = str(manifest_path)
    seen_ids: set[str] = set()
    for i, unit in enumerate(units):
        if not isinstance(unit, dict):
            continue
        label = f"{manifest_path}: units[{i}]"
        standard = str(unit.get("standard") or "").strip()
        unit_id = str(unit.get("id") or "").strip()
        source = str(unit.get("source") or "").strip()
        access = str(unit.get("access") or "").strip()

        if unit_id:
            if unit_id in seen_ids:
                errors.append(f"{label}: duplicate unit id {unit_id!r}")
            seen_ids.add(unit_id)

        if standard == PABS_ALWAYS_RO and access != "ro":
            errors.append(
                f"{label}: PABS units must declare access \"ro\" "
                "(PABS is always read-only during execution)"
            )

        if standard == REPO_STANDARD:
            if source != "uri":
                errors.append(f"{label}: repo units must use source \"uri\"")
            uri = str(unit.get("uri") or "")
            if not uri.startswith("https://"):
                errors.append(f"{label}: repo uri must start with https://")
            if access not in {"ro", "rw"}:
                errors.append(f"{label}: repo access must be \"ro\" or \"rw\"")
            path_hint = unit.get("path")
            if path_hint is not None:
                hint = str(path_hint).strip()
                if (
                    not hint
                    or hint in {".", ".."}
                    or "/" in hint
                    or "\\" in hint
                ):
                    errors.append(
                        f"{label}: repo path must be a single folder name"
                    )
            continue

        if source == "inline":
            rel = _posix_rel(str(unit.get("path") or ""))
            if not rel:
                errors.append(f"{label}: inline unit missing path")
                continue
            unit_root = (root / rel).resolve()
            try:
                unit_root.relative_to(root.resolve())
            except ValueError:
                errors.append(f"{label}: path {rel!r} escapes the PAC root")
                continue
            if not unit_root.exists():
                errors.append(f"{label}: inline path does not exist: {rel}")
                continue
            if standard in FIRST_PARTY:
                errors.extend(
                    _dispatch_inline(
                        standard,
                        unit_root,
                        declared_repo_identities=declared_repo_identities,
                        pac_label=pac_label,
                    )
                )
        elif source == "uri":
            uri = str(unit.get("uri") or "")
            if not (uri.startswith("https://") or uri.startswith("file://")):
                errors.append(f"{label}: uri must start with https:// or file://")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate a PAC root and dispatch to member-standard validators."
    )
    parser.add_argument(
        "pac",
        nargs="?",
        default=str(COMMONS_ROOT / "examples" / "example-archive"),
        help="PAC root containing pac.manifest.json (default: examples/example-archive)",
    )
    args = parser.parse_args(argv)
    root = Path(args.pac).resolve()
    errors = validate_pac_root(root)
    warning = "Warning: {0}: recommended orientation file is missing"
    if root.is_dir() and not (root / "AGENTS.md").is_file():
        print(warning.format(root / "AGENTS.md"), file=sys.stderr)
    try:
        units = _load_json(root / MANIFEST_NAME).get("units") or []
    except Exception:  # noqa: BLE001
        units = []
    for unit in units if isinstance(units, list) else []:
        if not isinstance(unit, dict) or unit.get("source") != "inline":
            continue
        standard = unit.get("standard")
        if standard not in FIRST_PARTY:
            continue
        unit_root = (root / _posix_rel(str(unit.get("path") or ""))).resolve()
        try:
            unit_root.relative_to(root)
        except ValueError:
            continue
        if not unit_root.is_dir():
            continue
        if standard == "pasw":
            pasw = _load_module(
                COMMONS_ROOT / "pasw" / "scripts" / "validate-pasw.py",
                "validate_pasw_orientation",
            )
            for line in pasw.orientation_warnings(unit_root):
                print(f"Warning: {line}", file=sys.stderr)
        elif not (unit_root / "AGENTS.md").is_file():
            print(warning.format(unit_root / "AGENTS.md"), file=sys.stderr)
    if errors:
        print("PAC validation failed:")
        for line in errors:
            print(f"  {line}")
        return 1
    print(f"OK: PAC {root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
