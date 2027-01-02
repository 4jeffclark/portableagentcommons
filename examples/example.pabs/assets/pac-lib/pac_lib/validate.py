"""Validate a local PAC package, PASW workspace, PABS persona, or project."""

from __future__ import annotations

import json
import re
from pathlib import Path
from urllib.parse import urlparse

LAYERS = (
    "workflows",
    "skills",
    "overlays",
    "playbooks",
    "contracts",
    "assets",
)
FILE_LAYERS = {"workflows", "overlays", "contracts"}
DIR_LAYERS = {"skills", "playbooks", "assets"}
PERSONA_FILES = ("manifest.json", "AGENTS.md", "SOUL.md", "IDENTITY.md")
PACKAGE_LISTS = ("workspaces", "personas", "projects")
FORMAT_VERSION = "0.0-draft"
UNIT_SUFFIX = {
    ".pac": "package",
    ".pasw": "workspace",
    ".pabs": "persona",
}
GOOGLE_NATIVE_SUFFIXES = {".gdoc", ".gsheet", ".gslides", ".gdraw"}
TEXT_SUFFIXES = {".md", ".csv", ".json", ".txt", ".py"}
TREE_CHARS = set("│├└┌┐┘─|+`")
WIDTH = 50


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)

    def as_dict(self) -> dict:
        return {
            "ok": not self.errors,
            "errors": self.errors,
            "warnings": self.warnings,
        }


def _load_json(path: Path, report: Report) -> dict | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        report.error(f"{path}: manifest does not parse ({exc})")
        return None
    if not isinstance(data, dict):
        report.error(f"{path}: manifest is not a JSON object")
        return None
    return data


def _is_url(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def _rel(root: Path, path: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def _suffix_kind(path: Path) -> str | None:
    name = path.name
    for suffix, kind in UNIT_SUFFIX.items():
        if name.endswith(suffix):
            return kind
    return None


def _manifest_kind(path: Path) -> str | None:
    manifest = path / "manifest.json"
    if not manifest.is_file():
        return None
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return "unknown"
    if isinstance(data, dict):
        kind = data.get("kind")
        if kind in {"package", "persona", "project"}:
            return kind
    return "unknown"


def detect_kind(path: Path) -> str | None:
    suffix = _suffix_kind(path)
    kind = _manifest_kind(path)
    if suffix == "workspace":
        return "workspace"
    if suffix in {"package", "persona"}:
        if kind == suffix:
            return kind
        return "unknown"
    if kind == "project":
        return "project"
    if kind in {"package", "persona", "unknown"}:
        return "unknown"
    return None


def _check_plain_and_width(root: Path, report: Report) -> None:
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() in GOOGLE_NATIVE_SUFFIXES:
            report.error(
                f"{_rel(root, path)}: Google-native shortcut; "
                "text files must be plain files"
            )
        if path.suffix.lower() == ".md":
            _check_width(root, path, report)


def _check_width(root: Path, path: Path, report: Report) -> None:
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return
    in_fence = False
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        treeish = any(ch in line for ch in "│├└┌┐┘─")
        if (in_fence or treeish) and len(line) > WIDTH:
            report.warn(
                f"{_rel(root, path)}:{i}: line is {len(line)} "
                f"characters; keep trees and code blocks about "
                f"{WIDTH} characters wide"
            )


def _archive_dirs(root: Path) -> list[Path]:
    found = []
    for path in root.rglob("*"):
        if path.is_dir() and path.name == "Archive":
            found.append(path)
    return found


def _check_archives(root: Path, kind: str, report: Report) -> None:
    if kind == "workspace" and not (root / "Archive").is_dir():
        report.error(f"{root.name}: workspace is missing Archive/")
    for path in _archive_dirs(root):
        if detect_kind(path.parent) != "workspace":
            report.error(
                f"{_rel(root, path)}: Archive/ exists only at "
                "the workspace root"
            )


def _require_files(root: Path, names: tuple[str, ...], report: Report) -> None:
    for name in names:
        if not (root / name).is_file():
            report.error(f"{root.name}: missing required file {name}")


def _check_header(data: dict, kind: str, path: Path, report: Report) -> None:
    if data.get("kind") != kind:
        report.error(f"{path}: kind must be {kind!r}")
    if data.get("format_version") != FORMAT_VERSION:
        report.error(
            f"{path}: format_version must be {FORMAT_VERSION!r}"
        )
    if not isinstance(data.get("name"), str) or not data.get("name"):
        report.error(f"{path}: name must be a non-empty string")


def _check_index_list(data: dict, key: str, path: Path, report: Report, base: Path) -> None:
    if key not in data:
        report.error(f"{path}: missing {key} list")
        return
    items = data[key]
    if not isinstance(items, list):
        report.error(f"{path}: {key} must be a list")
        return
    for i, item in enumerate(items):
        if not isinstance(item, dict):
            report.error(f"{path}: {key}[{i}] must be an object")
            continue
        if not isinstance(item.get("name"), str) or not item.get("name"):
            report.error(f"{path}: {key}[{i}] needs a name")
        loc = item.get("location")
        if not isinstance(loc, str) or not loc:
            report.error(f"{path}: {key}[{i}] needs a location")
            continue
        if _is_url(loc):
            continue
        target = (base / loc).resolve()
        if not target.exists():
            report.error(
                f"{path}: {key}[{i}] location does not exist: {loc}"
            )


def _layer_disk(root: Path, layer: str) -> set[str]:
    folder = root / layer
    if not folder.is_dir():
        return set()
    found: set[str] = set()
    for child in folder.iterdir():
        if child.name.startswith(".") or child.name == "README.md":
            continue
        if layer in DIR_LAYERS and child.is_dir():
            found.add(f"{layer}/{child.name}")
        elif layer in FILE_LAYERS and child.is_file() and child.suffix == ".md":
            found.add(f"{layer}/{child.name}")
    return found


def _check_persona(root: Path, report: Report) -> None:
    _require_files(root, PERSONA_FILES, report)
    for layer in LAYERS:
        folder = root / layer
        if not folder.is_dir():
            report.error(f"{root.name}: missing layer folder {layer}/")
            continue
        items = [
            c for c in folder.iterdir()
            if not c.name.startswith(".") and c.name != "README.md"
        ]
        if not items and not (folder / "README.md").is_file():
            report.error(
                f"{root.name}: empty layer {layer}/ needs a README.md"
            )
    manifest_path = root / "manifest.json"
    if not manifest_path.is_file():
        return
    data = _load_json(manifest_path, report)
    if data is None:
        return
    _check_header(data, "persona", manifest_path, report)
    name = data.get("name")
    if isinstance(name, str) and name != name.lower():
        report.error(f"{manifest_path}: persona name must be lowercase")
    if not isinstance(data.get("description"), str) or not data.get("description"):
        report.error(f"{manifest_path}: description must be a non-empty string")
    if "lineage" not in data:
        report.error(f"{manifest_path}: missing lineage")
    else:
        lin = data["lineage"]
        if lin is None:
            pass
        elif (
            not isinstance(lin, dict)
            or not isinstance(lin.get("name"), str)
            or not lin.get("name")
            or not isinstance(lin.get("location"), str)
            or not lin.get("location")
        ):
            report.error(
                f"{manifest_path}: lineage must be null or "
                "{name, location}"
            )
    for layer in LAYERS:
        if layer not in data:
            report.error(f"{manifest_path}: missing layer list {layer}")
            continue
        items = data[layer]
        if not isinstance(items, list):
            report.error(f"{manifest_path}: {layer} must be a list")
            continue
        listed: set[str] = set()
        for i, item in enumerate(items):
            if not isinstance(item, dict):
                report.error(f"{manifest_path}: {layer}[{i}] must be an object")
                continue
            if not isinstance(item.get("name"), str) or not item.get("name"):
                report.error(f"{manifest_path}: {layer}[{i}] needs a name")
            loc = item.get("location")
            if not isinstance(loc, str) or not loc:
                report.error(f"{manifest_path}: {layer}[{i}] needs a location")
                continue
            if Path(loc).name == "README.md":
                report.error(
                    f"{manifest_path}: {layer}[{i}] lists README.md"
                )
            listed.add(loc)
            if not _is_url(loc) and not (root / loc).exists():
                report.error(
                    f"{manifest_path}: {layer}[{i}] location does not exist: {loc}"
                )
            if "description" in item and (
                not isinstance(item["description"], str) or not item["description"]
            ):
                report.error(
                    f"{manifest_path}: {layer}[{i}] description must be a non-empty string"
                )
        disk = _layer_disk(root, layer)
        if listed != disk:
            missing = sorted(disk - listed)
            extra = sorted(listed - disk)
            if missing:
                report.error(
                    f"{manifest_path}: {layer} on disk but not listed: "
                    + ", ".join(missing)
                )
            if extra:
                report.error(
                    f"{manifest_path}: {layer} listed but not on disk: "
                    + ", ".join(extra)
                )


def _check_package(root: Path, report: Report) -> None:
    _require_files(root, ("manifest.json", "AGENTS.md"), report)
    path = root / "manifest.json"
    if not path.is_file():
        return
    data = _load_json(path, report)
    if data is None:
        return
    _check_header(data, "package", path, report)
    for key in PACKAGE_LISTS:
        _check_index_list(data, key, path, report, root)


def _check_project(root: Path, report: Report) -> None:
    _require_files(root, ("manifest.json", "AGENTS.md"), report)
    path = root / "manifest.json"
    if not path.is_file():
        return
    data = _load_json(path, report)
    if data is None:
        return
    _check_header(data, "project", path, report)
    if not isinstance(data.get("description"), str) or not data.get("description"):
        report.error(f"{path}: description must be a non-empty string")
    for key in ("project_repos", "dependency_repos"):
        if key in data:
            _check_index_list(data, key, path, report, root)
    if "roster" in data:
        roster = data["roster"]
        if not isinstance(roster, str) or not roster:
            report.error(f"{path}: roster must be a relative path")
        elif not (root / roster).exists():
            report.error(f"{path}: roster does not exist: {roster}")


def _check_workspace(root: Path, report: Report) -> None:
    if not (root / "README.md").is_file():
        report.error(f"{root.name}: workspace is missing README.md")
    if (root / "manifest.json").exists():
        report.error(f"{root.name}: a workspace has no manifest.json")
    for folder in ("Personas", "Projects"):
        base = root / folder
        if not base.is_dir():
            continue
        for child in sorted(base.iterdir()):
            if not child.is_dir() or child.name.startswith("."):
                continue
            kind = detect_kind(child)
            if folder == "Personas":
                if not child.name.endswith(".pabs"):
                    report.error(
                        f"{_rel(root, child)}: persona folder "
                        "must end in .pabs"
                    )
                    continue
                if kind == "persona":
                    _check_persona(child, report)
                    _check_archives(child, "persona", report)
                    _check_plain_and_width(child, report)
                else:
                    report.error(
                        f"{_rel(root, child)}: unrecognized unit"
                    )
            elif kind == "project":
                _check_project(child, report)
                _check_archives(child, "project", report)
                _check_plain_and_width(child, report)
            elif kind is None:
                continue
            else:
                report.error(f"{_rel(root, child)}: unrecognized unit")


def _child_units(root: Path) -> list[Path]:
    kids = []
    for child in sorted(root.iterdir()):
        if child.is_dir() and not child.name.startswith(".") and child.name != "Archive":
            if detect_kind(child) in {"package", "workspace", "persona", "project"}:
                kids.append(child)
    return kids


def validate_path(path: str | Path) -> dict:
    root = Path(path).resolve()
    report = Report()
    if not root.is_dir():
        report.error(f"{path}: not a folder")
        return report.as_dict()
    kind = detect_kind(root)
    if kind is None:
        kids = _child_units(root)
        if kids:
            kind = "container"
        else:
            report.error(f"{root}: cannot tell the unit type")
            return report.as_dict()
    if kind == "unknown":
        data = _load_json(root / "manifest.json", report)
        expected = _suffix_kind(root)
        actual = data.get("kind") if isinstance(data, dict) else None
        if data is not None and expected and actual != expected:
            report.error(
                f"{root / 'manifest.json'}: folder suffix "
                f"does not match kind {actual!r}"
            )
        elif data is not None:
            report.error(
                f"{root / 'manifest.json'}: manifest kind "
                "is missing or unknown"
            )
    elif kind == "persona":
        _check_persona(root, report)
    elif kind == "package":
        _check_package(root, report)
    elif kind == "project":
        _check_project(root, report)
    elif kind == "workspace":
        _check_workspace(root, report)
    elif kind == "container":
        for child in _child_units(root):
            sub = validate_path(child)
            report.errors.extend(sub["errors"])
            report.warnings.extend(sub["warnings"])
    _check_archives(root, kind or "unknown", report)
    if kind != "workspace":
        _check_plain_and_width(root, report)
    else:
        # workspace root files only; units checked above
        for path in root.iterdir():
            if path.is_file() and path.suffix.lower() in GOOGLE_NATIVE_SUFFIXES:
                report.error(f"{path.name}: Google-native shortcut; text files must be plain files")
            if path.is_file() and path.suffix.lower() == ".md":
                _check_width(root, path, report)
        for folder_name in ("Archive",):
            pass
    result = report.as_dict()
    result["kind"] = kind
    result["path"] = str(root)
    return result
