"""Canonical datastore CSV helpers and layout resolution."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import re
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable, Iterator


STANDARD_CANONICAL = Path("data") / "canonical"
STANDARD_RAW = Path("data") / "raw" / "etrade"
STANDARD_KNOWLEDGE = Path("data") / "knowledge"
LEGACY_CANONICAL = Path("canonical")
LEGACY_RAW = Path("raw") / "etrade"
LEGACY_KNOWLEDGE = Path("knowledge")

# Domain date columns per canonical table (see contracts/datastore-contract.md).
CANONICAL_DATE_COLUMNS: dict[str, list[str]] = {
    "accounts.csv": ["AsOfLocal"],
    "account_history.csv": ["ActivityDate", "ActivityDateTime"],
    "balances.csv": ["AsOfLocal"],
    "cash.csv": ["AsOfLocal"],
    "cash_activity_daily.csv": ["Date"],
    "cash_balance_estimated.csv": ["Date"],
    "income_events.csv": ["ActivityDate", "ActivityDateTime"],
    "orders.csv": ["Date"],
    "positions_lot_level.csv": ["AsOfLocal", "DateAcquired"],
    "ingestion_manifest.csv": ["MinDate", "MaxDate"],
}

DERIVED_CANONICAL_TABLES = (
    "cash_activity_daily.csv",
    "cash_balance_estimated.csv",
    "income_events.csv",
)

# All 10 contract canonical tables (core + derived).
CANONICAL_TABLES = (
    "accounts.csv",
    "account_history.csv",
    "balances.csv",
    "cash.csv",
    "cash_activity_daily.csv",
    "cash_balance_estimated.csv",
    "income_events.csv",
    "orders.csv",
    "positions_lot_level.csv",
    "ingestion_manifest.csv",
)

# Default shard budget. 0 / None disables sharding so canonical tables are
# single human-readable CSVs. Pass a positive --max-file-bytes to opt in.
DEFAULT_MAX_FILE_BYTES = 0

_PART_FILE_RE = re.compile(
    r"^(?P<stem>.+)\.g(?P<gen>[A-Za-z0-9]+)\.part-(?P<idx>\d+)\.csv$"
)

# Fill-level identity for canonical order rows (merge dedup + validation).
# Excludes Market: overlapping exports carry different quote snapshots ("--" vs
# a price) for the same fill, which previously produced duplicate rows that
# FIFO double-counted.
ORDER_DEDUP_KEYS = ("Symbol", "Status", "Fill", "Description", "Time", "AccountId")

ACCOUNT_HISTORY_DEDUP_KEYS = (
    "AccountId", "ActivityDateTime", "ActivityType", "Description", "Amount", "Fee", "Commission",
)

# Canonical writers always emit LF so remote LF-normalization cannot drift SHA-256.
CSV_LINE_TERMINATOR = "\n"

ACCOUNT_HISTORY_FIELDS = [
    "SourceHash",
    "RawStoredPath",
    "ExportedAtLocal",
    "ExportedAtTimeZone",
    "ActivityDateTime",
    "ActivityDate",
    "ActivityType",
    "AccountId",
    "MaskedAccount",
    "AccountLabel",
    "Description",
    "Symbol",
    "Quantity",
    "Price",
    "OrderNumber",
    "Fee",
    "Commission",
    "Amount",
    "CashActivityClass",
    "IsTradeCashEffect",
    "IsEconomicCashFlow",
    "IsSweep",
    "IsTransfer",
    "IsDividendOrInterest",
]

BALANCES_FIELDS = [
    "AsOfLocal",
    "AsOfTimeZone",
    "AccountId",
    "MaskedAccount",
    "AccountLabel",
    "AccountType",
    "LiveAccountValue",
    "CashAvailToWithdraw",
    "CashBuyingPower",
    "MarginBuyingPower",
    "TodaysTradingGain",
    "YtdTradingGain",
    "NetCalls",
    "SourceHash",
    "RawStoredPath",
]

ACCOUNTS_FIELDS = [
    "AccountId",
    "MaskedAccount",
    "AccountLabel",
    "AccountType",
    "FirstName",
    "LastName",
    "SourceExportType",
    "SourceHash",
    "AsOfLocal",
    "AsOfTimeZone",
]

ORDERS_FIELDS = [
    "SourceHash",
    "RawStoredPath",
    "ExportedAtLocal",
    "ExportedAtTimeZone",
    "AccountId",
    "MaskedAccount",
    "AccountLabel",
    "Symbol",
    "Status",
    "Side",
    "PositionEffect",
    "Quantity",
    "OrderType",
    "OrderPrice",
    "Fill",
    "FillQuantity",
    "FillPrice",
    "Market",
    "Time",
    "Date",
    "Description",
]

CASH_FIELDS = [
    "AsOfLocal",
    "AsOfTimeZone",
    "AccountId",
    "MaskedAccount",
    "AccountLabel",
    "CashConcept",
    "Amount",
    "SourceExportType",
    "SourceHash",
    "RawStoredPath",
]

INGESTION_MANIFEST_FIELDS = [
    "ExportType",
    "SourceHash",
    "RawStoredPath",
    "OriginalFileName",
    "ExportTitle",
    "ExportedAtLocal",
    "ExportedAtTimeZone",
    "RowCount",
    "MinDate",
    "MaxDate",
    "RebuiltAtLocal",
]

PERSISTENCE_COMPARE_FIELDS = [
    "Name",
    "LocalPath",
    "DestinationPath",
    "LocalBytes",
    "DestinationBytes",
    "LocalSha256",
    "DestinationSha256",
    "SizeMatch",
    "HashMatch",
    "Verified",
    "Errors",
]

# Canonical positions_lot_level.csv columns. RowType marks parent summaries vs lot sub-rows.
POSITION_LOT_LEVEL_FIELDS = [
    "SourceHash",
    "RawStoredPath",
    "AsOfLocal",
    "AsOfTimeZone",
    "AccountId",
    "MaskedAccount",
    "AccountLabel",
    "PositionRaw",
    "RowType",
    "Symbol",
    "Quantity",
    "LotCount",
    "DateAcquired",
    "Term",
    "CostBasis",
    "ULPrice",
    "ULChange",
    "Mark",
    "MarkChange",
    "NetCostBasis",
    "TodaysNetGain",
    "OpenNetGain",
    "MarketValue",
    "Bid",
    "Ask",
    "EarningsDate",
]

ROW_TYPE_POSITION_SUMMARY = "position_summary"
ROW_TYPE_LOT_DETAIL = "lot_detail"

# SHA-256 of raw file bytes (no CRLF/LF normalization). Same digest as ingest SourceHash.
CONTENT_HASH_ALGO = "sha256"
CONTENT_HASH_NEWLINE_NORMALIZATION = "none"  # hash the on-disk bytes as stored


def account_id_from_masked(masked: str) -> str:
    """Stable non-blank AccountId when an export has MaskedAccount but no AccountId."""
    token = re.sub(r"[^A-Za-z0-9]", "", (masked or "").strip())
    if not token:
        return ""
    return f"MASKED_{token.upper()}"


def iso_date_acquired(raw: str) -> str:
    """Normalize lot DateAcquired to ISO ``YYYY-MM-DD`` (from ``MM/DD/YYYY``)."""
    s = (raw or "").strip()
    if not s or s in {"--", "-"}:
        return ""
    if re.match(r"^\d{4}-\d{2}-\d{2}", s):
        return s[:10]
    m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})$", s)
    if m:
        return f"{int(m.group(3)):04d}-{int(m.group(1)):02d}-{int(m.group(2)):02d}"
    m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{2})$", s)
    if m:
        year = int(m.group(3))
        year += 2000 if year < 70 else 1900
        return f"{year:04d}-{int(m.group(1)):02d}-{int(m.group(2)):02d}"
    return s


def ensure_account_id(row: dict[str, str]) -> dict[str, str]:
    """Populate AccountId from MaskedAccount when AccountId is blank."""
    if not (row.get("AccountId") or "").strip() and (row.get("MaskedAccount") or "").strip():
        row["AccountId"] = account_id_from_masked(row["MaskedAccount"])
    return row


class DatastoreLayoutError(Exception):
    """Raised when the bound userDatastore cannot be resolved to a usable layout."""


class CanonicalShardError(Exception):
    """Raised when a sharded canonical table is missing, corrupt, or conflicted."""


@dataclass
class ResolvedLayout:
    name: str  # "standard" | "legacy"
    canonical: Path
    raw_etrade: Path
    knowledge: Path
    warnings: list[str] = field(default_factory=list)


@dataclass
class PeriodWindows:
    analysis_period_start: str
    analysis_period_end: str
    lookback_start: str
    lookback_end: str
    follow_through_start: str
    follow_through_end: str


def _path_has_content(path: Path) -> bool:
    if not path.exists():
        return False
    if path.is_file():
        return True
    return any(path.iterdir()) if path.is_dir() else False


def resolve_layout(datastore: Path) -> ResolvedLayout:
    """Resolve canonical and raw paths with documented precedence.

    1. **Standard** — `{userDatastore}/data/canonical/` and `data/raw/etrade/` when
       either path exists and has content.
    2. **Legacy** — `{userDatastore}/canonical/` and `raw/etrade/` when standard
       paths are absent but legacy paths exist.
    3. **Default** — standard paths for empty or new datastores.

    When both layouts exist, standard wins; a warning is recorded.
    """
    root = datastore.expanduser().resolve()
    warnings: list[str] = []

    standard_canon = root / STANDARD_CANONICAL
    standard_raw = root / STANDARD_RAW
    legacy_canon = root / LEGACY_CANONICAL
    legacy_raw = root / LEGACY_RAW

    has_standard = _path_has_content(standard_canon) or _path_has_content(standard_raw)
    has_legacy = _path_has_content(legacy_canon) or _path_has_content(legacy_raw)

    if has_standard and has_legacy:
        warnings.append(
            "Both standard (data/) and legacy (root) layouts detected; using standard paths."
        )
    standard_knowledge = root / STANDARD_KNOWLEDGE
    legacy_knowledge = root / LEGACY_KNOWLEDGE
    has_standard_knowledge = _path_has_content(standard_knowledge)
    has_legacy_knowledge = _path_has_content(legacy_knowledge)

    if has_standard and has_legacy:
        pass  # warning already recorded above
    if has_standard_knowledge and has_legacy_knowledge:
        warnings.append(
            "Both standard (data/knowledge/) and legacy (knowledge/) detected; using standard knowledge path."
        )

    if has_standard:
        knowledge = standard_knowledge
        if has_legacy_knowledge and not has_standard_knowledge:
            knowledge = legacy_knowledge
            warnings.append(
                "Standard data layout with legacy knowledge/ at root; using legacy knowledge path."
            )
        return ResolvedLayout("standard", standard_canon, standard_raw, knowledge, warnings)
    if has_legacy:
        warnings.append(
            "Legacy layout (canonical/ and raw/etrade/ at datastore root) in use. "
            "Prefer migrating to data/canonical/ and data/raw/etrade/ per user-datastore-layout.md."
        )
        knowledge = legacy_knowledge if has_legacy_knowledge else standard_knowledge
        return ResolvedLayout("legacy", legacy_canon, legacy_raw, knowledge, warnings)
    knowledge = standard_knowledge if has_standard_knowledge else legacy_knowledge
    return ResolvedLayout("standard", standard_canon, standard_raw, knowledge, warnings)


def validate_layout(datastore: Path) -> ResolvedLayout:
    """Resolve layout or fail fast with a clear error when nothing is usable."""
    layout = resolve_layout(datastore)
    root = datastore.expanduser().resolve()
    if (
        _path_has_content(layout.canonical)
        or _path_has_content(layout.raw_etrade)
        or _path_has_content(root / "inputs")
        or _path_has_content(root / "reports")
    ):
        return layout
    raise DatastoreLayoutError(
        f"No usable datastore layout under {datastore}. "
        "Expected data/canonical/ and data/raw/etrade/ (standard) or "
        "canonical/ and raw/etrade/ (legacy). See contracts/user-datastore-layout.md."
    )


def canonical_dir(datastore: Path) -> Path:
    return resolve_layout(datastore).canonical


def raw_dir(datastore: Path) -> Path:
    return resolve_layout(datastore).raw_etrade


def knowledge_dir(datastore: Path) -> Path:
    return resolve_layout(datastore).knowledge


def knowledge_subdir(datastore: Path, *parts: str) -> Path:
    return knowledge_dir(datastore).joinpath(*parts)


def load_knowledge_csv(datastore: Path, *parts: str) -> list[dict[str, str]]:
    return read_csv(knowledge_subdir(datastore, *parts))


def _parse_ymd(ymd: str | None) -> date | None:
    if not ymd:
        return None
    s = ymd.replace("-", "")[:8]
    if len(s) != 8 or not s.isdigit():
        return None
    return date(int(s[0:4]), int(s[4:6]), int(s[6:8]))


def _format_ymd(d: date) -> str:
    return d.strftime("%Y%m%d")


def default_period_windows(analysis_start_ymd: str, analysis_end_ymd: str) -> PeriodWindows:
    """Compute lookback and follow-through defaults per period-scope-confirmation workflow."""
    start = _parse_ymd(analysis_start_ymd)
    end = _parse_ymd(analysis_end_ymd)
    if not start or not end:
        return PeriodWindows(
            analysis_start_ymd, analysis_end_ymd, "", "", "", ""
        )
    lookback_start = start - timedelta(days=28)
    lookback_end = start - timedelta(days=1)
    follow_start = end + timedelta(days=1)
    follow_end = end + timedelta(days=7)
    return PeriodWindows(
        analysis_period_start=_format_ymd(start),
        analysis_period_end=_format_ymd(end),
        lookback_start=_format_ymd(lookback_start),
        lookback_end=_format_ymd(lookback_end),
        follow_through_start=_format_ymd(follow_start),
        follow_through_end=_format_ymd(follow_end),
    )


def _parse_csv_bytes(data: bytes) -> list[dict[str, str]]:
    text = data.decode("utf-8-sig")
    return list(csv.DictReader(io.StringIO(text)))


def _header_from_csv_bytes(data: bytes) -> list[str]:
    text = data.decode("utf-8-sig")
    return next(csv.reader(io.StringIO(text)), [])


def read_csv(path: Path) -> list[dict[str, str]]:
    """Read a CSV, transparently reconstructing sharded canonical tables.

    For ``<stem>.csv``, if a sibling ``<stem>.parts.json`` exists the listed
    parts are concatenated into the logical table. Missing files still return
    ``[]``. Shard anomalies raise ``CanonicalShardError`` rather than
    silently returning an empty list.
    """
    if path.suffix.lower() == ".csv":
        return read_table_csv(path)
    if not path.is_file():
        return []
    return _parse_csv_bytes(path.read_bytes())


def serialize_csv(fieldnames: list[str], rows: Iterable[dict[str, Any]]) -> bytes:
    """Serialize a canonical CSV as UTF-8 with LF line endings (no BOM, no CRLF)."""
    if not fieldnames:
        raise ValueError(
            "canonical CSV writers require column headers; empty fieldnames are not allowed"
        )
    buf = io.StringIO()
    w = csv.DictWriter(
        buf,
        fieldnames=fieldnames,
        extrasaction="ignore",
        lineterminator=CSV_LINE_TERMINATOR,
    )
    w.writeheader()
    for row in rows:
        w.writerow({k: row.get(k, "") for k in fieldnames})
    return buf.getvalue().encode("utf-8")


@dataclass
class CsvWriteRecord:
    path: Path
    data: bytes


_WRITE_CAPTURE: list[CsvWriteRecord] | None = None


@contextmanager
def capture_csv_writes() -> Iterator[list[CsvWriteRecord]]:
    """Record intended CSV bytes from write_csv (in-memory source, not dest re-read)."""
    global _WRITE_CAPTURE
    bucket: list[CsvWriteRecord] = []
    prev = _WRITE_CAPTURE
    _WRITE_CAPTURE = bucket
    try:
        yield bucket
    finally:
        _WRITE_CAPTURE = prev


def _write_bytes(path: Path, data: bytes) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as f:
        f.write(data)
        f.flush()
        try:
            os.fsync(f.fileno())
        except OSError:
            pass
    return path


def write_csv(path: Path, fieldnames: list[str], rows: Iterable[dict[str, Any]]) -> Path:
    """Write a canonical CSV with explicit LF line endings and fsync.

    Intended bytes are captured when ``capture_csv_writes`` is active so
    destination read-back can compare against the local source, not a
    working-copy stand-in for `{userDatastore}`.
    """
    data = serialize_csv(fieldnames, rows)
    _write_bytes(path, data)
    if _WRITE_CAPTURE is not None:
        _WRITE_CAPTURE.append(CsvWriteRecord(path=path, data=data))
    return path


def table_stem(table_name: str) -> str:
    name = Path(table_name).name
    return name[:-4] if name.lower().endswith(".csv") else name


def parts_manifest_path(directory: Path, table_name: str) -> Path:
    return directory / f"{table_stem(table_name)}.parts.json"


def canonical_table_exists(directory: Path, table_name: str) -> bool:
    """True when a single-file CSV or a parts manifest is present."""
    directory = Path(directory)
    name = Path(table_name).name
    return (directory / name).is_file() or parts_manifest_path(directory, name).is_file()


def _iter_table_artifacts(directory: Path, table_name: str) -> list[Path]:
    directory = Path(directory)
    name = Path(table_name).name
    stem = table_stem(name)
    found: list[Path] = []
    single = directory / name
    if single.exists():
        found.append(single)
    manifest = parts_manifest_path(directory, name)
    if manifest.exists():
        found.append(manifest)
    if directory.is_dir():
        for path in sorted(directory.glob(f"{stem}.g*.part-*.csv")):
            found.append(path)
    return found


def _cleanup_table_artifacts(directory: Path, table_name: str, keep: set[str]) -> None:
    for path in _iter_table_artifacts(directory, table_name):
        if path.name not in keep and path.exists():
            path.unlink()


def _split_rows_for_budget(
    fieldnames: list[str],
    rows: list[dict[str, Any]],
    max_file_bytes: int,
) -> list[list[dict[str, Any]]]:
    """Pack complete CSV records into parts that stay within ``max_file_bytes``.

    A single data row whose encoded size (with header) exceeds the budget is
    still emitted as its own part — records are never split mid-row.
    """
    header = serialize_csv(fieldnames, [])
    header_len = len(header)
    parts: list[list[dict[str, Any]]] = []
    current: list[dict[str, Any]] = []
    current_size = header_len
    for row in rows:
        row_bytes = serialize_csv(fieldnames, [row])[header_len:]
        needed = current_size + len(row_bytes)
        if current and needed > max_file_bytes:
            parts.append(current)
            current = []
            current_size = header_len
        current.append(row)
        current_size += len(row_bytes)
    if current or not parts:
        parts.append(current)
    return parts


def _new_generation(logical_sha256: str) -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    return f"{stamp}{logical_sha256[:8]}"


def write_canonical_csv(
    path: Path,
    fieldnames: list[str],
    rows: Iterable[dict[str, Any]],
    max_file_bytes: int | None = None,
) -> Path:
    """Write a canonical table as a single CSV or as generation-tagged shards.

    When ``max_file_bytes`` is ``None`` or ``0``, or the serialized table is
    within budget, a single ``<stem>.csv`` is written and any prior shards are
    removed. Larger tables are split on complete records into LF-only parts
    with a ``<stem>.parts.json`` manifest (parts first, manifest last).
    """
    path = Path(path)
    row_list = [{k: row.get(k, "") for k in fieldnames} for row in rows]
    data = serialize_csv(fieldnames, row_list)
    if _WRITE_CAPTURE is not None:
        _WRITE_CAPTURE.append(CsvWriteRecord(path=path, data=data))
    budget = int(max_file_bytes) if max_file_bytes else 0
    if budget <= 0 or len(data) <= budget:
        _cleanup_table_artifacts(path.parent, path.name, keep={path.name})
        return _write_bytes(path, data)

    logical_sha = sha256_hex(data)
    generation = _new_generation(logical_sha)
    stem = table_stem(path.name)
    part_row_groups = _split_rows_for_budget(fieldnames, row_list, budget)
    part_entries: list[dict[str, Any]] = []
    keep: set[str] = set()
    for index, group in enumerate(part_row_groups, start=1):
        filename = f"{stem}.g{generation}.part-{index:03d}.csv"
        part_path = path.parent / filename
        part_bytes = serialize_csv(fieldnames, group)
        _write_bytes(part_path, part_bytes)
        keep.add(filename)
        part_entries.append(
            {
                "filename": filename,
                "bytes": len(part_bytes),
                "dataRows": len(group),
                "sha256": sha256_hex(part_bytes),
            }
        )
    manifest = {
        "table": path.name,
        "generation": generation,
        "logicalSha256": logical_sha,
        "logicalBytes": len(data),
        "totalDataRows": len(row_list),
        "header": list(fieldnames),
        "parts": part_entries,
    }
    manifest_name = f"{stem}.parts.json"
    manifest_path = path.parent / manifest_name
    payload = json.dumps(manifest, indent=2) + "\n"
    _write_bytes(manifest_path, payload.encode("utf-8"))
    keep.add(manifest_name)
    _cleanup_table_artifacts(path.parent, path.name, keep=keep)
    return manifest_path


def _load_parts_manifest(manifest_path: Path) -> dict[str, Any]:
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise CanonicalShardError(
            f"{manifest_path.name} is not a readable parts manifest: {exc}"
        ) from exc
    if not isinstance(data, dict):
        raise CanonicalShardError(f"{manifest_path.name} is not a JSON object")
    return data


def _reconstruct_logical_csv(directory: Path, manifest: dict[str, Any], table_name: str) -> bytes:
    """Rebuild logical CSV bytes from a parts manifest. Fail closed on any anomaly."""
    expected_table = manifest.get("table") or table_name
    parts = manifest.get("parts")
    header = manifest.get("header")
    if not isinstance(parts, list) or not parts:
        raise CanonicalShardError(f"{expected_table}: parts manifest lists no parts")
    if not isinstance(header, list) or not header:
        raise CanonicalShardError(f"{expected_table}: parts manifest is missing header")
    expected_header_line = serialize_csv([str(h) for h in header], [])
    header_line: bytes | None = None
    bodies: list[bytes] = []
    total_rows = 0
    for index, part in enumerate(parts, start=1):
        filename = str(part.get("filename") or "")
        if not filename:
            raise CanonicalShardError(f"{expected_table}: part {index} is missing filename")
        part_path = directory / filename
        if not part_path.is_file():
            raise CanonicalShardError(
                f"{expected_table}: missing part file {filename}"
            )
        raw = part_path.read_bytes()
        if not raw:
            raise CanonicalShardError(f"{expected_table}: part {filename} is 0 bytes")
        if is_placeholder_bytes(raw):
            raise CanonicalShardError(
                f"{expected_table}: part {filename} is placeholder-only"
            )
        first_nl = raw.find(b"\n")
        if first_nl < 0:
            raise CanonicalShardError(
                f"{expected_table}: part {filename} is missing a header line"
            )
        part_header = raw[: first_nl + 1]
        part_body = raw[first_nl + 1 :]
        if part_header != expected_header_line:
            raise CanonicalShardError(
                f"{expected_table}: part {filename} header does not match manifest"
            )
        expected_bytes = part.get("bytes")
        if expected_bytes is not None and int(expected_bytes) != len(raw):
            raise CanonicalShardError(
                f"{expected_table}: part {filename} byte-size mismatch: "
                f"expected {expected_bytes} != actual {len(raw)}"
            )
        expected_sha = str(part.get("sha256") or "")
        actual_sha = sha256_hex(raw)
        if expected_sha and expected_sha != actual_sha:
            raise CanonicalShardError(
                f"{expected_table}: part {filename} SHA-256 mismatch: "
                f"expected {expected_sha} != actual {actual_sha}"
            )
        if header_line is None:
            header_line = part_header
        elif part_header != header_line:
            raise CanonicalShardError(
                f"{expected_table}: part {filename} header does not match prior parts"
            )
        data_rows = int(part.get("dataRows") or 0)
        actual_rows = part_body.count(b"\n") if part_body else 0
        if data_rows and actual_rows != data_rows:
            raise CanonicalShardError(
                f"{expected_table}: part {filename} dataRows {data_rows} != actual {actual_rows}"
            )
        total_rows += actual_rows
        bodies.append(part_body)
    logical = (header_line or expected_header_line) + b"".join(bodies)
    logical_sha = str(manifest.get("logicalSha256") or "")
    if logical_sha and logical_sha != sha256_hex(logical):
        raise CanonicalShardError(
            f"{expected_table}: reconstructed logical SHA-256 does not match manifest"
        )
    logical_bytes = manifest.get("logicalBytes")
    if logical_bytes is not None and int(logical_bytes) != len(logical):
        raise CanonicalShardError(
            f"{expected_table}: reconstructed logicalBytes {logical_bytes} != actual {len(logical)}"
        )
    declared_rows = manifest.get("totalDataRows")
    if declared_rows is not None and int(declared_rows) != total_rows:
        raise CanonicalShardError(
            f"{expected_table}: reconstructed totalDataRows {declared_rows} != actual {total_rows}"
        )
    return logical


def canonical_physical_files(directory: Path, table_name: str) -> list[Path]:
    """Physical files for a table in upload order (data parts, then manifest)."""
    directory = Path(directory)
    name = Path(table_name).name
    manifest_path = parts_manifest_path(directory, name)
    single = directory / name
    if manifest_path.is_file():
        manifest = _load_parts_manifest(manifest_path)
        files: list[Path] = []
        for part in manifest.get("parts") or []:
            filename = str(part.get("filename") or "")
            if filename:
                files.append(directory / filename)
        files.append(manifest_path)
        return files
    if single.is_file():
        return [single]
    return []


def logical_canonical_bytes(directory: Path, table_name: str) -> bytes:
    """Return logical CSV bytes for a table (single file or reconstructed shards)."""
    directory = Path(directory)
    name = Path(table_name).name
    single = directory / name
    manifest_path = parts_manifest_path(directory, name)
    if manifest_path.is_file() and single.is_file():
        manifest = _load_parts_manifest(manifest_path)
        logical = _reconstruct_logical_csv(directory, manifest, name)
        single_bytes = single.read_bytes()
        if sha256_hex(single_bytes) == sha256_hex(logical) and len(single_bytes) == len(logical):
            return logical
        raise CanonicalShardError(
            f"{name}: conflicting single-file CSV and {manifest_path.name} "
            "(logical SHA-256 / bytes do not match). Remove one before reading."
        )
    if manifest_path.is_file():
        manifest = _load_parts_manifest(manifest_path)
        declared = str(manifest.get("table") or name)
        if declared != name:
            raise CanonicalShardError(
                f"{manifest_path.name} table {declared!r} does not match {name!r}"
            )
        return _reconstruct_logical_csv(directory, manifest, name)
    if single.is_file():
        return single.read_bytes()
    return b""


def read_canonical_table(directory: Path, table_name: str) -> list[dict[str, str]]:
    data = logical_canonical_bytes(directory, table_name)
    if not data:
        return []
    return _parse_csv_bytes(data)


def read_table_csv(path: Path) -> list[dict[str, str]]:
    """Read ``path`` as a (possibly sharded) CSV table."""
    path = Path(path)
    if path.suffix.lower() != ".csv":
        if not path.is_file():
            return []
        return _parse_csv_bytes(path.read_bytes())
    directory = path.parent
    name = path.name
    manifest_path = parts_manifest_path(directory, name)
    if manifest_path.is_file() or path.is_file():
        return read_canonical_table(directory, name)
    return []


def canonical_row_count(directory: Path, table_name: str) -> int:
    return len(read_canonical_table(directory, table_name))


def canonical_logical_sha256(directory: Path, table_name: str) -> str:
    data = logical_canonical_bytes(directory, table_name)
    return sha256_hex(data) if data else ""


def verify_canonical_table(directory: Path, table_name: str) -> list[str]:
    """Return error strings for a missing or corrupt canonical table; empty = ok."""
    name = Path(table_name).name
    if not canonical_table_exists(directory, name):
        return [f"{name} is missing"]
    try:
        data = logical_canonical_bytes(directory, name)
    except CanonicalShardError as exc:
        return [str(exc)]
    if not data:
        return [f"{name} is missing"]
    if is_placeholder_bytes(data):
        return [f"{name} is placeholder-only"]
    return []


def is_placeholder_bytes(data: bytes) -> bool:
    """True for stub files such as an 11-byte ``placeholder`` write.

    Empty bytes are not treated as placeholder here (0-row tables may be empty);
    callers that expect content should check size separately.
    """
    stripped = (data or b"").strip()
    if not stripped:
        return False
    lower = stripped.lower().replace(b"\r", b"").replace(b"\n", b"")
    if lower == b"placeholder" or (lower.startswith(b"placeholder") and len(stripped) <= 24):
        return True
    # Unresolved shell substitutions such as ``$(cat local.csv)`` are not real files.
    if b"$(cat" in lower or lower.startswith(b"$("):
        return True
    return False


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_sha256_hex(path: Path) -> str:
    if not path.is_file():
        return ""
    return sha256_hex(path.read_bytes())


def verify_csv_readback(
    path: Path,
    expected_headers: list[str] | None = None,
    expected_row_count: int | None = None,
) -> list[str]:
    """Fresh-read a destination CSV: headers, row count, and SHA-256 of raw bytes.

    Existence and non-zero size are not enough — an 11-byte ``placeholder``
    file or a 0-byte remote write must fail. Empty tables still require headers.
    Returns error strings; empty list means the file verified.
    """
    name = path.name
    data = b""
    if path.suffix.lower() == ".csv" and (
        path.is_file() or parts_manifest_path(path.parent, name).is_file()
    ):
        try:
            data = logical_canonical_bytes(path.parent, name)
        except CanonicalShardError as exc:
            return [str(exc)]
    elif path.is_file():
        data = path.read_bytes()
    else:
        return [f"{name} is missing at destination"]
    if not data:
        return [f"{name} is 0 bytes at destination; expected at least CSV headers"]
    if is_placeholder_bytes(data):
        return [f"{name} is placeholder-only ({len(data)} bytes); read-back failed"]
    if not data.strip() and expected_row_count:
        return [f"{name} is empty at destination but expected {expected_row_count} row(s)"]
    digest = sha256_hex(data)
    if len(digest) != 64:
        return [f"{name} SHA-256 read-back failed"]
    rows = _parse_csv_bytes(data)
    header = _header_from_csv_bytes(data)
    errors: list[str] = []
    if expected_headers:
        missing = [h for h in expected_headers if h not in header]
        if missing:
            errors.append(f"{name} CSV headers missing {missing} (got {header})")
    if expected_row_count is not None and len(rows) != expected_row_count:
        errors.append(f"{name} row count {len(rows)} != expected {expected_row_count}")
    return errors


def verify_text_readback(path: Path, min_chars: int = 80) -> list[str]:
    """Read back a delivered markdown report; fail if missing or placeholder-only."""
    name = path.name
    if not path.is_file():
        return [f"{name} is missing at destination"]
    data = path.read_bytes()
    if not data:
        return [f"{name} is 0 bytes at destination"]
    if is_placeholder_bytes(data):
        return [f"{name} is placeholder-only ({len(data)} bytes); read-back failed"]
    digest = sha256_hex(data)
    if len(digest) != 64:
        return [f"{name} SHA-256 read-back failed"]
    text = data.decode("utf-8", errors="replace").strip()
    if len(text) < min_chars:
        return [f"{name} is too short to be a delivered report ({len(text)} chars)"]
    return []


def _fresh_destination_bytes(path: Path) -> bytes:
    """Re-open the destination path and read bytes. Never reuse a write buffer."""
    with path.open("rb") as f:
        return f.read()


def persistence_compare_row(
    *,
    destination: Path,
    local_source: Path | None = None,
    local_bytes: bytes | None = None,
    expected_headers: list[str] | None = None,
    expected_row_count: int | None = None,
    kind: str = "csv",
    min_chars: int = 80,
) -> dict[str, str]:
    """Compare local source bytes to a freshly read destination file.

    Destination must be the bound ``{userDatastore}`` path, never a workspace
    working copy used as a stand-in for persistence. Overall pass requires
    exact SHA-256 equality AND exact byte-size equality.
    """
    name = destination.name
    errors: list[str] = []
    if local_bytes is None:
        if local_source is None or not local_source.is_file():
            errors.append(f"{name} local source is missing; cannot verify destination read-back")
            local_bytes = b""
        else:
            local_bytes = local_source.read_bytes()
    dest_bytes = b""
    if not destination.is_file():
        errors.append(f"{name} is missing at destination")
    else:
        dest_bytes = _fresh_destination_bytes(destination)
        if destination.resolve() == (local_source.resolve() if local_source else destination.resolve()) and local_source is not None:
            # Same path: still require a second fresh read so a 0-byte remote
            # is not attested from an in-memory write buffer.
            dest_bytes = _fresh_destination_bytes(destination)
        if not dest_bytes:
            errors.append(f"{name} is 0 bytes at destination")
        if is_placeholder_bytes(dest_bytes):
            errors.append(f"{name} is placeholder-only ({len(dest_bytes)} bytes) at destination")
        if kind == "csv":
            errors.extend(
                verify_csv_readback(destination, expected_headers, expected_row_count)
            )
        else:
            errors.extend(verify_text_readback(destination, min_chars=min_chars))
    local_digest = sha256_hex(local_bytes) if local_bytes else ""
    dest_digest = sha256_hex(dest_bytes) if dest_bytes else ""
    size_match = len(local_bytes) == len(dest_bytes) and len(dest_bytes) > 0
    hash_match = bool(local_digest) and local_digest == dest_digest and len(dest_digest) == 64
    if dest_bytes and not size_match:
        errors.append(
            f"{name} byte-size mismatch: local {len(local_bytes)} != destination {len(dest_bytes)}"
        )
    if dest_bytes and not hash_match:
        errors.append(
            f"{name} SHA-256 mismatch: local {local_digest or '(empty)'} != destination {dest_digest or '(empty)'}"
        )
    # Dedup errors that verify_csv_readback already reported for the same dest.
    uniq: list[str] = []
    seen: set[str] = set()
    for err in errors:
        if err not in seen:
            seen.add(err)
            uniq.append(err)
    verified = not uniq and size_match and hash_match
    return {
        "Name": name,
        "LocalPath": str(local_source) if local_source else "(in-memory source)",
        "DestinationPath": str(destination),
        "LocalBytes": str(len(local_bytes)),
        "DestinationBytes": str(len(dest_bytes)),
        "LocalSha256": local_digest,
        "DestinationSha256": dest_digest,
        "SizeMatch": str(size_match),
        "HashMatch": str(hash_match),
        "Verified": str(verified),
        "Errors": "; ".join(uniq),
    }


def persistence_verified(rows: list[dict[str, str]]) -> bool:
    if not rows:
        return False
    return all(r.get("Verified") == "True" for r in rows)


def render_persistence_table(rows: list[dict[str, str]]) -> str:
    """Markdown comparison table for the delivered report."""
    if not rows:
        return "_No destination files were verified._"
    lines = [
        "| Name | Local bytes | Dest bytes | Local SHA-256 | Dest SHA-256 | Size | Hash | Verified |",
        "| --- | ---: | ---: | --- | --- | --- | --- | --- |",
    ]
    for r in rows:
        lines.append(
            f"| {r.get('Name', '')} | {r.get('LocalBytes', '')} | {r.get('DestinationBytes', '')} | "
            f"`{r.get('LocalSha256', '')[:16]}` | `{r.get('DestinationSha256', '')[:16]}` | "
            f"{r.get('SizeMatch', '')} | {r.get('HashMatch', '')} | {r.get('Verified', '')} |"
        )
    return "\n".join(lines)


def load_canonical(datastore: Path, name: str) -> list[dict[str, str]]:
    return read_canonical_table(canonical_dir(datastore), name)


def date_range_for_table(rows: list[dict[str, str]], table_name: str) -> tuple[str, str]:
    """Return (min, max) using contract-defined date columns for the table.

    When both ``MinDate`` and ``MaxDate`` columns exist (ingestion_manifest.csv),
    the range is ``min(MinDate)`` through ``max(MaxDate)`` — not min/max of MinDate
    alone, which previously printed ``MinDate to MinDate``.
    """
    if not rows:
        return "", ""
    cols = [c for c in CANONICAL_DATE_COLUMNS.get(table_name, []) if c in rows[0]]
    if not cols:
        return "", ""
    if "MinDate" in cols and "MaxDate" in cols:
        mins = [r.get("MinDate", "")[:10] for r in rows if r.get("MinDate")]
        maxs = [r.get("MaxDate", "")[:10] for r in rows if r.get("MaxDate")]
        if not mins and not maxs:
            return "", ""
        lo = min(mins) if mins else min(maxs)
        hi = max(maxs) if maxs else max(mins)
        return lo, hi
    dates = sorted(r.get(cols[0], "")[:10] for r in rows if r.get(cols[0]))
    if dates:
        return dates[0], dates[-1]
    return "", ""


def file_sha256(path: Path) -> str:
    """16-char SHA-256 prefix for inventory display. Persistence uses full hex."""
    if not path.is_file():
        return ""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def parse_float(val: str | None, default: float = 0.0) -> float:
    if val is None or val == "":
        return default
    try:
        return float(str(val).replace(",", "").replace("$", "").strip())
    except ValueError:
        return default


def ymd_to_iso(ymd: str | None) -> str | None:
    if not ymd or len(ymd) != 8:
        return None
    return f"{ymd[0:4]}-{ymd[4:6]}-{ymd[6:8]}"


def in_period(date_str: str, start_ymd: str | None, end_ymd: str | None) -> bool:
    if not date_str:
        return False
    d = date_str[:10].replace("/", "-")
    if len(d) == 8 and d.isdigit():
        d = ymd_to_iso(d) or d
    start = ymd_to_iso(start_ymd) if start_ymd else None
    end = ymd_to_iso(end_ymd) if end_ymd else None
    if start and d < start:
        return False
    if end and d > end:
        return False
    return True


def work_dir(args_workspace: Path, skill_id: str) -> Path:
    """Skill output directory under the active agent workspace run root."""
    d = args_workspace / skill_id
    d.mkdir(parents=True, exist_ok=True)
    return d


def input_dir(args) -> Path:
    return args.input_dir if args.input_dir else work_dir(args.workspace, "_inputs")


def is_lot_detail_position_raw(raw: str) -> bool:
    """True for E*TRADE lot sub-rows like ``50  09/07/2018`` (share qty + date, no ticker)."""
    stripped = raw.strip()
    return bool(re.match(r"^\d+\s+\d{2}/", stripped))


def is_position_summary_row(row: dict[str, str]) -> bool:
    """True for parent position rows, not lot-detail sub-rows.

    Prefers explicit ``RowType`` (``position_summary`` vs ``lot_detail``) as written
    by the View Summary and lot-level parsers. Falls back to ``PositionRaw``
    markers from older exports (``TICKER +N Shares`` vs ``50  09/07/2018``).
    """
    row_type = (row.get("RowType") or "").strip().lower()
    if row_type:
        return row_type in {ROW_TYPE_POSITION_SUMMARY, "summary", "parent"}
    raw = (row.get("PositionRaw") or "").strip()
    if not raw or is_lot_detail_position_raw(raw):
        return False
    return "Share" in raw or "Shares" in raw


def is_valid_ticker_symbol(sym: str) -> bool:
    """Reject purely numeric tokens (lot quantities misparsed as tickers)."""
    s = (sym or "").strip().upper()
    return bool(s) and not s.isdigit() and any(c.isalpha() for c in s)


def position_symbol(row: dict[str, str]) -> str:
    """Resolve ticker from Symbol column or PositionRaw (E*TRADE lot-level exports)."""
    sym = (row.get("Symbol") or "").strip().upper()
    if sym and is_valid_ticker_symbol(sym):
        return sym
    raw = (row.get("PositionRaw") or "").strip()
    if not raw or is_lot_detail_position_raw(raw):
        return ""
    match = re.match(r"^([A-Z][A-Z0-9._-]*)", raw)
    if not match:
        return ""
    candidate = match.group(1).upper()
    return candidate if is_valid_ticker_symbol(candidate) else ""


def symbols_from_positions(positions: list[dict[str, str]]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for row in positions:
        sym = position_symbol(row)
        if not sym or sym in seen:
            continue
        if sym in ("PORTFOLIO ANALYSIS", "--"):
            continue
        seen.add(sym)
        out.append(sym)
    return sorted(out)
