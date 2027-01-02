"""TransferPlan.json emission and remote persistence verification.

Platform-neutral persistence: every planned file (staged raw exports, all 10
canonical CSVs, and delivered ``.md`` reports) must be written to
``{userDatastore}`` using whatever write mechanism the host platform's
storage integration supports. This persona does not prescribe inline-text
thresholds, user-assisted uploads, or host-specific connectors.

``persistenceVerified`` is never self-attested from a local working copy.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from pc_lib.canonical import (
    CANONICAL_TABLES,
    canonical_physical_files,
    canonical_table_exists,
    is_placeholder_bytes,
    sha256_hex,
    write_csv,
)
from pc_lib.etrade_ingest import RAW_SUBFOLDERS

TRANSFER_PLAN_SCHEMA_VERSION = "1"

PERSISTENCE_VERIFICATION_FIELDS = [
    "RelativePath",
    "ExpectedBytes",
    "RemoteBytes",
    "ExpectedSha256",
    "RemoteSha256",
    "Match",
]


def datastore_relative(path: Path, datastore: Path) -> str:
    return path.resolve().relative_to(datastore.expanduser().resolve()).as_posix()


def dest_folder_relative(dest_relative: str) -> str:
    """Parent subfolder of a datastore-relative path (e.g. ``data/canonical``)."""
    rel = (dest_relative or "").replace("\\", "/").strip().lstrip("/")
    if not rel:
        return ""
    parent = Path(rel).parent.as_posix()
    return "" if parent == "." else parent


def dest_file_name(dest_relative: str) -> str:
    rel = (dest_relative or "").replace("\\", "/").strip()
    return Path(rel).name if rel else ""


def _file_entry(
    *,
    dest_relative: str,
    data: bytes,
    kind: str,
    action: str,
    upload_order: int,
    source_relative: str = "",
    table: str = "",
) -> dict[str, Any]:
    size = len(data)
    folder = dest_folder_relative(dest_relative)
    name = dest_file_name(dest_relative)
    entry: dict[str, Any] = {
        "kind": kind,
        "action": action,
        "destRelativePath": dest_relative,
        "destFolderRelativePath": folder,
        "destFileName": name,
        "bytes": size,
        "sha256": sha256_hex(data),
        "uploadOrder": upload_order,
    }
    if source_relative:
        entry["sourceRelativePath"] = source_relative
    if table:
        entry["table"] = table
    return entry


def _raw_files(datastore: Path, raw_root: Path) -> list[Path]:
    files: list[Path] = []
    for sub in RAW_SUBFOLDERS:
        folder = raw_root / sub
        if not folder.is_dir():
            continue
        for path in sorted(folder.iterdir()):
            if path.is_file():
                files.append(path)
    return files


def build_transfer_plan(
    *,
    datastore: Path,
    raw_root: Path,
    canonical: Path,
    staged: list[dict[str, str]] | None = None,
    report_paths: Iterable[Path] | None = None,
    max_file_bytes: int | None = None,
) -> dict[str, Any]:
    """List every physical file that must exist in remote ``{userDatastore}``.

    Each file records ``destRelativePath``, ``destFolderRelativePath``,
    ``destFileName``, ``bytes``, ``sha256``, and ``action``. Staged raw
    exports copied from ``inputs/`` also include ``sourceRelativePath``.
    """
    datastore = datastore.expanduser().resolve()
    staged = staged or []
    copy_by_dest: dict[str, str] = {}
    for row in staged:
        if row.get("Action") != "staged":
            continue
        dest = (row.get("RawStoredPath") or "").replace("\\", "/").strip().lstrip("./")
        source = (row.get("SourceRelativePath") or "").replace("\\", "/").strip()
        if not source:
            original = row.get("OriginalFileName") or ""
            source = f"inputs/{original}" if original else ""
        if dest and source:
            copy_by_dest[dest] = source

    files: list[dict[str, Any]] = []
    order = 0

    for path in _raw_files(datastore, raw_root):
        rel = datastore_relative(path, datastore)
        data = path.read_bytes()
        order += 1
        source = copy_by_dest.get(rel, "")
        action = "copy_from_input" if source else "already_present"
        files.append(
            _file_entry(
                dest_relative=rel,
                data=data,
                kind="raw",
                action=action,
                upload_order=order,
                source_relative=source,
            )
        )

    for table in CANONICAL_TABLES:
        physical = canonical_physical_files(canonical, table)
        if not physical and not canonical_table_exists(canonical, table):
            continue
        part_paths = [p for p in physical if p.suffix.lower() == ".csv"]
        manifest_paths = [p for p in physical if p.name.endswith(".parts.json")]
        ordered_paths = part_paths + manifest_paths
        for path in ordered_paths:
            data = path.read_bytes() if path.is_file() else b""
            order += 1
            kind = "canonical_manifest" if path.name.endswith(".parts.json") else "canonical"
            files.append(
                _file_entry(
                    dest_relative=datastore_relative(path, datastore),
                    data=data,
                    kind=kind,
                    action="upload",
                    upload_order=order,
                    table=table,
                )
            )

    for report in report_paths or []:
        report = Path(report)
        if not report.is_file():
            continue
        try:
            rel = datastore_relative(report, datastore)
        except ValueError:
            rel = report.as_posix()
        order += 1
        files.append(
            _file_entry(
                dest_relative=rel,
                data=report.read_bytes(),
                kind="report",
                action="upload",
                upload_order=order,
            )
        )

    return {
        "schemaVersion": TRANSFER_PLAN_SCHEMA_VERSION,
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "persistenceVerified": False,
        "maxFileBytes": int(max_file_bytes) if max_file_bytes else 0,
        "files": files,
    }


def write_transfer_plan(path: Path, plan: dict[str, Any]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
    return path


def _remote_file(snapshot: Path, relative: str) -> Path:
    rel = relative.replace("\\", "/").lstrip("/")
    return snapshot.expanduser().resolve() / rel


def verify_transfer_plan(
    plan: dict[str, Any],
    remote_snapshot: Path,
) -> tuple[bool, list[dict[str, str]], list[str]]:
    """Compare every planned file against a freshly downloaded remote snapshot.

    Fail closed on missing, 0-byte, placeholder, byte-size mismatch, or SHA-256
    mismatch. Returns (all_matched, verification_rows, error_messages).
    """
    rows: list[dict[str, str]] = []
    errors: list[str] = []
    planned = list(plan.get("files") or [])
    if not planned:
        errors.append("TransferPlan.json lists no files")
        return False, rows, errors

    all_match = True
    for entry in planned:
        rel = str(entry.get("destRelativePath") or entry.get("relativePath") or "")
        expected_bytes = int(entry.get("bytes") or 0)
        expected_sha = str(entry.get("sha256") or "")
        remote_path = _remote_file(remote_snapshot, rel)
        remote_bytes = 0
        remote_sha = ""
        match = False
        if not rel:
            errors.append("plan entry is missing destRelativePath")
        elif not remote_path.is_file():
            errors.append(f"{rel} is missing in remote snapshot")
        else:
            data = remote_path.read_bytes()
            remote_bytes = len(data)
            remote_sha = sha256_hex(data) if data else ""
            if remote_bytes == 0:
                errors.append(f"{rel} is 0 bytes in remote snapshot")
            elif is_placeholder_bytes(data):
                errors.append(f"{rel} is placeholder-only ({remote_bytes} bytes) in remote snapshot")
            elif remote_bytes != expected_bytes:
                errors.append(
                    f"{rel} byte-size mismatch: expected {expected_bytes} != remote {remote_bytes}"
                )
            elif not expected_sha or expected_sha != remote_sha:
                errors.append(
                    f"{rel} SHA-256 mismatch: expected {expected_sha} != remote {remote_sha or '(empty)'}"
                )
            else:
                match = True
        if not match:
            all_match = False
        rows.append(
            {
                "RelativePath": rel,
                "ExpectedBytes": str(expected_bytes),
                "RemoteBytes": str(remote_bytes),
                "ExpectedSha256": expected_sha,
                "RemoteSha256": remote_sha,
                "Match": str(match),
            }
        )
    return all_match, rows, errors


def write_persistence_verification(path: Path, rows: list[dict[str, str]]) -> Path:
    return write_csv(path, PERSISTENCE_VERIFICATION_FIELDS, rows)


def load_transfer_plan(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path} is not a TransferPlan JSON object")
    return data
