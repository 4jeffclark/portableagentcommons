"""Persona version and git commit SHA for report metadata."""

from __future__ import annotations

import json
import subprocess
from functools import lru_cache
from pathlib import Path


def persona_root() -> Path:
    """``portfolio-coach.pabs/`` directory (persona root, not the git repo root)."""
    return Path(__file__).resolve().parents[3]


def repo_root() -> Path:
    """Git checkout root when the persona lives inside a clone; otherwise persona root."""
    persona = persona_root()
    for parent in (persona, *persona.parents):
        if (parent / ".git").exists():
            return parent
    return persona


def load_manifest() -> dict:
    """Load ``manifest.json`` from the persona root."""
    manifest = persona_root() / "manifest.json"
    if not manifest.is_file():
        return {}
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


@lru_cache(maxsize=1)
def persona_version() -> str:
    version = load_manifest().get("version")
    return str(version) if version else "unknown"


def _sha_from_git_dir(root: Path) -> str:
    git_dir = root / ".git"
    if not git_dir.exists():
        return ""
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        result = None
    if result is not None and result.returncode == 0:
        sha = (result.stdout or "").strip()
        if sha:
            return sha
    head = git_dir / "HEAD" if git_dir.is_dir() else None
    if head is None or not head.is_file():
        return ""
    try:
        text = head.read_text(encoding="utf-8").strip()
    except OSError:
        return ""
    if text.startswith("ref:"):
        ref = text.split(":", 1)[1].strip()
        ref_path = git_dir / ref
        if ref_path.is_file():
            try:
                return ref_path.read_text(encoding="utf-8").strip()
            except OSError:
                return ""
        return ""
    return text


@lru_cache(maxsize=1)
def persona_commit_sha() -> str:
    """Return the persona checkout SHA, or ``unknown`` when unpacked without ``.git``."""
    for root in (persona_root(), repo_root()):
        sha = _sha_from_git_dir(root)
        if sha:
            return sha
    return "unknown"


def persona_metadata() -> dict[str, str]:
    return {
        "personaVersion": persona_version(),
        "personaCommitSha": persona_commit_sha(),
    }
