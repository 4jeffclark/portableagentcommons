"""Datastore ingest skill — stage attachments, rebuild canonical, validate."""

from __future__ import annotations

import json

from pc_lib.analytics import mapping_universe
from pc_lib.canonical import (
    ACCOUNT_HISTORY_DEDUP_KEYS,
    CANONICAL_TABLES,
    DEFAULT_MAX_FILE_BYTES,
    ORDER_DEDUP_KEYS,
    CanonicalShardError,
    DatastoreLayoutError,
    load_canonical,
    validate_layout,
    verify_canonical_table,
    work_dir,
    write_csv,
)
from pc_lib.persona_meta import persona_metadata
from pc_lib.cli import SkillArgs, SkillResult
from pc_lib.etrade_ingest import stage_inputs
from pc_lib.etrade_rebuild import rebuild_canonical
from pc_lib.transfer_plan import build_transfer_plan, write_transfer_plan
from pc_lib.validation import collect_fail_closed_errors, validation_metrics


def _dedup_violations(rows: list[dict], keys: list[str]) -> int:
    seen: set[tuple[str, ...]] = set()
    dupes = 0
    for row in rows:
        key = tuple(row.get(k, "") for k in keys)
        if key in seen:
            dupes += 1
        seen.add(key)
    return dupes


def _available_range(datastore) -> tuple[str, str]:
    history = load_canonical(datastore, "account_history.csv")
    orders = load_canonical(datastore, "orders.csv")
    dates: list[str] = []
    for row in history:
        if row.get("ActivityDate"):
            dates.append(row["ActivityDate"][:10])
    for row in orders:
        if row.get("Date"):
            dates.append(row["Date"][:10])
    if not dates:
        return "", ""
    dates.sort()
    return dates[0].replace("-", ""), dates[-1].replace("-", "")


def run(args: SkillArgs) -> SkillResult:
    try:
        layout = validate_layout(args.datastore)
    except DatastoreLayoutError as exc:
        return SkillResult(skill="datastore-ingest", status="error", messages=[str(exc)])

    out = work_dir(args.workspace, "datastore-ingest")
    messages = list(layout.warnings)

    staged, stage_messages = stage_inputs(args.datastore, layout)
    messages.extend(stage_messages)

    positions_before: list[dict[str, str]] = []
    orders_before: list[dict[str, str]] = []
    try:
        positions_before = load_canonical(args.datastore, "positions_lot_level.csv")
    except (FileNotFoundError, CanonicalShardError):
        positions_before = []
    try:
        orders_before = load_canonical(args.datastore, "orders.csv")
    except (FileNotFoundError, CanonicalShardError):
        orders_before = []
    position_rows_before = len(positions_before)
    symbol_count_before = len(mapping_universe(positions_before, orders_before, None, None))

    max_file_bytes = getattr(args, "max_file_bytes", DEFAULT_MAX_FILE_BYTES)
    rebuild_stats = rebuild_canonical(args.datastore, layout, max_file_bytes=max_file_bytes)
    messages.append(
        f"Rebuilt canonical tables at {rebuild_stats['rebuiltAtLocal']}: "
        f"{rebuild_stats['orderRows']} orders, {rebuild_stats['historyRows']} history rows, "
        f"{rebuild_stats.get('cashActivityDailyRows', 0)} cash-activity rows."
    )

    try:
        orders = load_canonical(args.datastore, "orders.csv")
        history = load_canonical(args.datastore, "account_history.csv")
        positions_after = load_canonical(args.datastore, "positions_lot_level.csv")
        cash_after = load_canonical(args.datastore, "cash.csv")
        manifest_rows = load_canonical(args.datastore, "ingestion_manifest.csv")
        shard_errors: list[str] = []
    except CanonicalShardError as exc:
        orders, history, positions_after, cash_after, manifest_rows = [], [], [], [], []
        shard_errors = [str(exc)]
    position_rows_after = rebuild_stats.get("positionRows", len(positions_after))
    symbol_count_after = len(mapping_universe(positions_after, orders, None, None))
    symbol_count_delta = symbol_count_after - symbol_count_before
    orders_dedup = _dedup_violations(orders, list(ORDER_DEDUP_KEYS))
    history_dedup = _dedup_violations(history, list(ACCOUNT_HISTORY_DEDUP_KEYS))
    if shard_errors:
        range_start, range_end = "", ""
    else:
        range_start, range_end = _available_range(args.datastore)
    fail_closed = collect_fail_closed_errors(
        raw_etrade=layout.raw_etrade,
        canonical=layout.canonical,
        positions=positions_after,
        manifest_rows=manifest_rows,
        extra_zero_row_paths=list(rebuild_stats.get("zeroRowRawPaths") or []),
        reported_totals=list(rebuild_stats.get("reportedTotals") or []),
        cash_rows=cash_after,
    )
    fail_closed.extend(shard_errors)
    for table in CANONICAL_TABLES:
        fail_closed.extend(verify_canonical_table(layout.canonical, table))
    val_metrics = validation_metrics(fail_closed, orders_dedup, history_dedup)
    local_pass = val_metrics["validationPass"] == "True"
    # Never self-attest remote persistence from this local working copy.
    persist_ok = False
    overall_pass = bool(local_pass and persist_ok)
    val_metrics["validationPass"] = str(overall_pass)

    merge_rows = staged or [{"OriginalFileName": "", "Action": "none", "Subfolder": "", "SourceHash": "", "StoredFileName": ""}]
    merge_path = write_csv(
        out / "MergeLog.csv",
        ["OriginalFileName", "Action", "Subfolder", "SourceHash", "StoredFileName", "RawStoredPath"],
        [{**row, "RawStoredPath": row.get("RawStoredPath", "")} for row in merge_rows],
    )

    plan = build_transfer_plan(
        datastore=args.datastore,
        raw_root=layout.raw_etrade,
        canonical=layout.canonical,
        staged=staged,
        max_file_bytes=max_file_bytes,
    )
    plan_path = write_transfer_plan(out / "TransferPlan.json", plan)

    metrics = {
        "layoutResolved": layout.name,
        "filesStaged": str(len([r for r in staged if r.get("Action") == "staged"])),
        "filesSkippedDuplicate": str(len([r for r in staged if r.get("Action") == "skipped_duplicate"])),
        "rebuiltAtLocal": rebuild_stats["rebuiltAtLocal"],
        "orderRows": str(rebuild_stats["orderRows"]),
        "historyRows": str(rebuild_stats["historyRows"]),
        "manifestRows": str(rebuild_stats["manifestRows"]),
        "cashActivityDailyRows": str(rebuild_stats.get("cashActivityDailyRows", 0)),
        "cashBalanceEstimatedRows": str(rebuild_stats.get("cashBalanceEstimatedRows", 0)),
        "incomeEventRows": str(rebuild_stats.get("incomeEventRows", 0)),
        "positionRowsBefore": str(position_rows_before),
        "positionRowsAfter": str(position_rows_after),
        "portfolioSymbolCountBefore": str(symbol_count_before),
        "portfolioSymbolCountAfter": str(symbol_count_after),
        "portfolioSymbolCountDelta": str(symbol_count_delta),
        "ordersDedupViolations": str(orders_dedup),
        "accountHistoryDedupViolations": str(history_dedup),
        "localValidationPass": str(local_pass),
        "persistenceVerified": str(persist_ok),
        "validationPass": str(overall_pass),
        "validationErrors": val_metrics["validationErrors"],
        "validationErrorCount": val_metrics["validationErrorCount"],
        "availableRangeStart": range_start,
        "availableRangeEnd": range_end,
        "maxFileBytes": str(max_file_bytes if max_file_bytes else 0),
        "transferPlanFiles": str(len(plan.get("files") or [])),
        **persona_metadata(),
    }
    met_path = write_csv(out / "Metrics.csv", ["Metric", "Value"], [{"Metric": k, "Value": v} for k, v in metrics.items()])

    fragments = {
        "section1_layout": (
            f"Datastore layout: **{layout.name}**. "
            f"Staged **{metrics['filesStaged']}** new file(s); "
            f"skipped **{metrics['filesSkippedDuplicate']}** duplicate(s)."
        ),
        "section2_attachments": "See `MergeLog.csv` for per-file staging outcomes.",
        "section3_validation": (
            f"Canonical rebuild completed at **{rebuild_stats['rebuiltAtLocal']}**. "
            f"Order dedup violations: **{orders_dedup}**. "
            f"Account history dedup violations: **{history_dedup}**. "
            f"localValidationPass: **{'true' if local_pass else 'false'}**; "
            f"persistenceVerified: **false** (pending remote `verify-persistence`); "
            f"validationPass: **{'true' if overall_pass else 'false'}** "
            "(overall pass requires both; expected pre-upload state is "
            "`localValidationPass=true`, `persistenceVerified=false`, "
            "`validationPass=false` until `verify-persistence` passes). "
            + (
                f" Fail-closed reasons: {metrics['validationErrors']}."
                if metrics.get("validationErrors")
                else ""
            )
            + " "
            f"Portfolio symbol universe: **{symbol_count_before}** → **{symbol_count_after}** "
            f"(delta **{symbol_count_delta:+d}**; position rows **{position_rows_before}** → **{position_rows_after}**)."
        ),
        "section_persistence": (
            "`persistenceVerified` is **false** until `verify-persistence --plan TransferPlan.json "
            "--remote-snapshot <dir>` confirms a freshly downloaded remote snapshot. "
            "Do not self-attest persistence from this local working copy. "
            "Persist every planned file in `TransferPlan.json` to `{userDatastore}` using "
            "whatever write mechanism the host platform's storage integration supports. "
            "Raw files staged from `inputs/` use `action: copy_from_input` and "
            "`sourceRelativePath` when a server-side copy is available. Default "
            "`--max-file-bytes 0` writes each canonical table as one CSV; pass a "
            "positive budget to shard. Process exit is 0 when `localValidationPass` is "
            "true because persistence happens after local ingest finishes."
        ),
        "section4_available_range": (
            f"Available activity range after rebuild: **{range_start}** → **{range_end}** "
            "(from canonical orders and account_history)."
        ),
    }
    frag_path = out / "ReportSectionFragments.json"
    frag_path.write_text(json.dumps(fragments, indent=2) + "\n", encoding="utf-8")

    if val_metrics["validationErrors"]:
        messages.append(f"Validation failed (fail-closed): {val_metrics['validationErrors']}")
    messages.append(
        "persistenceVerified=False pending verify-persistence against a freshly "
        "downloaded remote snapshot (TransferPlan.json)."
    )
    if not local_pass:
        messages.append("Local validation failed (fail-closed).")
    messages.append(
        "validationPass=False until remote verify-persistence passes "
        "(localValidationPass and persistenceVerified)."
    )

    return SkillResult(
        skill="datastore-ingest",
        status="ok" if local_pass else "error",
        artifacts=[str(merge_path), str(met_path), str(frag_path), str(plan_path)],
        metrics=metrics,
        messages=messages,
    )
