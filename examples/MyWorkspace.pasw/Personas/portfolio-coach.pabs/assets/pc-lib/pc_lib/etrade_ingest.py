"""E*TRADE raw file staging and classification for datastore ingest."""

from __future__ import annotations

import hashlib
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

from pc_lib.canonical import ResolvedLayout, file_sha256

RAW_SUBFOLDERS = ("account_history", "balances", "orders", "portfolio_lot_level")

# Staged raw names: <YYYYMMDD-HHMMSS>-<12-hex>-<originalFileName>
_STAGED_RAW_NAME = re.compile(r"^\d{8}-\d{6}-[0-9a-fA-F]{12}-(.+)$")


def original_filename_from_stored(path: Path | str) -> str:
    """Return the original upload name from a staged raw filename.

    Staging writes ``<timestamp>-<hashPrefix>-<originalFileName>``. Rebuild must
    record that original (e.g. ``PortfolioDownload7732.csv``), not the staged name.
    """
    name = path.name if isinstance(path, Path) else Path(str(path)).name
    match = _STAGED_RAW_NAME.match(name)
    return match.group(1) if match else name


def full_file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def classify_raw_subfolder(path: Path) -> str | None:
    name = path.name.lower()
    if "order" in name:
        return "orders"
    if "history" in name:
        return "account_history"
    # View Summary / All Positions before generic "summary" (balances).
    if (
        "portfolio" in name
        or "position" in name
        or "lot" in name
        or "all positions" in name
        or "view summary" in name
    ):
        return "portfolio_lot_level"
    if "balance" in name:
        return "balances"
    if "summary" in name:
        try:
            head = path.read_text(encoding="utf-8-sig", errors="replace")[:2000].lower()
        except OSError:
            return "balances"
        if "view summary" in head or "all positions" in head or "last price" in head:
            return "portfolio_lot_level"
        return "balances"
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return None
    head = text[:2000].lower()
    first = text.splitlines()[0].lower() if text else ""
    if "order" in first:
        return "orders"
    if "history" in first or "date / time" in head:
        return "account_history"
    if "view summary" in head or "all positions" in head or first.strip() == "account summary":
        return "portfolio_lot_level"
    if "last price" in head and "value $" in head and "symbol" in head:
        return "portfolio_lot_level"
    if "all accounts" in first and "account\"" in head:
        return "balances"
    if "position" in first:
        return "portfolio_lot_level"
    return None


def _existing_raw_hashes(raw_root: Path) -> set[str]:
    hashes: set[str] = set()
    for sub in RAW_SUBFOLDERS:
        folder = raw_root / sub
        if not folder.is_dir():
            continue
        for f in folder.iterdir():
            if f.is_file():
                hashes.add(full_file_sha256(f))
    return hashes


def _stored_path(layout: ResolvedLayout, subfolder: str, filename: str) -> str:
    if layout.name == "standard":
        return f"data/raw/etrade/{subfolder}/{filename}"
    return f"raw/etrade/{subfolder}/{filename}"


def stage_inputs(datastore: Path, layout: ResolvedLayout) -> tuple[list[dict[str, str]], list[str]]:
    """Copy new files from inputs/ into raw subfolders. Returns staged rows and messages."""
    inputs_dir = datastore / "inputs"
    messages: list[str] = []
    staged: list[dict[str, str]] = []
    if not inputs_dir.is_dir() or not any(inputs_dir.iterdir()):
        messages.append("No session attachments in inputs/; staging skipped.")
        return staged, messages

    existing = _existing_raw_hashes(layout.raw_etrade)
    ts = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")

    for src in sorted(inputs_dir.rglob("*")):
        if not src.is_file():
            continue
        subfolder = classify_raw_subfolder(src)
        if not subfolder:
            messages.append(f"Skipped unclassified attachment: {src.name}")
            continue
        digest = full_file_sha256(src)
        if digest in existing:
            messages.append(f"Duplicate skipped (hash match): {src.name}")
            staged.append(
                {
                    "OriginalFileName": src.name,
                    "Action": "skipped_duplicate",
                    "Subfolder": subfolder,
                    "SourceHash": digest,
                    "StoredFileName": "",
                }
            )
            continue
        dest_name = f"{ts}-{digest[:12]}-{src.name}"
        dest_dir = layout.raw_etrade / subfolder
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / dest_name
        shutil.copy2(src, dest)
        existing.add(digest)
        messages.append(f"Staged {src.name} -> {subfolder}/{dest_name}")
        staged.append(
            {
                "OriginalFileName": src.name,
                "Action": "staged",
                "Subfolder": subfolder,
                "SourceHash": digest,
                "StoredFileName": dest_name,
                "RawStoredPath": _stored_path(layout, subfolder, dest_name),
                "SourceRelativePath": f"inputs/{src.relative_to(inputs_dir).as_posix()}",
            }
        )
    return staged, messages


def masked_account_from_label(label: str) -> str:
    """Extract a masked account token from an E*TRADE account label.

    Recognizes both ``xNNNN`` (``Traditional IRA - x9001``) and
    ``<Account Type> -NNNN`` (``Traditional IRA -9001``, ``Roth IRA -9002``,
    ``Individual -9003``). Returns canonical ``xNNNN`` so AccountId fallback
    is ``MASKED_XNNNN``.
    """
    if not label:
        return ""
    m = re.search(r"[xX](\d{4})\b", label)
    if m:
        return f"x{m.group(1)}"
    m = re.search(r"-(\d{4})\b", label)
    if m:
        return f"x{m.group(1)}"
    return ""


_GENERATED_AT_RE = re.compile(
    r"Generated at\s+(\w+\s+\d{1,2}\s+\d{4}\s+\d{1,2}:\d{2}\s+[AP]M)\s+(ET|EST|EDT)\b",
    re.I,
)


def parse_generated_at(text: str) -> tuple[str, str]:
    """Parse ``Generated at <Mon DD YYYY HH:MM AM/PM ET>`` footer timestamps."""
    m = _GENERATED_AT_RE.search(text or "")
    if not m:
        return "", ""
    try:
        dt = datetime.strptime(m.group(1), "%b %d %Y %I:%M %p")
        tz = m.group(2).upper()
        if tz == "ET":
            tz = "EST"
        return dt.strftime("%Y-%m-%d %H:%M:%S"), tz
    except ValueError:
        return "", ""


def parse_export_title(title_line: str) -> tuple[str, str]:
    """Return (ExportedAtLocal, ExportedAtTimeZone) from E*TRADE title or footer."""
    tz = "EST"
    if " EDT" in title_line.upper():
        tz = "EDT"
    elif " EST" in title_line.upper() or " ET" in title_line.upper():
        tz = "EST"
    m = re.search(r"as of (\d{2}/\d{2}/\d{2}) at (\d{1,2}:\d{2} [AP]M)", title_line, re.I)
    if m:
        date_part, time_part = m.group(1), m.group(2)
        try:
            dt = datetime.strptime(f"{date_part} {time_part}", "%m/%d/%y %I:%M %p")
            return dt.strftime("%Y-%m-%d %H:%M:%S"), tz
        except ValueError:
            pass
    generated, gen_tz = parse_generated_at(title_line)
    if generated:
        return generated, gen_tz or tz
    return "", tz
