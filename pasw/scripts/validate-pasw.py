#!/usr/bin/env python3
"""Validate PASW templates, schemas, required files, and leakage guardrails.

Default (no args): validate the starter kit under pasw/templates, plus
repo-level checks (archive index, hello-world folder hashes, kit-example drift).

With a workspace root argument: validate that PASW instance (pasw.manifest.json,
roster, project descriptors, configurable projects.root which may be empty,
persona instance folders).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
from roster import HUMAN_TYPE, validate_roster_file  # noqa: E402

PASW_DIR = SCRIPT_DIR.parent
COMMONS_ROOT = PASW_DIR.parent
TEMPLATES = PASW_DIR / "templates"
SCHEMAS = PASW_DIR / "schemas"

PASW_SCHEMA = SCHEMAS / "pasw.manifest.schema.json"
PROJECT_SCHEMA = SCHEMAS / "project.schema.json"
ROSTER_SCHEMA = SCHEMAS / "roster.schema.json"
MANIFEST_NAME = "pasw.manifest.json"
PROJECT_NAME = "project.json"

DEFAULT_PROJECTS_ROOT = "Projects"
REPO_STANDARD = "repo"
HTTPS_REPO_PREFIX = "https://"
LEGACY_SLUG_RE = re.compile(r"^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$")
SSH_GIT_RE = re.compile(r"^(?:ssh://)?git@([^:]+):(.+)$")

REQUIRED_ROOT_FILES = [
    "AGENTS.md",
    "USER.md",
    "pasw.manifest.json",
    "roster.csv",
]
REQUIRED_ROOT_DIRS = ["Archive", "Skills"]

INSTANCE_STATE_NAMES = {"MEMORY.md", "memory", "REQUISITIONS.md"}
FORBIDDEN_INSTANCE_NAMES = {"BINDING.md", "USER.md", "AGENTS.md"}

REQUIRED_TEMPLATE_FILES = [
    TEMPLATES / "README.md",
    TEMPLATES / "pasw.manifest.json",
    TEMPLATES / "roster.csv",
    TEMPLATES / "AGENTS.md",
    TEMPLATES / "USER.md",
    TEMPLATES / "AGENTS.platform.template.md",
    TEMPLATES / "AGENTS.example-bot.md",
    TEMPLATES / "AGENTS.GrokBuild.md",
    TEMPLATES / "AGENTS.GrokWeb.md",
    TEMPLATES / "AGENTS.GeminiWeb.md",
    TEMPLATES / "AGENTS.GeminiConsumerAgent.md",
    TEMPLATES / "Archive" / "README.md",
    TEMPLATES / "Skills" / "README.md",
    TEMPLATES / "Skills" / "Archive" / ".gitkeep",
    TEMPLATES / "Skills" / "project-startup-rescan" / "SKILL.md",
    TEMPLATES / "Skills" / "project-startup-rescan" / "references" / "platform-grokbuild.md",
    TEMPLATES / "Skills" / "project-startup-rescan" / "references" / "platform-example-bot.md",
    TEMPLATES / "Projects" / "example-project" / "project.json",
    TEMPLATES / "Projects" / "example-project" / "AGENTS.md",
    TEMPLATES / "Projects" / "example-project" / "MEMORY.md",
    TEMPLATES / "Projects" / "example-project" / "Archive" / ".gitkeep",
    TEMPLATES / "Personas" / "AGENTS.md",
    TEMPLATES / "Personas" / "example-persona" / "persona.manifest.json",
    TEMPLATES / "Personas" / "example-persona" / "SOUL.md",
    TEMPLATES / "Personas" / "example-persona" / "IDENTITY.md",
    TEMPLATES / "Personas" / "example-persona" / "Archive" / ".gitkeep",
    TEMPLATES / "Personas" / "example-persona" / "owner-example.example-bot" / "MEMORY.md",
    TEMPLATES / "Personas" / "example-persona" / "owner-example.example-bot" / "memory" / ".gitkeep",
    TEMPLATES
    / "Personas"
    / "example-persona"
    / "owner-example.example-bot"
    / "memory"
    / "2026-01-01.md",
    TEMPLATES / "Templates" / "project.json",
    TEMPLATES / "Setup" / "SETUP.platform.template.md",
    TEMPLATES / "Setup" / "SETUP.example-bot.md",
    TEMPLATES / "Setup" / "SETUP.GrokBuild.md",
    TEMPLATES / "Setup" / "SYNC-LOG.md",
]

FORBIDDEN_TEMPLATE_FILES = [
    TEMPLATES / "Personas" / "example-persona" / "AGENTS.md",
    TEMPLATES / "Personas" / "example-persona" / "owner-example.example-bot" / "BINDING.md",
    TEMPLATES / "Personas" / "example-persona" / "owner-example.example-bot" / "USER.md",
]

LEAKAGE_SCAN_ROOTS = [COMMONS_ROOT]
LEAKAGE_SKIP_NAMES = {"validate-pasw.py"}
LOCAL_LEAKAGE_FILE = COMMONS_ROOT / ".local-leakage-needles.txt"

# Live-looking emails; RFC 2606 example domains are allowed.
EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)
EXAMPLE_EMAIL_DOMAINS = {"example.com", "example.org", "example.net"}
RFC2606_EXTRA = {"test", "invalid", "localhost"}

DRIVE_URL_RE = re.compile(
    r"https?://(?:drive|docs)\.google\.com/[^\s)\]'\"<>]*",
    re.IGNORECASE,
)
DRIVE_ID_RE = re.compile(
    r"(?:/folders/|/file/d/|[?&]id=)([A-Za-z0-9_-]{25,})",
    re.IGNORECASE,
)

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

FORBIDDEN_ROOT_DIR_NAMES = {"platform", "project"}
FORBIDDEN_NAME_CHARS = set(':\\/*?"<>|')

ROOT_AGENTS_REQUIRED = [
    ("start order", re.compile(r"How agents should start", re.I)),
    ("precedence", re.compile(r"Precedence")),
    (
        "irreversible-action approval gate",
        re.compile(r"Irreversible-action approval", re.I),
    ),
    ("PAC sovereignty", re.compile(r"PAC sovereignty")),
]

ROOT_AGENTS_FORBIDDEN_PLATFORMS = [
    ("Google Drive", re.compile(r"\bGoogle Drive\b", re.I)),
    ("Cursor", re.compile(r"\bCursor\b")),
    ("Grok Bot", re.compile(r"\bGrok Bot\b", re.I)),
    ("Grok Web", re.compile(r"\bGrok Web\b", re.I)),
    ("Grok Build", re.compile(r"\bGrok Build\b", re.I)),
    ("Claude", re.compile(r"\bClaude\b")),
    ("ChatGPT", re.compile(r"\bChatGPT\b", re.I)),
    ("Gemini", re.compile(r"\bGemini\b")),
]

SKILL_VERSION_RE = re.compile(r"^[0-9]+\.[0-9]+$")
SKILL_SCOPE_RE = re.compile(r"^(global|persona:[a-z0-9-]+|project:.+)$")
FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*(?:\n|$)", re.DOTALL)
SYNC_OWNER_RE = re.compile(
    r"Designated skill sync owner\s*\(`?participant_id`?\)\s*:\s*`([^`]+)`",
    re.I,
)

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
EXAMPLE_WORKSPACES = [
    COMMONS_ROOT / "examples" / "example-workspace",
    COMMONS_ROOT / "examples" / "example-archive" / "example-workspace.pasw",
    COMMONS_ROOT / "examples" / "hello-world-in-pasw" / "workspace",
]

DRIFT_ALLOWED_CONTENT_DIFFS = {"README.md"}
HELLO_WORLD_WORKSPACE = COMMONS_ROOT / "examples" / "hello-world-in-pasw" / "workspace"
HELLO_WORLD_ALLOWED_CONTENT_DIFFS = DRIFT_ALLOWED_CONTENT_DIFFS | {
    "Setup/SYNC-LOG.md",
}
ARCHIVE_WORKSPACE = (
    COMMONS_ROOT / "examples" / "example-archive" / "example-workspace.pasw"
)
ARCHIVE_ALLOWED_CONTENT_DIFFS = DRIFT_ALLOWED_CONTENT_DIFFS | {
    "Projects/example-project/project.json",
}
HELLO_WORLD_ALLOWED_EXTRA_PREFIXES = (
    "Skills/hello-world.pabs/",
    "Projects/example-project/reports/",
)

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


def _load_json_object(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path}: JSON root must be an object")
    return data


def _iter_files(root: Path):
    if root.is_file():
        yield root
        return
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            yield Path(dirpath) / name


def _iter_dirs(root: Path):
    for dirpath, dirnames, _filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in list(dirnames):
            yield Path(dirpath) / name


def _is_example_email(addr: str) -> bool:
    domain = addr.lower().rsplit("@", 1)[-1]
    if domain in EXAMPLE_EMAIL_DOMAINS or any(
        domain.endswith("." + reserved) for reserved in EXAMPLE_EMAIL_DOMAINS
    ):
        return True
    labels = domain.split(".")
    return any(label in RFC2606_EXTRA for label in labels)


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


def normalize_repo_identity(uri: str) -> str:
    """Canonical identity for a git repository URL (https or git@)."""
    value = (uri or "").strip()
    if not value:
        return ""
    ssh = SSH_GIT_RE.match(value)
    if ssh:
        host, path = ssh.group(1), ssh.group(2)
        value = f"https://{host}/{path}"
    value = value.rstrip("/")
    if value.lower().endswith(".git"):
        value = value[:-4]
    if "://" in value:
        scheme, rest = value.split("://", 1)
        host, sep, path = rest.partition("/")
        value = f"{scheme.lower()}://{host.lower()}"
        if sep:
            value = f"{value}/{path}"
    return value


def repo_identities_from_pac(manifest: dict) -> set[str]:
    identities: set[str] = set()
    for unit in manifest.get("units") or []:
        if not isinstance(unit, dict):
            continue
        if str(unit.get("standard") or "").strip() != REPO_STANDARD:
            continue
        uri = str(unit.get("uri") or "").strip()
        if uri:
            identities.add(normalize_repo_identity(uri))
    return identities


def containing_pac_manifest(workspace: Path) -> Path | None:
    candidate = workspace.resolve().parent / "pac.manifest.json"
    if candidate.is_file():
        return candidate
    return None


def project_repo_urls(data: dict, label: str) -> tuple[list[str], list[str]]:
    """Return (https urls, errors) from a project.json object."""
    if "repos" in data and "repo" in data:
        return [], [f"{label}: declare repos or repo, not both"]
    if "repos" in data:
        raw = data["repos"]
        if not isinstance(raw, list):
            return [], [f"{label}: repos must be an array"]
        urls: list[str] = []
        errors: list[str] = []
        for i, item in enumerate(raw):
            if not isinstance(item, str) or not item.startswith(HTTPS_REPO_PREFIX):
                errors.append(f"{label}: repos[{i}] must be an https:// URL")
                continue
            urls.append(item)
        return urls, errors
    if "repo" in data:
        value = data["repo"]
        if value is None:
            return [], []
        if isinstance(value, str) and value.startswith(HTTPS_REPO_PREFIX):
            return [value], []
        if isinstance(value, str) and LEGACY_SLUG_RE.fullmatch(value):
            return [], [
                f"{label}: repo slug {value!r} is not a full https:// URL; "
                "replace repo with repos and use an https:// URL"
            ]
        return [], [f"{label}: repo must be null or an https:// URL"]
    return [], [f"{label}: missing repos"]


def validate_json_file(path: Path, validator, label: str) -> list[str]:
    errors: list[str] = []
    try:
        data = _load_json_object(path)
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


def _load_persona_validator():
    import importlib.util

    path = COMMONS_ROOT / "persona" / "scripts" / "validate-persona.py"
    spec = importlib.util.spec_from_file_location("validate_persona", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validate_hosted_persona_units(workspace: Path) -> list[str]:
    """Each Personas/<line>/ folder is a Persona unit plus PASW instance overlay."""
    errors: list[str] = []
    personas = workspace / "Personas"
    if not personas.is_dir():
        return errors
    persona_mod = _load_persona_validator()
    for line_dir in sorted(p for p in personas.iterdir() if p.is_dir()):
        if line_dir.name in SKIP_DIRS:
            continue
        errors.extend(persona_mod.validate_persona_dir(line_dir))
        hosted_agents = line_dir / "AGENTS.md"
        if hosted_agents.exists():
            errors.append(
                f"{hosted_agents}: AGENTS.md is forbidden inside a persona line or instance folder"
            )
    return errors


def _roster_participant_ids(workspace: Path) -> set[str]:
    import csv

    path = workspace / "roster.csv"
    if not path.is_file():
        return set()
    with path.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    return {(row.get("participant_id") or "").strip() for row in rows if row}


def _roster_rows(workspace: Path) -> list[dict[str, str]]:
    import csv

    path = workspace / "roster.csv"
    if not path.is_file():
        return []
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def validate_persona_instance_state(workspace: Path) -> list[str]:
    """Instance folders are Personas/<line>/<participant_id>/ with state files only."""
    errors: list[str] = []
    personas = workspace / "Personas"
    if not personas.is_dir():
        return errors
    ids = _roster_participant_ids(workspace)
    for line_dir in sorted(p for p in personas.iterdir() if p.is_dir()):
        skills = line_dir / "Skills"
        if skills.exists():
            errors.append(f"{skills}: Skills/ is forbidden under a persona line")
        for child in sorted(p for p in line_dir.iterdir() if p.is_dir()):
            if child.name in {"Archive", "memory"}:
                continue
            if child.name not in ids:
                errors.append(
                    f"{child}: persona instance folder must match an exact "
                    "participant_id on roster.csv"
                )
            if not (child / "MEMORY.md").is_file():
                errors.append(f"{child}: instance state missing MEMORY.md")
            if not (child / "memory").is_dir():
                errors.append(f"{child}: instance state missing memory/")
            for entry in child.iterdir():
                if entry.name.startswith("."):
                    continue
                if entry.name in FORBIDDEN_INSTANCE_NAMES:
                    errors.append(
                        f"{entry}: forbidden in a persona instance folder"
                    )
                elif entry.name not in INSTANCE_STATE_NAMES:
                    errors.append(
                        f"{entry}: persona instance folders may hold only "
                        "MEMORY.md, memory/, and optional REQUISITIONS.md"
                    )
    return errors


def validate_required_root_structure(workspace: Path) -> list[str]:
    errors: list[str] = []
    for name in REQUIRED_ROOT_FILES:
        path = workspace / name
        if not path.is_file():
            errors.append(f"{path}: missing required root file {name}")
    for name in REQUIRED_ROOT_DIRS:
        path = workspace / name
        if not path.is_dir():
            errors.append(f"{path}: missing required root folder {name}/")
    for child in workspace.iterdir():
        if child.is_dir() and child.name.lower() in FORBIDDEN_ROOT_DIR_NAMES:
            errors.append(
                f"{child}: forbidden root folder {child.name}/"
            )
    return errors


def validate_forbidden_names(workspace: Path) -> list[str]:
    errors: list[str] = []
    for directory in _iter_dirs(workspace):
        if directory.name == "_ToTrash" or "_ToTrash" in directory.name:
            errors.append(f"{directory}: _ToTrash is forbidden")
        if directory.name == "Skills":
            rel_parts = directory.relative_to(workspace).parts
            if rel_parts != ("Skills",):
                errors.append(
                    f"{directory}: Skills/ is allowed only at the storage root"
                )
    for path in _iter_files(workspace):
        name = path.name
        if name == "_ToTrash" or "_ToTrash" in name:
            errors.append(f"{path}: _ToTrash is forbidden")
        if name.startswith(" ") or name.endswith(" ") or name.endswith("."):
            errors.append(f"{path}: forbidden leading/trailing space or trailing dot")
            continue
        if any(ch in FORBIDDEN_NAME_CHARS for ch in name):
            errors.append(f"{path}: forbidden character in file name")
    return errors


def _is_project_dir(path: Path) -> bool:
    return (path / "AGENTS.md").is_file() or (path / PROJECT_NAME).is_file()


def validate_project_skeleton(
    workspace: Path,
    manifest: dict,
    project_validator,
    *,
    declared_repo_identities: set[str] | None = None,
    pac_label: str | None = None,
) -> list[str]:
    errors: list[str] = []
    root_name = projects_root_from_manifest(manifest)
    projects_root = workspace / root_name
    if not projects_root.is_dir():
        return errors

    stack = [projects_root]
    while stack:
        current = stack.pop()
        try:
            children = [p for p in current.iterdir() if p.is_dir() and p.name not in SKIP_DIRS]
        except OSError:
            continue
        for child in children:
            if _is_project_dir(child):
                if not (child / "AGENTS.md").is_file():
                    errors.append(f"{child}: project folder missing AGENTS.md")
                if not (child / "Archive").is_dir():
                    errors.append(f"{child}: project folder missing Archive/")
                descriptor = child / PROJECT_NAME
                if not descriptor.is_file():
                    errors.append(f"{child}: project folder missing {PROJECT_NAME}")
                else:
                    schema_errors = validate_json_file(
                        descriptor, project_validator, str(descriptor)
                    )
                    errors.extend(schema_errors)
                    if schema_errors:
                        continue
                    try:
                        data = _load_json_object(descriptor)
                    except Exception as exc:  # noqa: BLE001
                        errors.append(f"{descriptor}: {exc}")
                        continue
                    urls, repo_errors = project_repo_urls(data, str(descriptor))
                    errors.extend(repo_errors)
                    if declared_repo_identities is not None:
                        label = pac_label or "the containing PAC manifest"
                        for url in urls:
                            ident = normalize_repo_identity(url)
                            if ident not in declared_repo_identities:
                                errors.append(
                                    f"{descriptor}: repos URL {url!r} is not "
                                    f"declared as a repo unit in {label}"
                                )
            else:
                stack.append(child)
    return errors


def _parse_skill_frontmatter(path: Path, yaml) -> tuple[dict | None, str | None]:
    text = path.read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(text)
    if not match:
        return None, f"{path}: SKILL.md missing YAML frontmatter"
    try:
        data = yaml.safe_load(match.group(1))
    except Exception as exc:  # noqa: BLE001
        return None, f"{path}: SKILL.md frontmatter is not valid YAML: {exc}"
    if not isinstance(data, dict):
        return None, f"{path}: SKILL.md frontmatter must be a mapping"
    return data, None


def validate_skill_frontmatter(workspace: Path, yaml) -> list[str]:
    errors: list[str] = []
    skills = workspace / "Skills"
    if not skills.is_dir():
        return errors
    for skill_dir in sorted(p for p in skills.iterdir() if p.is_dir()):
        if skill_dir.name in SKIP_DIRS or skill_dir.name == "Archive":
            continue
        if skill_dir.name.endswith(".pabs"):
            continue
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"{skill_dir}: skill folder missing SKILL.md")
            continue
        data, parse_error = _parse_skill_frontmatter(skill_md, yaml)
        if parse_error:
            errors.append(parse_error)
            continue
        assert data is not None
        metadata = data.get("metadata")
        if not isinstance(metadata, dict):
            errors.append(f"{skill_md}: SKILL.md missing metadata frontmatter")
            continue
        version = str(metadata.get("version") or "").strip()
        if not SKILL_VERSION_RE.fullmatch(version):
            errors.append(
                f"{skill_md}: metadata.version must be x.y (got {version!r})"
            )
        portability = str(metadata.get("portability") or "").strip()
        if portability not in {"core", "platform"}:
            errors.append(
                f"{skill_md}: metadata.portability must be core or platform"
            )
        scope = str(metadata.get("scope") or "").strip()
        if not SKILL_SCOPE_RE.fullmatch(scope):
            errors.append(
                f"{skill_md}: metadata.scope must be global, persona:<line>, "
                "or project:<path>"
            )
    return errors


ORIENTATION_LINK_RE = re.compile(
    r"https://raw\.githubusercontent\.com/4jeffclark/portableagentcommons/"
    r"(?:[0-9a-f]{40}|v?[0-9]+(?:\.[0-9]+)*)/(pasw/SPEC\.md|persona/SPEC\.md)"
)
ORIENTATION_REPO_RE = re.compile(
    r"https://github\.com/4jeffclark/portableagentcommons/tree/"
    r"(?:[0-9a-f]{40}|v?[0-9]+(?:\.[0-9]+)*)"
)
REFERENCE_ACCESS_RE = re.compile(r"Reference access and provenance", re.I)


def orientation_warnings(workspace: Path) -> list[str]:
    """Warnings for missing recommended orientation or rule 13. Never errors."""
    warnings: list[str] = []
    checks = [
        (workspace / "AGENTS.md", "pasw/SPEC.md"),
        (workspace / "Personas" / "AGENTS.md", "persona/SPEC.md"),
    ]
    for path, spec in checks:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        found_raw = [m.group(1) for m in ORIENTATION_LINK_RE.finditer(text)]
        found_repo = bool(ORIENTATION_REPO_RE.search(text)) and (spec in text)
        if spec not in found_raw and not found_repo:
            warnings.append(f"{path}: recommended orientation link to pinned {spec} is missing")
    root_agents = workspace / "AGENTS.md"
    if root_agents.is_file():
        if not REFERENCE_ACCESS_RE.search(root_agents.read_text(encoding="utf-8")):
            warnings.append(f"{root_agents}: recommended rule 'Reference access and provenance' is missing")
    return warnings


def validate_root_agents_md(workspace: Path) -> list[str]:
    errors: list[str] = []
    path = workspace / "AGENTS.md"
    if not path.is_file():
        return errors
    text = path.read_text(encoding="utf-8")
    for label, pattern in ROOT_AGENTS_REQUIRED:
        if not pattern.search(text):
            errors.append(f"{path}: missing required section: {label}")
    for name, pattern in ROOT_AGENTS_FORBIDDEN_PLATFORMS:
        if pattern.search(text):
            errors.append(
                f"{path}: must not name specific AI platform {name}"
            )
    return errors


def validate_access_declaration(manifest_path: Path, manifest: dict) -> list[str]:
    errors: list[str] = []
    access = manifest.get("access")
    if not isinstance(access, dict):
        errors.append(f"{manifest_path}: access must be a mapping")
        return errors
    if access.get("scope") != "whole-workspace":
        errors.append(f"{manifest_path}: access.scope must be whole-workspace")
    if access.get("roster") != "roster.csv":
        errors.append(f"{manifest_path}: access.roster must be roster.csv")
    return errors


def validate_roster_platforms(workspace: Path, manifest: dict) -> list[str]:
    errors: list[str] = []
    platforms = manifest.get("platforms")
    allowed: set[str] | None
    if platforms is None:
        allowed = None
    elif isinstance(platforms, list) and all(isinstance(p, str) for p in platforms):
        allowed = {p.strip() for p in platforms}
    else:
        errors.append(f"{workspace / MANIFEST_NAME}: platforms must be a list of ids")
        return errors
    for i, row in enumerate(_roster_rows(workspace), start=2):
        typ = (row.get("type") or "").strip()
        platform = (row.get("platform") or "").strip()
        if not platform:
            continue
        if not re.fullmatch(r"^[a-z0-9-]+$", platform):
            errors.append(
                f"{workspace / 'roster.csv'}: line {i}: platform {platform!r} "
                "must match ^[a-z0-9-]+$"
            )
        if typ != HUMAN_TYPE and allowed is not None and platform not in allowed:
            errors.append(
                f"{workspace / 'roster.csv'}: line {i}: platform {platform!r} "
                f"is not listed in {MANIFEST_NAME} platforms"
            )
    return errors


def validate_sync_log_owner(workspace: Path) -> list[str]:
    errors: list[str] = []
    path = workspace / "Setup" / "SYNC-LOG.md"
    if not path.is_file():
        errors.append(f"{path}: missing Setup/SYNC-LOG.md")
        return errors
    text = path.read_text(encoding="utf-8")
    match = SYNC_OWNER_RE.search(text)
    if not match:
        errors.append(
            f"{path}: missing designated skill sync owner participant_id"
        )
        return errors
    owner = match.group(1).strip()
    ids = _roster_participant_ids(workspace)
    if owner not in ids:
        errors.append(
            f"{path}: skill sync owner {owner!r} is not a participant_id on roster.csv"
        )
    return errors


def validate_workspace(
    workspace: Path,
    yaml,
    Draft202012Validator,
    *,
    kit_mode: bool,
    declared_repo_identities: set[str] | None = None,
    pac_label: str | None = None,
) -> list[str]:
    errors: list[str] = []
    pasw_schema = json.loads(PASW_SCHEMA.read_text(encoding="utf-8"))
    project_schema = json.loads(PROJECT_SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(pasw_schema)
    Draft202012Validator.check_schema(project_schema)
    pasw_validator = Draft202012Validator(pasw_schema)
    project_validator = Draft202012Validator(project_schema)

    errors.extend(validate_required_root_structure(workspace))
    errors.extend(validate_forbidden_names(workspace))

    manifest_path = workspace / MANIFEST_NAME
    if not manifest_path.is_file():
        return errors + [f"{manifest_path}: missing {MANIFEST_NAME}"]

    errors.extend(
        validate_json_file(manifest_path, pasw_validator, str(manifest_path))
    )
    try:
        manifest = _load_json_object(manifest_path)
    except Exception as exc:  # noqa: BLE001
        errors.append(f"{manifest_path}: {exc}")
        return errors

    if declared_repo_identities is None:
        pac_path = containing_pac_manifest(workspace)
        if pac_path is not None:
            try:
                pac = _load_json_object(pac_path)
            except Exception as exc:  # noqa: BLE001
                errors.append(f"{pac_path}: {exc}")
            else:
                declared_repo_identities = repo_identities_from_pac(pac)
                if pac_label is None:
                    pac_label = str(pac_path)

    if manifest.get("kind") == "pasw-workspace":
        errors.extend(validate_access_declaration(manifest_path, manifest))
        errors.extend(
            validate_project_skeleton(
                workspace,
                manifest,
                project_validator,
                declared_repo_identities=declared_repo_identities,
                pac_label=pac_label,
            )
        )
        errors.extend(validate_roster_platforms(workspace, manifest))

    roster_path = workspace / "roster.csv"
    errors.extend(
        validate_roster_file(roster_path, min_rows=2 if kit_mode else 1)
    )
    errors.extend(validate_persona_agents_md(workspace))
    errors.extend(validate_hosted_persona_units(workspace))
    errors.extend(validate_persona_instance_state(workspace))
    errors.extend(validate_skill_frontmatter(workspace, yaml))
    errors.extend(validate_root_agents_md(workspace))
    errors.extend(validate_sync_log_owner(workspace))
    errors.extend(validate_leftover_yaml_manifests(workspace))

    if kit_mode:
        template_project = workspace / "Templates" / PROJECT_NAME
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
    """SHA-256 folder digest as defined in pasw/SPEC.md section 12."""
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


def validate_kit_example_drift() -> list[str]:
    errors: list[str] = []
    template_files = set(_listed_files(TEMPLATES))

    for workspace in EXAMPLE_WORKSPACES:
        if not workspace.is_dir():
            errors.append(f"missing example workspace: {workspace}")
            continue
        label = workspace.relative_to(COMMONS_ROOT).as_posix()
        example_files = set(_listed_files(workspace))
        is_hello = workspace.resolve() == HELLO_WORLD_WORKSPACE.resolve()
        is_archive = workspace.resolve() == ARCHIVE_WORKSPACE.resolve()
        if is_hello:
            allowed_diffs = HELLO_WORLD_ALLOWED_CONTENT_DIFFS
        elif is_archive:
            allowed_diffs = ARCHIVE_ALLOWED_CONTENT_DIFFS
        else:
            allowed_diffs = DRIFT_ALLOWED_CONTENT_DIFFS
        extra_prefixes = HELLO_WORLD_ALLOWED_EXTRA_PREFIXES if is_hello else ()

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
    return errors


def validate_leftover_yaml_manifests(workspace: Path) -> list[str]:
    errors: list[str] = []
    leftovers = [
        workspace / "pac.manifest.yaml",
        workspace / "pasw.manifest.yaml",
    ]
    for path in leftovers:
        if path.is_file():
            errors.append(f"{path}: leftover YAML manifest; use {MANIFEST_NAME}")
    for path in workspace.rglob("project.yaml"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        errors.append(f"{path}: leftover YAML project descriptor; use {PROJECT_NAME}")
    return errors


def _load_local_leakage_needles() -> list[re.Pattern[str]]:
    needles: list[re.Pattern[str]] = []
    if not LOCAL_LEAKAGE_FILE.is_file():
        return needles
    for raw in LOCAL_LEAKAGE_FILE.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        try:
            needles.append(re.compile(line, re.IGNORECASE))
        except re.error:
            needles.append(re.compile(re.escape(line), re.IGNORECASE))
    return needles


def validate_leakage() -> list[str]:
    errors: list[str] = []
    extra_needles = _load_local_leakage_needles()
    for root in LEAKAGE_SCAN_ROOTS:
        if not root.exists():
            errors.append(f"leakage scan path missing: {root}")
            continue
        for path in _iter_files(root):
            if path.name in LEAKAGE_SKIP_NAMES:
                continue
            if path.resolve() == LOCAL_LEAKAGE_FILE.resolve():
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            rel = path.relative_to(COMMONS_ROOT)
            for match in EMAIL_RE.findall(text):
                if not _is_example_email(match):
                    errors.append(f"{rel}: non-example email {match}")
            for url in DRIVE_URL_RE.findall(text):
                drive_id = DRIVE_ID_RE.search(url)
                if drive_id:
                    errors.append(f"{rel}: live Drive id in {url}")
            for needle in extra_needles:
                if needle.search(text):
                    errors.append(f"{rel}: live-instance leakage ({needle.pattern})")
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
            "PASW workspace root (pasw.manifest.json, roster.csv, project trees). "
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
        errors.extend(validate_hello_world_pabs_copies())
        errors.extend(validate_hello_world_sync_log_hash())
        errors.extend(validate_kit_example_drift())
        errors.extend(validate_markdown_links())

    errors.extend(
        validate_workspace(
            workspace, yaml, Draft202012Validator, kit_mode=kit_mode
        )
    )

    for line in orientation_warnings(workspace):
        print(f"Warning: {line}", file=sys.stderr)
    if errors:
        print("PASW validation failed:")
        for line in errors:
            print(f"  {line}")
        return 1
    if kit_mode:
        print(
            "OK: PASW templates, schemas, roster, required files, leakage, "
            "hello-world hashes, kit-example drift, and links"
        )
    else:
        print(f"OK: PASW workspace {workspace}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
