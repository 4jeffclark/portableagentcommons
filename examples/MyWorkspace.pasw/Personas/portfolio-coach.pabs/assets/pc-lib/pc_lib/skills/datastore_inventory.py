"""Datastore inventory skill."""

from __future__ import annotations

import json
from pathlib import Path

from pc_lib.analytics import snapshot_dates, total_market_value
from pc_lib.canonical import (
    ACCOUNT_HISTORY_DEDUP_KEYS,
    CANONICAL_TABLES,
    CONTENT_HASH_ALGO,
    CONTENT_HASH_NEWLINE_NORMALIZATION,
    DERIVED_CANONICAL_TABLES,
    ORDER_DEDUP_KEYS,
    CanonicalShardError,
    DatastoreLayoutError,
    canonical_dir,
    canonical_logical_sha256,
    canonical_physical_files,
    canonical_table_exists,
    date_range_for_table,
    file_sha256,
    load_canonical,
    raw_dir,
    validate_layout,
    verify_canonical_table,
    work_dir,
    write_csv,
)
from pc_lib.persona_meta import persona_metadata
from pc_lib.cli import SkillArgs, SkillResult
from pc_lib.etrade_ingest import full_file_sha256
from pc_lib.etrade_rebuild import parse_portfolio_export
from pc_lib.validation import (
    collect_fail_closed_errors,
    hashes_match,
    portfolio_cash_on_deposit,
    validation_metrics,
)

RAW_SUBFOLDERS = ("account_history", "balances", "orders", "portfolio_lot_level")


def _row_matches_raw_file(row: dict[str, str], path: Path) -> bool:
    stored = _normalize_stored_path(row.get("RawStoredPath") or "")
    return stored.endswith(path.name) or path.name in stored.split("/")[-1]


def _canonical_reported_totals(
    raw_root: Path,
    positions: list[dict[str, str]],
    cash_rows: list[dict[str, str]],
) -> list[tuple[str, float, float]]:
    """Reconcile each export TOTAL against canonical positions MV + cash on deposit.

    Prefers on-disk canonical rows so empty cash.csv / stale lots fail inventory
    even if a live re-parse of the raw file would now be correct.
    """
    folder = raw_root / "portfolio_lot_level"
    if not folder.is_dir():
        return []
    out: list[tuple[str, float, float]] = []
    for path in sorted(folder.iterdir()):
        if not path.is_file():
            continue
        parsed = parse_portfolio_export(path, "", path.name)
        reported = parsed.get("reportedTotalMarketValue")
        if reported is None:
            continue
        file_pos = [r for r in positions if _row_matches_raw_file(r, path)]
        file_cash = [r for r in cash_rows if _row_matches_raw_file(r, path)]
        if file_pos or file_cash:
            computed = total_market_value(file_pos) + portfolio_cash_on_deposit(file_cash)
        else:
            computed = total_market_value(parsed["positions"]) + portfolio_cash_on_deposit(parsed["cash"])
        out.append((path.name, computed, float(reported)))
    return out


def _normalize_stored_path(path: str) -> str:
    return path.replace("\\", "/").strip().lstrip("./")


def _on_disk_raw_files(datastore: Path, raw_root: Path) -> dict[str, Path]:
    """Map datastore-relative posix paths to on-disk files."""
    root = datastore.expanduser().resolve()
    files: dict[str, Path] = {}
    for sub in RAW_SUBFOLDERS:
        folder = raw_root / sub
        if not folder.is_dir():
            continue
        for path in folder.iterdir():
            if path.is_file():
                files[path.relative_to(root).as_posix()] = path
    return files


def _on_disk_raw_paths(datastore: Path, raw_root: Path) -> set[str]:
    return set(_on_disk_raw_files(datastore, raw_root))


def _manifest_path_aliases(stored: str) -> set[str]:
    normalized = _normalize_stored_path(stored)
    if not normalized:
        return set()
    aliases = {normalized}
    if normalized.startswith("data/raw/"):
        aliases.add(normalized[len("data/") :])
    elif normalized.startswith("raw/"):
        aliases.add(f"data/{normalized}")
    return aliases


def _detect_manifest_drift(
    datastore: Path,
    raw_root: Path,
    manifest_rows: list[dict[str, str]],
) -> tuple[list[dict[str, str]], list[str]]:
    """Compare manifest paths AND SHA-256 content hashes against on-disk raw files.

    SourceHash is SHA-256 of the file's raw bytes with no CRLF/LF normalization
    (see CONTENT_HASH_NEWLINE_NORMALIZATION = "none"). The same digest is written
    at ingest time by full_file_sha256.
    """
    on_disk_files = _on_disk_raw_files(datastore, raw_root)
    on_disk = set(on_disk_files)
    manifest_by_path: dict[str, dict[str, str]] = {}
    manifest_aliases: set[str] = set()
    for row in manifest_rows:
        stored = _normalize_stored_path(row.get("RawStoredPath", ""))
        if not stored:
            continue
        manifest_by_path[stored] = row
        manifest_aliases.update(_manifest_path_aliases(stored))

    drift_rows: list[dict[str, str]] = []
    for stored, row in manifest_by_path.items():
        hits = _manifest_path_aliases(stored) & on_disk
        if not hits:
            drift_rows.append(
                {
                    "DriftType": "manifest_missing_on_disk",
                    "RawStoredPath": stored,
                    "SourceHash": row.get("SourceHash", ""),
                    "ExportType": row.get("ExportType", ""),
                    "Details": "ingestion_manifest.csv references a raw file that is absent on disk",
                }
            )
            continue
        disk_rel = sorted(hits)[0]
        disk_path = on_disk_files[disk_rel]
        actual = full_file_sha256(disk_path)
        expected = row.get("SourceHash", "")
        if expected and not hashes_match(expected, actual):
            drift_rows.append(
                {
                    "DriftType": "content_hash_mismatch",
                    "RawStoredPath": stored,
                    "SourceHash": expected,
                    "ExportType": row.get("ExportType", ""),
                    "Details": (
                        f"on-disk {CONTENT_HASH_ALGO} {actual} does not match manifest "
                        f"SourceHash {expected} (raw bytes, newline normalization="
                        f"{CONTENT_HASH_NEWLINE_NORMALIZATION})"
                    ),
                }
            )

    for disk_path in sorted(on_disk):
        if disk_path not in manifest_aliases:
            drift_rows.append(
                {
                    "DriftType": "disk_not_in_manifest",
                    "RawStoredPath": disk_path,
                    "SourceHash": "",
                    "ExportType": "",
                    "Details": "raw file on disk is not listed in ingestion_manifest.csv",
                }
            )

    messages: list[str] = []
    if drift_rows:
        missing = sum(1 for row in drift_rows if row["DriftType"] == "manifest_missing_on_disk")
        extra = sum(1 for row in drift_rows if row["DriftType"] == "disk_not_in_manifest")
        hash_mismatch = sum(1 for row in drift_rows if row["DriftType"] == "content_hash_mismatch")
        messages.append(
            f"Manifest drift detected: {missing} manifest entry/entries missing on disk, "
            f"{extra} on-disk file(s) not in manifest, "
            f"{hash_mismatch} content-hash mismatch(es). See RawManifestDrift.csv."
        )
    return drift_rows, messages


def _count_rows(rows: list[dict]) -> int:
    return len(rows)


def _account_activity_range(rows: list[dict], account_id: str, col: str) -> tuple[str, str]:
    subset = [r for r in rows if r.get("AccountId") == account_id and r.get(col)]
    if not subset:
        return "", ""
    dates = sorted(r.get(col, "")[:10] for r in subset)
    return dates[0], dates[-1]


def _latest_value(rows: list[dict], account_id: str, date_col: str, value_col: str) -> str:
    subset = [r for r in rows if r.get("AccountId") == account_id and r.get(date_col)]
    if not subset:
        return ""
    latest = max(subset, key=lambda r: r.get(date_col, ""))
    return latest.get(value_col, "")


def _dedup_key_violations(rows: list[dict], keys: list[str]) -> int:
    seen: set[tuple[str, ...]] = set()
    dupes = 0
    for row in rows:
        key = tuple(row.get(k, "") for k in keys)
        if key in seen:
            dupes += 1
        seen.add(key)
    return dupes


def _build_section_fragments(
    layout_name: str,
    inventory_rows: list[dict],
    coverage_rows: list[dict],
    metrics: dict[str, str],
    derived_rows: list[dict[str, str]],
) -> dict[str, str]:
    canon_count = len([r for r in inventory_rows if r.get("ArtifactType") == "canonical"])
    derived_count = len([r for r in inventory_rows if r.get("ArtifactType") == "derived"])
    raw_count = len([r for r in inventory_rows if r.get("ArtifactType") == "raw"])
    orders_row = next((r for r in inventory_rows if r.get("Name") == "orders.csv"), {})

    derived_lines = []
    for row in derived_rows:
        name = row.get("Name", "")
        rows = row.get("RowCount", "0")
        dmin = row.get("DateMin", "")
        dmax = row.get("DateMax", "")
        range_text = f"{dmin} -> {dmax}" if dmin and dmax else "n/a"
        derived_lines.append(f"- `{name}`: {rows} rows ({range_text})")

    section4 = (
        "Cash and income derived tables profiled from canonical rebuild output. "
        f"Cash table present: {metrics.get('cashTablePresent', 'false')}.\n\n"
        + ("\n".join(derived_lines) if derived_lines else "- No derived tables present on disk.")
    )

    manifest_rows = metrics.get("ingestionManifestRows", "0")
    drift_note = ""
    if metrics.get("manifestDriftDetected") == "True":
        drift_note = (
            f" **Manifest drift:** {metrics.get('manifestMissingOnDiskCount', '0')} manifest "
            f"entry/entries missing on disk; {metrics.get('diskNotInManifestCount', '0')} on-disk "
            "file(s) not in manifest. See `RawManifestDrift.csv`."
        )

    section5 = (
        f"Layout resolved: {layout_name}. "
        f"Order dedup key violations: {metrics.get('ordersDedupViolations', '0')}. "
        f"Account history dedup violations: {metrics.get('accountHistoryDedupViolations', '0')}. "
        f"Manifest rows: {manifest_rows}; on-disk raw files: {raw_count}. "
        f"Manifest drift: {'detected' if metrics.get('manifestDriftDetected') == 'True' else 'none'}. "
        f"Content-hash mismatches: {metrics.get('contentHashMismatchCount', '0')}. "
        f"localValidationPass: {metrics.get('localValidationPass', 'unknown')}; "
        f"persistenceVerified: {metrics.get('persistenceVerified', 'unknown')}; "
        f"validationPass: {metrics.get('validationPass', 'unknown')}"
        + (
            f" ({metrics.get('validationErrors')})"
            if metrics.get("validationErrors")
            else ""
        )
        + ". See `Metrics.csv` for summary flags."
    )

    return {
        "section1_inventory": (
            f"Datastore layout: **{layout_name}**. "
            f"Indexed {raw_count} raw file(s), {canon_count} core canonical table(s), "
            f"and {derived_count} derived table(s). "
            f"Ingestion manifest lists {manifest_rows} raw export(s).{drift_note} "
            f"See `DataStoreInventory.csv` for row counts, date ranges, and hashes."
        ),
        "section2_account_coverage": (
            f"Profiled {len(coverage_rows)} account(s). "
            "Per-account activity ranges, balances, and row counts are in `AccountCoverage.csv`."
        ),
        "section3_activity_coverage": (
            "Activity coverage derived from canonical orders and account_history tables. "
            f"Orders date range (canonical): {orders_row.get('DateMin', 'n/a')} → {orders_row.get('DateMax', 'n/a')}. "
            f"Position snapshots: {metrics.get('positionSnapshotCount', '0')} "
            f"({metrics.get('positionSnapshotDateMin', 'n/a')} → {metrics.get('positionSnapshotDateMax', 'n/a')})."
            + (
                " **Warning:** fewer than two position snapshots — period weight reconstruction may use earliest-snapshot fallback."
                if metrics.get("positionSnapshotSparseWarn") == "True"
                else ""
            )
        ),
        "section4_cash_income": section4,
        "section5_data_quality": section5,
    }


def run(args: SkillArgs) -> SkillResult:
    try:
        layout = validate_layout(args.datastore)
    except DatastoreLayoutError as exc:
        return SkillResult(skill="datastore-inventory", status="error", messages=[str(exc)])

    out = work_dir(args.workspace, "datastore-inventory")
    canon = canonical_dir(args.datastore)
    raw = raw_dir(args.datastore)
    messages = list(layout.warnings)

    inventory_rows: list[dict[str, str]] = []
    for sub in RAW_SUBFOLDERS:
        folder = raw / sub
        if folder.is_dir():
            for f in sorted(folder.glob("*")):
                if f.is_file():
                    inventory_rows.append(
                        {
                            "ArtifactType": "raw",
                            "Name": f.name,
                            "Subfolder": sub,
                            "RowCount": "",
                            "DateMin": "",
                            "DateMax": "",
                            "Sha256Prefix": file_sha256(f),
                        }
                    )

    core_tables = [n for n in CANONICAL_TABLES if n not in DERIVED_CANONICAL_TABLES]
    shard_errors: list[str] = []

    def _profile_table(name: str, artifact_type: str) -> dict[str, str]:
        rows: list[dict[str, str]] = []
        sha_prefix = ""
        try:
            if canonical_table_exists(canon, name):
                rows = load_canonical(args.datastore, name)
                sha_prefix = canonical_logical_sha256(canon, name)[:16]
        except CanonicalShardError as exc:
            shard_errors.append(str(exc))
        dmin, dmax = date_range_for_table(rows, name)
        return {
            "ArtifactType": artifact_type,
            "Name": name,
            "Subfolder": "canonical",
            "RowCount": str(_count_rows(rows)),
            "DateMin": dmin,
            "DateMax": dmax,
            "Sha256Prefix": sha_prefix,
        }

    for name in core_tables:
        inventory_rows.append(_profile_table(name, "canonical"))
        for physical in canonical_physical_files(canon, name):
            if physical.suffix.lower() == ".csv" and physical.name == name:
                continue
            inventory_rows.append(
                {
                    "ArtifactType": "canonical_shard",
                    "Name": physical.name,
                    "Subfolder": "canonical",
                    "RowCount": "",
                    "DateMin": "",
                    "DateMax": "",
                    "Sha256Prefix": file_sha256(physical) if physical.is_file() else "",
                }
            )

    derived_inventory_rows: list[dict[str, str]] = []
    for name in DERIVED_CANONICAL_TABLES:
        derived_inventory_rows.append(_profile_table(name, "derived"))
        inventory_rows.append(derived_inventory_rows[-1])
        for physical in canonical_physical_files(canon, name):
            if physical.suffix.lower() == ".csv" and physical.name == name:
                continue
            inventory_rows.append(
                {
                    "ArtifactType": "canonical_shard",
                    "Name": physical.name,
                    "Subfolder": "canonical",
                    "RowCount": "",
                    "DateMin": "",
                    "DateMax": "",
                    "Sha256Prefix": file_sha256(physical) if physical.is_file() else "",
                }
            )

    def _load(name: str) -> list[dict[str, str]]:
        try:
            return load_canonical(args.datastore, name)
        except CanonicalShardError as exc:
            shard_errors.append(str(exc))
            return []

    orders = _load("orders.csv")
    history = _load("account_history.csv")
    balances = _load("balances.csv")
    positions = _load("positions_lot_level.csv")
    pos_snaps = snapshot_dates(positions)
    pos_snap_count = len(pos_snaps)
    pos_snap_min = pos_snaps[0] if pos_snaps else ""
    pos_snap_max = pos_snaps[-1] if pos_snaps else ""
    pos_snap_sparse = pos_snap_count < 2

    accounts = _load("accounts.csv")

    coverage_rows: list[dict[str, str]] = []
    for acct in accounts:
        aid = acct.get("AccountId", "")
        acct_orders = [r for r in orders if r.get("AccountId") == aid]
        acct_history = [r for r in history if r.get("AccountId") == aid]
        order_dmin, order_dmax = _account_activity_range(acct_orders, aid, "Date")
        hist_dmin, hist_dmax = _account_activity_range(acct_history, aid, "ActivityDate")
        if not hist_dmin:
            hist_dmin, hist_dmax = _account_activity_range(acct_history, aid, "ActivityDateTime")
        latest_balance = _latest_value(balances, aid, "AsOfLocal", "LiveAccountValue")
        latest_as_of = _latest_value(balances, aid, "AsOfLocal", "AsOfLocal")
        gaps: list[str] = []
        if not acct_orders:
            gaps.append("no_orders")
        if not acct_history:
            gaps.append("no_account_history")
        if not latest_as_of:
            gaps.append("no_balance_snapshot")
        coverage_rows.append(
            {
                "AccountId": aid,
                "MaskedAccount": acct.get("MaskedAccount", ""),
                "AccountLabel": acct.get("AccountLabel", ""),
                "OrderRows": str(len(acct_orders)),
                "AccountHistoryRows": str(len(acct_history)),
                "OrderDateMin": order_dmin,
                "OrderDateMax": order_dmax,
                "ActivityDateMin": hist_dmin,
                "ActivityDateMax": hist_dmax,
                "LatestBalanceAsOf": latest_as_of,
                "LatestLiveAccountValue": latest_balance,
                "PositionRows": str(len([r for r in positions if r.get("AccountId") == aid])),
                "CoverageGaps": ";".join(gaps) if gaps else "",
                "Notes": "",
            }
        )

    orders_dedup = _dedup_key_violations(orders, list(ORDER_DEDUP_KEYS))
    history_dedup = _dedup_key_violations(history, list(ACCOUNT_HISTORY_DEDUP_KEYS))
    cash_rows = _load("cash.csv")
    manifest_rows = _load("ingestion_manifest.csv")
    drift_rows, drift_messages = _detect_manifest_drift(args.datastore, raw, manifest_rows)
    raw_file_count = len([r for r in inventory_rows if r["ArtifactType"] == "raw"])
    missing_on_disk = sum(1 for row in drift_rows if row["DriftType"] == "manifest_missing_on_disk")
    not_in_manifest = sum(1 for row in drift_rows if row["DriftType"] == "disk_not_in_manifest")
    hash_mismatch = sum(1 for row in drift_rows if row["DriftType"] == "content_hash_mismatch")
    reported_totals = _canonical_reported_totals(raw, positions, cash_rows)
    table_errors: list[str] = []
    for name in CANONICAL_TABLES:
        if canonical_table_exists(canon, name):
            table_errors.extend(verify_canonical_table(canon, name))
    local_fail = collect_fail_closed_errors(
        raw_etrade=raw,
        canonical=canon,
        positions=positions,
        manifest_rows=manifest_rows,
        hash_drift=hash_mismatch > 0,
        cash_rows=cash_rows,
        reported_totals=reported_totals,
    )
    local_fail = list(local_fail) + shard_errors + table_errors
    local_metrics = validation_metrics(local_fail, orders_dedup, history_dedup)
    local_pass = local_metrics["validationPass"] == "True"
    persist_ok = False
    persist_rows: list[dict[str, str]] = []
    persist_msgs: list[str] = []
    if getattr(args, "transfer_plan", None) and getattr(args, "remote_snapshot", None):
        from pc_lib.transfer_plan import load_transfer_plan, verify_transfer_plan

        try:
            plan = load_transfer_plan(args.transfer_plan)
            persist_ok, persist_rows, persist_msgs = verify_transfer_plan(plan, args.remote_snapshot)
        except (OSError, ValueError) as exc:
            persist_ok = False
            persist_msgs = [f"transfer plan verification failed: {exc}"]
    elif getattr(args, "remote_verified", False):
        persist_ok = True
    overall_fail = list(local_fail)
    overall_fail.extend(persist_msgs)
    val_metrics = validation_metrics(overall_fail, orders_dedup, history_dedup)
    overall_pass = bool(local_pass and persist_ok)
    val_metrics["validationPass"] = str(overall_pass)

    metrics: dict[str, str] = {
        "canonicalTableCount": str(
            sum(1 for n in core_tables if canonical_table_exists(canon, n))
        ),
        "derivedTableCount": str(
            sum(1 for n in DERIVED_CANONICAL_TABLES if canonical_table_exists(canon, n))
        ),
        "rawFileCount": str(raw_file_count),
        "layoutResolved": layout.name,
        "cashTablePresent": str(canonical_table_exists(canon, "cash.csv")),
        "ingestionManifestRows": str(len(manifest_rows)),
        "manifestDriftDetected": str(bool(drift_rows)),
        "manifestMissingOnDiskCount": str(missing_on_disk),
        "diskNotInManifestCount": str(not_in_manifest),
        "contentHashMismatchCount": str(hash_mismatch),
        "contentHashAlgo": CONTENT_HASH_ALGO,
        "contentHashNewlineNormalization": CONTENT_HASH_NEWLINE_NORMALIZATION,
        "manifestDriftPass": str(not drift_rows),
        "ordersDedupViolations": str(orders_dedup),
        "accountHistoryDedupViolations": str(history_dedup),
        "localValidationPass": str(local_pass),
        "persistenceVerified": str(persist_ok),
        "validationPass": str(overall_pass),
        "validationErrors": val_metrics["validationErrors"],
        "validationErrorCount": val_metrics["validationErrorCount"],
        **persona_metadata(),
        "accountCount": str(len(accounts)),
        "positionSnapshotCount": str(pos_snap_count),
        "positionSnapshotDateMin": pos_snap_min,
        "positionSnapshotDateMax": pos_snap_max,
        "positionSnapshotSparseWarn": str(pos_snap_sparse),
    }
    for row in derived_inventory_rows:
        metric_key = row["Name"].replace(".csv", "Rows")
        metrics[metric_key] = row["RowCount"]

    inv_path = write_csv(
        out / "DataStoreInventory.csv",
        ["ArtifactType", "Name", "Subfolder", "RowCount", "DateMin", "DateMax", "Sha256Prefix"],
        inventory_rows,
    )
    cov_path = write_csv(
        out / "AccountCoverage.csv",
        [
            "AccountId",
            "MaskedAccount",
            "AccountLabel",
            "OrderRows",
            "AccountHistoryRows",
            "OrderDateMin",
            "OrderDateMax",
            "ActivityDateMin",
            "ActivityDateMax",
            "LatestBalanceAsOf",
            "LatestLiveAccountValue",
            "PositionRows",
            "CoverageGaps",
            "Notes",
        ],
        coverage_rows,
    )
    met_path = write_csv(
        out / "Metrics.csv",
        ["Metric", "Value"],
        [{"Metric": k, "Value": v} for k, v in metrics.items()],
    )
    drift_path = write_csv(
        out / "RawManifestDrift.csv",
        ["DriftType", "RawStoredPath", "SourceHash", "ExportType", "Details"],
        drift_rows,
    )
    artifacts = [str(inv_path), str(cov_path), str(met_path), str(drift_path)]
    if persist_rows:
        from pc_lib.transfer_plan import PERSISTENCE_VERIFICATION_FIELDS, write_persistence_verification

        persist_path = write_persistence_verification(
            out / "PersistenceVerification.csv", persist_rows
        )
        artifacts.append(str(persist_path))

    fragments = _build_section_fragments(layout.name, inventory_rows, coverage_rows, metrics, derived_inventory_rows)
    fragments["section_persistence"] = (
        f"localValidationPass={local_pass}; persistenceVerified={persist_ok}; "
        f"validationPass={overall_pass}. "
        "Overall `validationPass` is true only when both local checks and remote "
        "`verify-persistence` pass. `persistenceVerified` is true only after "
        "`verify-persistence` against a freshly downloaded remote snapshot "
        "(or `--remote-verified true` after that check). "
        "This skill does not compare local files against themselves."
    )
    frag_path = out / "ReportSectionFragments.json"
    frag_path.write_text(json.dumps(fragments, indent=2) + "\n", encoding="utf-8")
    artifacts.append(str(frag_path))

    extra_msgs: list[str] = []
    if local_metrics["validationErrors"]:
        extra_msgs.append(f"Local validation failed (fail-closed): {local_metrics['validationErrors']}")
    extra_msgs.extend(persist_msgs)
    if not persist_ok:
        if persist_msgs:
            extra_msgs.append(
                "persistenceVerified=False after remote verify-persistence. "
                "validationPass=False until localValidationPass and persistenceVerified are both true."
            )
        else:
            extra_msgs.append(
                "persistenceVerified=False (no remote snapshot verification in this run). "
                "validationPass=False until localValidationPass and persistenceVerified are both true."
            )

    return SkillResult(
        skill="datastore-inventory",
        status="ok" if overall_pass else "error",
        artifacts=artifacts,
        metrics={k: v for k, v in metrics.items()},
        messages=messages + drift_messages + extra_msgs + [
            "Wrote datastore inventory artifacts and report section fragments"
        ],
    )
