#!/usr/bin/env python3
"""Validate PABS JSON manifests and reference-instance layout conventions."""

from __future__ import annotations

import json
import sys
from pathlib import Path

STANDARD_DIR = Path(__file__).resolve().parent
PABS_ROOT = STANDARD_DIR.parent
COMMONS_ROOT = PABS_ROOT.parent
PUBLISHED_EXAMPLES = COMMONS_ROOT / "examples"
STUDY_EXAMPLES = PABS_ROOT / "documentation" / "examples"

PACK_SCHEMA = STANDARD_DIR / "pack.manifest.schema.json"
PLAYBOOK_SCHEMA = STANDARD_DIR / "playbook.manifest.schema.json"
PACK_MANIFEST_NAME = "pack.pabs.json"
PLAYBOOK_SUFFIX = ".pabs.json"


def _load_deps():
    try:
        from jsonschema import Draft202012Validator  # type: ignore
    except ImportError as exc:
        raise SystemExit(
            "Missing dependencies. Install with: pip install pyyaml jsonschema"
        ) from exc
    return Draft202012Validator


def _load_schema(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _load_json(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("manifest root must be an object")
    return data


def _is_pack_manifest(path: Path) -> bool:
    return path.name == PACK_MANIFEST_NAME


def _is_playbook_manifest(path: Path) -> bool:
    return path.name.endswith(PLAYBOOK_SUFFIX) and path.name != PACK_MANIFEST_NAME


def _pack_root(path: Path) -> Path | None:
    for parent in path.parents:
        if parent.name.endswith(".pabs"):
            return parent
    if path.is_dir() and path.name.endswith(".pabs"):
        return path
    return None


def _playbook_id_from_manifest(path: Path) -> str:
    if path.name.endswith(PLAYBOOK_SUFFIX) and path.name != PACK_MANIFEST_NAME:
        return path.name[: -len(PLAYBOOK_SUFFIX)]
    return path.stem


def _discover_manifests(root: Path) -> tuple[list[Path], list[Path]]:
    packs = sorted(root.glob(f"**/*.pabs/{PACK_MANIFEST_NAME}"))
    playbooks: list[Path] = []
    for pack_manifest in packs:
        pack_root = pack_manifest.parent
        for path in sorted(pack_root.glob(f"layer3-playbooks/*/*{PLAYBOOK_SUFFIX}")):
            if path.name == "playbook.pabs.json":
                continue
            if _playbook_id_from_manifest(path) == path.parent.name:
                playbooks.append(path)
    return packs, playbooks


def _validate_file(path: Path, validator, label: str) -> list[str]:
    errors: list[str] = []
    try:
        data = _load_json(path)
    except Exception as exc:  # noqa: BLE001
        return [f"{path}: JSON parse error: {exc}"]

    for error in sorted(validator.iter_errors(data), key=lambda e: list(e.path)):
        loc = ".".join(str(p) for p in error.path) or "(root)"
        errors.append(f"{path}: [{label}] {loc}: {error.message}")
    return errors


def _validate_playbook_path(path: Path) -> list[str]:
    errors: list[str] = []
    if path.name == "playbook.pabs.json":
        errors.append(
            f"{path}: forbidden generic playbook.pabs.json; use <playbook-id>.pabs.json"
        )
    if _playbook_id_from_manifest(path) != path.parent.name:
        errors.append(
            f"{path}: playbook manifest filename must match folder "
            f"(expected {path.parent.name}.pabs.json)"
        )
    return errors


def _validate_playbook_id(path: Path, data: dict) -> list[str]:
    manifest_id = data.get("id")
    playbook_id = _playbook_id_from_manifest(path)
    if manifest_id != playbook_id:
        return [
            f"{path}: manifest id '{manifest_id}' must match filename stem '{playbook_id}'"
        ]
    pack_id = data.get("packId")
    pack_root = _pack_root(path)
    if pack_root and pack_id != pack_root.name.removesuffix(".pabs"):
        return [f"{path}: packId '{pack_id}' must match pack folder '{pack_root.name}'"]
    return []


def _resolve_from_manifest(manifest_path: Path, ref: str) -> Path:
    return (manifest_path.parent / ref).resolve()


def _validate_playbook_references(manifest_path: Path, data: dict) -> list[str]:
    errors: list[str] = []
    pack_root = _pack_root(manifest_path)
    if pack_root is None:
        return errors

    for entry in data.get("requires") or []:
        if not isinstance(entry, dict):
            continue
        workflow = entry.get("workflow")
        if not workflow:
            continue
        workflow_ref = workflow if workflow.endswith(".md") else f"{workflow}.md"
        target = _resolve_from_manifest(manifest_path, workflow_ref)
        if not target.is_file():
            errors.append(f"{manifest_path}: missing workflow file: {workflow_ref}")

    for entry in data.get("uses") or []:
        if not isinstance(entry, dict):
            continue
        skill = entry.get("skill")
        if not skill:
            continue
        skill_md = _resolve_from_manifest(manifest_path, skill) / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"{manifest_path}: missing skill: {skill}/SKILL.md")

    for entry in data.get("overlays") or []:
        if not isinstance(entry, dict):
            continue
        overlay_path = entry.get("path")
        if not overlay_path:
            continue
        if overlay_path.startswith("overlays/") or "/overlays/" in overlay_path.replace("\\", "/"):
            errors.append(
                f"{manifest_path}: overlay must live under layer2-overlays/, not playbook overlays/: {overlay_path}"
            )
        target = _resolve_from_manifest(manifest_path, overlay_path)
        try:
            target.relative_to((pack_root / "layer2-overlays").resolve())
        except ValueError:
            errors.append(
                f"{manifest_path}: overlay path must resolve under layer2-overlays/: {overlay_path}"
            )
            continue
        if not target.is_file():
            errors.append(f"{manifest_path}: missing overlay file: {overlay_path}")

    contract = (data.get("outputs") or {}).get("primary", {}).get("contract")
    if contract:
        target = (pack_root / contract).resolve()
        if not target.is_file():
            errors.append(f"{manifest_path}: missing output contract: {contract}")

    return errors


def _validate_pack_index(pack_path: Path, data: dict, playbook_paths: list[Path]) -> list[str]:
    errors: list[str] = []
    pack_root = pack_path.parent
    declared = data.get("playbooks") or []
    if not isinstance(declared, list):
        return errors

    found_ids = {
        _playbook_id_from_manifest(p)
        for p in playbook_paths
        if _pack_root(p) == pack_root and p.name != "playbook.pabs.json"
    }
    declared_set = set(declared)

    for playbook_id in declared:
        manifest = pack_root / "layer3-playbooks" / playbook_id / f"{playbook_id}.pabs.json"
        if not manifest.is_file():
            errors.append(
                f"{pack_path}: playbooks lists '{playbook_id}' but missing {manifest.relative_to(pack_root)}"
            )
        legacy_json = pack_root / "layer3-playbooks" / playbook_id / "playbook.pabs.json"
        if legacy_json.is_file():
            errors.append(
                f"{pack_path}: forbidden generic playbook.pabs.json present: {legacy_json.relative_to(pack_root)}"
            )
        legacy_yaml = pack_root / "layer3-playbooks" / playbook_id / f"{playbook_id}.pabs.yaml"
        if legacy_yaml.is_file():
            errors.append(
                f"{pack_path}: leftover YAML playbook manifest: {legacy_yaml.relative_to(pack_root)}"
            )

    for playbook_id in sorted(found_ids - declared_set):
        errors.append(
            f"{pack_path}: undeclared playbook manifest: layer3-playbooks/{playbook_id}/{playbook_id}.pabs.json"
        )

    return errors


def _validate_pack_layout(pack_root: Path) -> list[str]:
    errors: list[str] = []

    leftover_pack_yaml = pack_root / "pack.pabs.yaml"
    if leftover_pack_yaml.is_file():
        errors.append(
            f"{pack_root}: leftover YAML pack manifest: {leftover_pack_yaml.relative_to(pack_root)}"
        )

    legacy_playbook = sorted(pack_root.glob("layer3-playbooks/*/playbook.pabs.json"))
    for path in legacy_playbook:
        errors.append(
            f"{pack_root}: forbidden generic playbook.pabs.json present: {path.relative_to(pack_root)}"
        )
    leftover_yaml = sorted(pack_root.glob("layer3-playbooks/*/*.pabs.yaml"))
    for path in leftover_yaml:
        errors.append(
            f"{pack_root}: leftover YAML playbook manifest: {path.relative_to(pack_root)}"
        )

    playbook_overlay_dirs = sorted(pack_root.glob("layer3-playbooks/*/overlays"))
    for path in playbook_overlay_dirs:
        if path.is_dir() and any(path.iterdir()):
            errors.append(
                f"{pack_root}: overlays belong in layer2-overlays/, not {path.relative_to(pack_root)}/"
            )

    return errors


def _collect_errors(
    pack_paths: list[Path],
    playbook_paths: list[Path],
    pack_roots: set[Path | None],
) -> list[str]:
    Draft202012Validator = _load_deps()
    pack_validator = Draft202012Validator(_load_schema(PACK_SCHEMA))
    playbook_validator = Draft202012Validator(_load_schema(PLAYBOOK_SCHEMA))

    all_errors: list[str] = []
    for pack_root in sorted((r for r in pack_roots if r is not None), key=lambda p: str(p)):
        all_errors.extend(_validate_pack_layout(pack_root))

    for path in pack_paths:
        all_errors.extend(_validate_file(path, pack_validator, "pack"))
        try:
            data = _load_json(path)
            all_errors.extend(_validate_pack_index(path, data, playbook_paths))
        except Exception:
            pass

    for path in playbook_paths:
        all_errors.extend(_validate_playbook_path(path))
        all_errors.extend(_validate_file(path, playbook_validator, "playbook"))
        try:
            data = _load_json(path)
            all_errors.extend(_validate_playbook_id(path, data))
            all_errors.extend(_validate_playbook_references(path, data))
        except Exception:
            pass
    return all_errors


def validate_pack_tree(pack_root: Path) -> list[str]:
    """Validate one `{packId}.pabs/` tree. Used by the PAC dispatcher."""
    pack_root = pack_root.resolve()
    pack_manifest = pack_root / PACK_MANIFEST_NAME
    if not pack_manifest.is_file():
        return [f"{pack_root}: missing {PACK_MANIFEST_NAME}"]
    packs, playbooks = _discover_manifests(pack_root)
    if pack_manifest not in packs:
        packs = [pack_manifest] + packs
    return _collect_errors(packs, playbooks, {pack_root})


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]

    if argv:
        paths = [Path(p).resolve() for p in argv]
        pack_paths = [p for p in paths if _is_pack_manifest(p)]
        playbook_paths = [p for p in paths if _is_playbook_manifest(p)]
        unknown = [p for p in paths if p not in pack_paths and p not in playbook_paths]
        if unknown:
            print(
                "Unknown manifest paths (expected pack.pabs.json or <playbook-id>.pabs.json):"
            )
            for path in unknown:
                print(f"  {path}")
            return 2
        pack_roots = {_pack_root(p) for p in pack_paths if _pack_root(p)}
    else:
        pack_paths = []
        playbook_paths = []
        for root in (PUBLISHED_EXAMPLES, STUDY_EXAMPLES):
            if root.is_dir():
                packs, playbooks = _discover_manifests(root)
                pack_paths.extend(packs)
                playbook_paths.extend(playbooks)
        pack_roots = {p.parent for p in pack_paths}
        if not pack_paths:
            print("No pack manifests discovered under examples/ or pabs/documentation/examples/")
            return 1

    all_errors = _collect_errors(pack_paths, playbook_paths, pack_roots)
    for pack_root in sorted((r for r in pack_roots if r is not None), key=lambda p: str(p)):
        if not (pack_root / "AGENTS.md").is_file():
            print(f"Warning: {pack_root / 'AGENTS.md'}: recommended orientation file is missing", file=sys.stderr)

    if all_errors:
        print("Manifest validation failed:")
        for line in all_errors:
            print(line)
        return 1

    print(
        f"OK: {len(pack_paths)} pack manifest(s), {len(playbook_paths)} playbook manifest(s)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
