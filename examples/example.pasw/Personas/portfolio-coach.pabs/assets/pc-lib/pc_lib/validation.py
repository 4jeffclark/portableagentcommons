"""Fail-closed datastore validation helpers.

``validation_metrics`` reports local schema/reconciliation outcomes. Ingest and
inventory skills keep that as ``localValidationPass`` and set overall
``validationPass = localValidationPass and persistenceVerified``.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import re
from pc_lib.analytics import symbols_from_positions, total_market_value
from pc_lib.canonical import (
    CANONICAL_TABLES,
    CanonicalShardError,
    canonical_dir,
    canonical_table_exists,
    file_sha256_hex,
    load_canonical,
    parse_float,
    raw_dir,
    verify_canonical_table,
)


def hashes_match(expected: str, actual: str) -> bool:
    """Compare SHA-256 hex digests. Full hashes or a prefix of at least 16 chars match."""
    exp = (expected or "").strip().lower()
    act = (actual or "").strip().lower()
    if not exp or not act:
        return False
    if exp == act:
        return True
    shorter, longer = (exp, act) if len(exp) <= len(act) else (act, exp)
    return len(shorter) >= 16 and longer.startswith(shorter)


def market_value_reconciles(
    computed: float,
    reported: float,
    rel_tol: float = 0.001,
    abs_tol: float = 0.02,
) -> bool:
    """True when computed NAV (positions MV + PortfolioCashOnDeposit) matches TOTAL."""
    return abs(computed - reported) <= max(abs_tol, rel_tol * max(abs(reported), abs(computed), 1.0))


def portfolio_cash_on_deposit(cash_rows: list[dict[str, str]]) -> float:
    """Sum PortfolioCashOnDeposit only — do not add overlapping BP / withdraw fields."""
    total = 0.0
    for row in cash_rows:
        if (row.get("CashConcept") or "") == "PortfolioCashOnDeposit":
            total += parse_float(row.get("Amount"))
    return total


def raw_portfolio_has_cash_marker(raw_etrade: Path) -> bool:
    """True when a portfolio raw export contains a CASH or Cash on Deposit row."""
    folder = raw_etrade / "portfolio_lot_level"
    if not folder.is_dir():
        return False
    for path in folder.iterdir():
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8-sig", errors="replace")
        except OSError:
            continue
        if re.search(r"(?im)^CASH\b", text) or re.search(r"(?i)cash on deposit", text):
            return True
    return False


def _raw_portfolio_present(raw_etrade: Path) -> bool:
    folder = raw_etrade / "portfolio_lot_level"
    if not folder.is_dir():
        return False
    return any(p.is_file() for p in folder.iterdir())


def collect_fail_closed_errors(
    *,
    raw_etrade: Path,
    canonical: Path,
    positions: list[dict[str, str]],
    manifest_rows: list[dict[str, str]],
    extra_zero_row_paths: list[str] | None = None,
    reported_totals: list[tuple[str, float, float]] | None = None,
    hash_drift: bool = False,
    cash_rows: list[dict[str, str]] | None = None,
    cash_expected: bool | None = None,
) -> list[str]:
    """Return explicit error reasons. Empty list means validation may still pass other checks."""
    errors: list[str] = []
    cash_rows = cash_rows or []

    zero_row_paths = list(extra_zero_row_paths or [])
    for row in manifest_rows:
        stored = row.get("RawStoredPath") or row.get("OriginalFileName") or ""
        count_raw = (row.get("RowCount") or "").strip()
        if count_raw == "0":
            if stored and stored not in zero_row_paths:
                zero_row_paths.append(stored)
    for stored in zero_row_paths:
        errors.append(f"raw export {stored or '(unnamed)'} parsed to 0 rows")

    if _raw_portfolio_present(raw_etrade):
        if not canonical_table_exists(canonical, "positions_lot_level.csv"):
            errors.append(
                "required canonical file positions_lot_level.csv is missing "
                "while portfolio raw exports exist"
            )
        elif not positions:
            errors.append(
                "required canonical file positions_lot_level.csv has 0 rows "
                "while portfolio raw exports exist"
            )
        expect_cash = raw_portfolio_has_cash_marker(raw_etrade) if cash_expected is None else cash_expected
        if expect_cash:
            deposits = [
                r for r in cash_rows if (r.get("CashConcept") or "") == "PortfolioCashOnDeposit"
            ]
            if not canonical_table_exists(canonical, "cash.csv"):
                errors.append(
                    "required canonical file cash.csv is missing while portfolio "
                    "raw exports contain CASH"
                )
            elif not deposits:
                errors.append(
                    "cash.csv has no PortfolioCashOnDeposit rows while portfolio "
                    "raw exports contain CASH"
                )

    symbol_count = len(symbols_from_positions(positions))
    if positions or symbol_count:
        computed = total_market_value(positions)
        if computed == 0:
            errors.append(
                f"positions exist ({len(positions)} rows, {symbol_count} symbols) "
                "yet total computed MarketValue is 0"
            )

    for label, computed, reported in reported_totals or []:
        if reported is None:
            continue
        if not market_value_reconciles(computed, reported):
            errors.append(
                f"computed NAV (positions MV + PortfolioCashOnDeposit) {computed:.2f} "
                f"does not reconcile with export reported TOTAL {reported:.2f} ({label})"
            )

    if hash_drift:
        errors.append(
            "ingestion_manifest.csv SourceHash does not match on-disk SHA-256 "
            "(raw bytes, no newline normalization)"
        )

    return errors


def validation_metrics(errors: list[str], orders_dedup: int, history_dedup: int) -> dict[str, Any]:
    reasons = list(errors)
    if orders_dedup:
        reasons.append(f"orders.csv dedup violations: {orders_dedup}")
    if history_dedup:
        reasons.append(f"account_history.csv dedup violations: {history_dedup}")
    return {
        "validationPass": str(not reasons),
        "validationErrors": "; ".join(reasons) if reasons else "",
        "validationErrorCount": str(len(reasons)),
        "ordersDedupViolations": str(orders_dedup),
        "accountHistoryDedupViolations": str(history_dedup),
    }


def collect_datastore_integrity_errors(datastore: Path) -> list[str]:
    """Fail-closed checks for sharded canonical tables and raw SourceHash.

    Missing tables are reported only when a parts manifest or file is corrupt,
    or when a present ingestion_manifest.csv row fails a raw hash check.
    Empty/absent optional tables do not fail composition on a minimal datastore.
    """
    errors: list[str] = []
    try:
        canon = canonical_dir(datastore)
        raw_root = raw_dir(datastore)
    except Exception as exc:  # noqa: BLE001
        return [f"datastore layout is unusable: {exc}"]

    if canon.is_dir():
        for path in sorted(canon.glob("*.parts.json")):
            table = path.name[: -len(".parts.json")] + ".csv"
            errors.extend(verify_canonical_table(canon, table))
        for table in CANONICAL_TABLES:
            single = canon / table
            if single.is_file() and not (canon / f"{Path(table).stem}.parts.json").is_file():
                if is_placeholder_bytes_safe(single):
                    errors.append(f"{table} is placeholder-only")

    try:
        manifest_rows = load_canonical(datastore, "ingestion_manifest.csv")
    except CanonicalShardError as exc:
        errors.append(str(exc))
        manifest_rows = []

    root = datastore.expanduser().resolve()
    for row in manifest_rows:
        stored = (row.get("RawStoredPath") or "").replace("\\", "/").strip().lstrip("./")
        expected = (row.get("SourceHash") or "").strip()
        if not stored or not expected:
            continue
        path = root / stored
        if not path.is_file():
            # layout-relative fallback
            path = raw_root / Path(stored).name
        if not path.is_file():
            errors.append(f"raw file {stored} listed in ingestion_manifest.csv is missing")
            continue
        actual = file_sha256_hex(path)
        if not hashes_match(expected, actual):
            errors.append(
                f"raw file {stored} SHA-256 {actual} does not match manifest SourceHash {expected}"
            )
    return errors


def is_placeholder_bytes_safe(path: Path) -> bool:
    from pc_lib.canonical import is_placeholder_bytes

    try:
        return is_placeholder_bytes(path.read_bytes())
    except OSError:
        return False


def parse_reported_total(value: str | None) -> float | None:
    if value is None or str(value).strip() == "":
        return None
    parsed = parse_float(value, default=float("nan"))
    if parsed != parsed:  # NaN
        return None
    return parsed
