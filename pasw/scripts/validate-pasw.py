#!/usr/bin/env python3
"""Validate PASW templates, schemas, required files, and leakage guardrails.

Default (no args): validate the starter kit under pasw/templates, plus
repo-level checks (archive index, hello-world folder hashes, kit-example drift).

With a workspace root argument: validate that PASW instance (manifest, roster,
project descriptors, configurable projects.root, persona AGENTS.md rule).
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import re
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
from roster import validate_roster_file  # noqa: E402

PASW_DIR = SCRIPT_DIR.parent
COMMONS_ROOT = PASW_DIR.parent
TEMPLATES = PASW_DIR / "templates"
SCHEMAS = PASW_DIR / "schemas"

PACK_SCHEMA = SCHEMAS / "pac.manifest.schema.json"
PROJECT_SCHEMA = SCHEMAS / "project.schema.json"
ROSTER_SCHEMA = SCHEMAS / "roster.schema.json"

DEFAULT_PROJECTS_ROOT = "Projects"

REQUIRED_TEMPLATE_FILES = [
    TEMPLATES / "README.md",
    TEMPLATES / "pac.manifest.yaml",
    TEMPLATES / "roster.csv",
    TEMPLATES / "AGENTS.md",
    TEMPLATES / "USER.md",
    TEMPLATES / "AGENTS.platform.template.md",
    TEMPLATES / "AGENTS.example-bot.md",
    TEMPLATES / "AGENTS.GrokBuild.md",
    TEMPLATES / "Archive" / "README.md",
    TEMPLATES / "Skills" / "README.md",
    TEMPLATES / "Skills" / "Archive" / ".gitkeep",
    TEMPLATES / "Skills" / "project-startup-rescan" / "SKILL.md",
    TEMPLATES / "Skills" / "project-startup-rescan" / "references" / "platform-grokbuild.md",
    TEMPLATES / "Skills" / "project-startup-rescan" / "references" / "platform-example-bot.md",
    TEMPLATES / "Projects" / "example-project" / "project.yaml",
    TEMPLATES / "Projects" / "example-project" / "AGENTS.md",
    TEMPLATES / "Projects" / "example-project" / "MEMORY.md",
    TEMPLATES / "Projects" / "example-project" / "Archive" / ".gitkeep",
    TEMPLATES / "Personas" / "AGENTS.md",
    TEMPLATES / "Personas" / "example-persona" / "SOUL.md",
    TEMPLATES / "Personas" / "example-persona" / "IDENTITY.md",
    TEMPLATES / "Personas" / "example-persona" / "Archive" / ".gitkeep",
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
    TEMPLATES / "Setup" / "SETUP.GrokBuild.md",
    TEMPLATES / "Setup" / "SYNC-LOG.md",
]

FORBIDDEN_TEMPLATE_FILES = [
    TEMPLATES / "Personas" / "example-persona" / "AGENTS.md",
    TEMPLATES / "Personas" / "example-persona" / "example-persona.001" / "BINDING.md",
]

LEAKAGE_SCAN_ROOTS = [COMMONS_ROOT]
LEAKAGE_SKIP_NAMES = {"validate-pasw.py"}

LEAKAGE_NEEDLES = [
    re.compile(r"myfirstprojects\.pac", re.IGNORECASE),
    re.compile(r"AgentsProjectsShare", re.IGNORECASE),
    re.compile(r"openagentworkbench", re.IGNORECASE),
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

HELLO_WORLD_PABS_COPIES = [
    COMMONS_ROOT / "examples" / "hello-world" / "hello-world.pabs",
    COMMONS_ROOT / "examples" / "example-archive" / "hello-world.pabs",
    COMMONS_ROOT / "examples" / "hello-world-in-pasw" / "workspace" / "Skills" / "hello-world.pabs",
]
HELLO_WORLD_SYNC_LOG = (
    COMMONS_ROOT
    / "examples"
    / "hello-world-in-pasw"
    / "workspace"
    / "Setup"
    / "SYNC-LOG.md"
)
ARCHIVE_INDEX = COMMONS_ROOT / "examples" / "example-archive" / "pac.manifest.yaml"

EXAMPLE_WORKSPACES = [
    COMMONS_ROOT / "examples" / "example-workspace",
    COMMONS_ROOT / "examples" / "example-archive" / "example-workspace.pasw",
    COMMONS_ROOT / "examples" / "hello-world-in-pasw" / "workspace",
]

# Files that may differ in full from pasw/templates/ in every example workspace.
DRIFT_ALLOWED_CONTENT_DIFFS = {"README.md"}

HELLO_WORLD_WORKSPACE = COMMONS_ROOT / "examples" / "hello-world-in-pasw" / "workspace"
HELLO_WORLD_ALLOWED_CONTENT_DIFFS = DRIFT_ALLOWED_CONTENT_DIFFS | {
    "Setup/SYNC-LOG.md",
    "pac.manifest.yaml",
}
HELLO_WORLD_ALLOWED_EXTRA_PREFIXES = (
    "Skills/hello-world.pabs/",
    "Projects/example-project/reports/",
)
HELLO_WORLD_EXTRA_BEHAVIOR_IDS = {"hello-world"}

FOLDER_HASH_LINE_RE = re.compile(
    r"^- \d{4}-\d{2}-\d{2} \| [^|]+ \| [^|]+ \| [^|]+ \| "
    r"([0-9a-f]{64}) \| ",
    re.MULTILINE,
)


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


MD_LINK_RE = re.compile(r"(?<!!)\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
MD_FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
SKIP_LINK_PREFIXES = ("http://", "https://", "mailto:", "ftp://")
LINK_SKIP_DIRS = SKIP_DIRS | {"node_modules"}


def _markdown_without_fences(text: str) -> str:
    return MD_FENCE_RE.sub("", text)


def validate_markdown_links() -> list[str]:
    errors: list[str] = []
    for path in _iter_files(COMMONS_ROOT):
        if path.suffix.lower() != ".md":
            continue
        if any(part in LINK_SKIP_DIRS for part in path.parts):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        body = _markdown_without_fences(text)
        rel = path.relative_to(COMMONS_ROOT)
        for match in MD_LINK_RE.finditer(body):
            target = match.group(2).strip()
            if not target or target.startswith(SKIP_LINK_PREFIXES) or target.startswith("#"):
                continue
            dest = target.split("#", 1)[0]
            if not dest:
                continue
            resolved = (path.parent / dest).resolve()
            try:
                resolved.relative_to(COMMONS_ROOT.resolve())
            except ValueError:
                continue
            if not resolved.exists():
                errors.append(f"{rel}: broken link {target}")
    return errors


def validate_roster_schema_file(Draft202012Validator) -> list[str]:
    errors: list[str] = []
    if not ROSTER_SCHEMA.is_file():
        return [f"missing required schema: {ROSTER_SCHEMA.relative_to(COMMONS_ROOT)}"]
    try:
        schema = json.loads(ROSTER_SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
    except Exception as exc:  # noqa: BLE001
        errors.append(f"{ROSTER_SCHEMA}: {exc}")
    return errors


INSTANCE_ID_RE = re.compile(r"^[a-z][a-z0-9-]*\.[0-9]{3}$")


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


def _instance_folders_on_disk(workspace: Path) -> list[Path]:
    personas = workspace / "Personas"
    if not personas.is_dir():
        return []
    folders: list[Path] = []
    for line_dir in sorted(p for p in personas.iterdir() if p.is_dir()):
        for child in sorted(p for p in line_dir.iterdir() if p.is_dir()):
            if INSTANCE_ID_RE.fullmatch(child.name):
                folders.append(child)
    return folders


def _instance_paths_from_manifest(workspace: Path, manifest: dict) -> list[tuple[str, Path]]:
    listed: list[tuple[str, Path]] = []
    personas = manifest.get("personas")
    lines = personas.get("lines") if isinstance(personas, dict) else []
    if not isinstance(lines, list):
        return listed
    for line in lines:
        if not isinstance(line, dict):
            continue
        instances = line.get("instances") or []
        if not isinstance(instances, list):
            continue
        for instance in instances:
            if not isinstance(instance, dict):
                continue
            rel = str(instance.get("path") or "").strip()
            if rel:
                listed.append((rel, workspace / rel))
    return listed


def validate_persona_instance_state(
    workspace: Path, manifest: dict | None = None
) -> list[str]:
    """Instance folders hold MEMORY.md, memory/, and optional REQUISITIONS.md."""
    errors: list[str] = []
    seen: set[Path] = set()

    if manifest is not None:
        for rel, path in _instance_paths_from_manifest(workspace, manifest):
            resolved = path.resolve()
            seen.add(resolved)
            if not path.is_dir():
                errors.append(
                    f"{workspace / rel}: persona instance path is missing or not a directory"
                )
                continue
            if not (path / "MEMORY.md").is_file():
                errors.append(f"{path}: instance state missing MEMORY.md")
            if not (path / "memory").is_dir():
                errors.append(f"{path}: instance state missing memory/")

    for path in _instance_folders_on_disk(workspace):
        if path.resolve() in seen:
            continue
        if not (path / "MEMORY.md").is_file():
            errors.append(f"{path}: instance state missing MEMORY.md")
        if not (path / "memory").is_dir():
            errors.append(f"{path}: instance state missing memory/")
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
    errors.extend(validate_persona_instance_state(workspace, manifest))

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
    if not ROSTER_SCHEMA.is_file():
        errors.append(
            f"missing required schema: {ROSTER_SCHEMA.relative_to(COMMONS_ROOT)}"
        )
    return errors


def sha256_file_bytes(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def folder_sha256(folder: Path) -> str:
    """SHA-256 folder digest as defined in pasw/SPEC.md section 12.

    Manifest lines are ``<sha256-hex>  <posix-relative-path>\\n``, sorted by
    path (Unicode code-point order), covering every regular file inside
    ``folder``. The digest is SHA-256 of that UTF-8 manifest.
    """
    entries: list[tuple[str, Path]] = []
    for dirpath, dirnames, filenames in os.walk(folder, followlinks=False):
        dirnames[:] = sorted(dirnames)
        for name in filenames:
            path = Path(dirpath) / name
            if path.is_symlink() or not path.is_file():
                continue
            rel = path.relative_to(folder).as_posix()
            entries.append((rel, path))
    entries.sort(key=lambda item: item[0])
    manifest = "".join(
        f"{sha256_file_bytes(path)}  {rel}\n" for rel, path in entries
    )
    return hashlib.sha256(manifest.encode("utf-8")).hexdigest()


def _listed_files(root: Path) -> list[str]:
    rels: list[str] = []
    for path in _iter_files(root):
        rels.append(path.relative_to(root).as_posix())
    return sorted(rels)


def _trees_byte_identical(left: Path, right: Path) -> list[str]:
    errors: list[str] = []
    left_files = set(_listed_files(left))
    right_files = set(_listed_files(right))
    for rel in sorted(left_files - right_files):
        errors.append(f"{right}: missing {rel} (present in {left})")
    for rel in sorted(right_files - left_files):
        errors.append(f"{right}: extra {rel} (absent from {left})")
    for rel in sorted(left_files & right_files):
        if (left / rel).read_bytes() != (right / rel).read_bytes():
            errors.append(f"{left}/{rel} differs from {right}/{rel}")
    return errors


def validate_hello_world_pabs_copies() -> list[str]:
    errors: list[str] = []
    for path in HELLO_WORLD_PABS_COPIES:
        if not path.is_dir():
            errors.append(f"missing hello-world.pabs copy: {path}")
    if errors:
        return errors
    baseline = HELLO_WORLD_PABS_COPIES[0]
    for other in HELLO_WORLD_PABS_COPIES[1:]:
        errors.extend(_trees_byte_identical(baseline, other))
    return errors


def validate_hello_world_sync_log_hash() -> list[str]:
    errors: list[str] = []
    pack = HELLO_WORLD_PABS_COPIES[2]
    if not pack.is_dir():
        return [f"missing pack folder for folder digest: {pack}"]
    digest = folder_sha256(pack)
    if not HELLO_WORLD_SYNC_LOG.is_file():
        return [f"missing {HELLO_WORLD_SYNC_LOG}"]
    text = HELLO_WORLD_SYNC_LOG.read_text(encoding="utf-8")
    found = FOLDER_HASH_LINE_RE.findall(text)
    if len(found) < 2:
        errors.append(
            f"{HELLO_WORLD_SYNC_LOG.relative_to(COMMONS_ROOT)}: "
            f"need at least two folder-digest lines, found {len(found)}"
        )
    for value in found:
        if value != digest:
            errors.append(
                f"{HELLO_WORLD_SYNC_LOG.relative_to(COMMONS_ROOT)}: "
                f"folder digest {value} does not match computed {digest}"
            )
    return errors


def _extra_path_allowed(rel: str, prefixes: tuple[str, ...]) -> bool:
    return any(rel == prefix.rstrip("/") or rel.startswith(prefix) for prefix in prefixes)


def _behavior_items(manifest: dict) -> list[dict]:
    behaviors = manifest.get("behaviors")
    items = behaviors.get("items") if isinstance(behaviors, dict) else []
    return items if isinstance(items, list) else []


def _manifest_without_behavior_items(manifest: dict) -> dict:
    data = copy.deepcopy(manifest)
    behaviors = data.get("behaviors")
    if isinstance(behaviors, dict):
        behaviors.pop("items", None)
    return data


def validate_kit_example_drift() -> list[str]:
    errors: list[str] = []
    yaml, _Draft = _load_deps()
    template_files = set(_listed_files(TEMPLATES))
    template_manifest = _load_yaml(TEMPLATES / "pac.manifest.yaml", yaml)
    template_items = _behavior_items(template_manifest)

    for workspace in EXAMPLE_WORKSPACES:
        if not workspace.is_dir():
            errors.append(f"missing example workspace: {workspace}")
            continue
        label = workspace.relative_to(COMMONS_ROOT).as_posix()
        example_files = set(_listed_files(workspace))
        is_hello = workspace.resolve() == HELLO_WORLD_WORKSPACE.resolve()
        allowed_diffs = (
            HELLO_WORLD_ALLOWED_CONTENT_DIFFS if is_hello else DRIFT_ALLOWED_CONTENT_DIFFS
        )
        extra_prefixes = HELLO_WORLD_ALLOWED_EXTRA_PREFIXES if is_hello else ()
        extra_behavior_ids = HELLO_WORLD_EXTRA_BEHAVIOR_IDS if is_hello else set()

        for rel in sorted(template_files - example_files):
            errors.append(f"{label}: missing kit file {rel}")
        for rel in sorted(example_files - template_files):
            if not _extra_path_allowed(rel, extra_prefixes):
                errors.append(f"{label}: extra file {rel} is not on the drift allowlist")

        for rel in sorted(template_files & example_files):
            if rel in allowed_diffs:
                continue
            if (TEMPLATES / rel).read_bytes() != (workspace / rel).read_bytes():
                errors.append(
                    f"{label}: {rel} drifted from pasw/templates/ (not on the content allowlist)"
                )

        if is_hello and (workspace / "pac.manifest.yaml").is_file():
            example_manifest = _load_yaml(workspace / "pac.manifest.yaml", yaml)
            if _manifest_without_behavior_items(
                template_manifest
            ) != _manifest_without_behavior_items(example_manifest):
                errors.append(
                    f"{label}: pac.manifest.yaml differs from the kit outside behaviors.items"
                )
            example_items = _behavior_items(example_manifest)
            if template_items != [
                item for item in example_items if item.get("id") not in extra_behavior_ids
            ]:
                errors.append(
                    f"{label}: pac.manifest.yaml behaviors.items must keep kit items "
                    f"and may add only {sorted(extra_behavior_ids)}"
                )
            extra_ids = {
                item.get("id")
                for item in example_items
                if item.get("id") not in {row.get("id") for row in template_items}
            }
            unexpected = extra_ids - extra_behavior_ids
            if unexpected:
                errors.append(
                    f"{label}: unexpected behaviors.items id(s) {sorted(unexpected)}"
                )
    return errors


def validate_archive_index(yaml, Draft202012Validator) -> list[str]:
    errors: list[str] = []
    if not ARCHIVE_INDEX.is_file():
        return [f"missing archive index: {ARCHIVE_INDEX}"]
    pack_schema = json.loads(PACK_SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(pack_schema)
    pack_validator = Draft202012Validator(pack_schema)
    errors.extend(
        validate_json_file(ARCHIVE_INDEX, pack_validator, str(ARCHIVE_INDEX))
    )
    try:
        manifest = _load_yaml(ARCHIVE_INDEX, yaml)
    except Exception as exc:  # noqa: BLE001
        return errors + [f"{ARCHIVE_INDEX}: {exc}"]
    if manifest.get("kind") != "archive":
        errors.append(f"{ARCHIVE_INDEX}: kind must be archive")
    archive_root = ARCHIVE_INDEX.parent
    instances = manifest.get("instances") or {}
    if isinstance(instances, dict):
        for group in ("pabs", "pasw"):
            names = instances.get(group) or []
            if not isinstance(names, list):
                continue
            for name in names:
                path = archive_root / str(name)
                if not path.exists():
                    errors.append(
                        f"{ARCHIVE_INDEX}: instances.{group} missing on disk: {name}"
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
        errors.extend(validate_roster_schema_file(Draft202012Validator))
        errors.extend(validate_leakage())
        errors.extend(validate_archive_index(yaml, Draft202012Validator))
        errors.extend(validate_hello_world_pabs_copies())
        errors.extend(validate_hello_world_sync_log_hash())
        errors.extend(validate_kit_example_drift())
        errors.extend(validate_markdown_links())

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
            "OK: PASW templates, schemas, roster, required files, leakage, "
            "archive index, hello-world hashes, kit-example drift, and links"
        )
    else:
        print(f"OK: PASW workspace {workspace}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
