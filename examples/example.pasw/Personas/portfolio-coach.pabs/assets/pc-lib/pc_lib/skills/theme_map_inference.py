"""Theme map inference skill."""

from __future__ import annotations

from pc_lib.analytics import (
    latest_snapshot_date,
    positions_at_snapshot,
    symbol_market_values,
    theme_inference_metrics,
)
from pc_lib.canonical import load_canonical, load_knowledge_csv, read_csv, write_csv, ymd_to_iso
from pc_lib.cli import SkillArgs, SkillResult
from pc_lib.skills._skill_io import (
    THEME_MAP_FIELDS,
    THEME_REGISTRY_FIELDS,
    skill_out,
    write_fragments,
    write_metrics,
)
from pc_lib.theme_inference import infer_theme_registry


def run(args: SkillArgs) -> SkillResult:
    out = skill_out(args, "theme-map-inference")
    src = args.input_dir or (args.workspace / "holdings-map-confirmation")
    holdings_path = src / "HoldingsMap.csv"
    if not holdings_path.is_file():
        msg = (
            "Fail-closed: holdings-map-confirmation/HoldingsMap.csv is missing. "
            "Run holdings-standards-map then holdings-map-confirmation before theme-map-inference."
        )
        return SkillResult(
            skill="theme-map-inference",
            status="error",
            messages=[msg],
            metrics={"validationPass": False, "holdingsMapMissing": True},
        )
    holdings = read_csv(holdings_path)
    if not holdings:
        msg = (
            "Fail-closed: holdings-map-confirmation/HoldingsMap.csv is empty. "
            "Theme inference cannot build a symbol set from a missing holdings map."
        )
        return SkillResult(
            skill="theme-map-inference",
            status="error",
            messages=[msg],
            metrics={"validationPass": False, "holdingsMapEmpty": True},
        )

    positions = load_canonical(args.datastore, "positions_lot_level.csv")
    end_iso = ymd_to_iso(args.period_end) if args.period_end else None
    snap = latest_snapshot_date(positions, end_iso)
    snap_positions = positions_at_snapshot(positions, snap)
    symbol_mv = symbol_market_values(snap_positions)
    held_symbols = sorted(symbol_mv)

    knowledge = load_knowledge_csv(args.datastore, "themes", "ThemeMapCurrent.csv")

    registry, theme_map, coverage, inference_log = infer_theme_registry(
        holdings, symbol_mv=symbol_mv, knowledge_theme_map=knowledge or None
    )

    mapped = {(r.get("Symbol") or "").upper() for r in theme_map if r.get("Symbol")}
    holdings_syms = {(r.get("Symbol") or "").upper() for r in holdings if r.get("Symbol")}
    unmapped_held = [s for s in held_symbols if s not in mapped]
    missing_from_holdings = [s for s in held_symbols if s not in holdings_syms]

    if held_symbols and not mapped:
        msg = (
            f"Fail-closed: snapshot has {len(held_symbols)} held symbol(s) but theme "
            "inference mapped 0 symbols."
        )
        return SkillResult(
            skill="theme-map-inference",
            status="error",
            messages=[msg],
            metrics={
                "validationPass": False,
                "heldSymbolCount": len(held_symbols),
                "mappedSymbolCount": 0,
            },
        )
    if unmapped_held:
        msg = (
            "Fail-closed: theme assignments do not cover every held snapshot symbol: "
            + ", ".join(unmapped_held)
        )
        return SkillResult(
            skill="theme-map-inference",
            status="error",
            messages=[msg],
            metrics={
                "validationPass": False,
                "unmappedHeldSymbols": ",".join(unmapped_held),
            },
        )
    if missing_from_holdings:
        msg = (
            "Fail-closed: HoldingsMap.csv is missing held snapshot symbol(s): "
            + ", ".join(missing_from_holdings)
        )
        return SkillResult(
            skill="theme-map-inference",
            status="error",
            messages=[msg],
            metrics={
                "validationPass": False,
                "holdingsMapGaps": ",".join(missing_from_holdings),
            },
        )

    reg_path = write_csv(out / "ThemeRegistry.csv", THEME_REGISTRY_FIELDS, registry)
    map_path = write_csv(out / "ThemeMap.csv", THEME_MAP_FIELDS, theme_map)
    cov_path = write_csv(
        out / "ThemeCoverage.csv",
        ["ThemeId", "ThemeLabel", "SymbolCount", "PeriodEndMV", "WeightPct"],
        coverage,
    )
    log_path = write_csv(
        out / "InferenceLog.csv",
        ["Symbol", "ThemeId", "RuleId", "MappingConfidence", "PeriodEndMV", "PeriodEndWeightPct"],
        inference_log,
    )
    metrics = theme_inference_metrics(coverage)
    metrics["assignmentCount"] = len(theme_map)
    metrics["periodEndSnapshot"] = snap
    metrics["validationPass"] = True
    met_path = write_metrics(out / "Metrics.csv", metrics)
    cov_pct = metrics.get("inferenceCoveragePct")
    unassigned = metrics.get("unassignedWeightPct")
    cov_display = "n/a" if cov_pct is None else f"{cov_pct}%"
    unassigned_display = "n/a" if unassigned is None else f"{unassigned}%"
    basis = metrics.get("inferenceCoverageBasis") or "market_value"
    zero_mv_note = ""
    if metrics.get("zeroMarketValue"):
        zero_mv_note = (
            f" **Zero-MV warning:** {metrics.get('warning') or 'total market value is 0'}. "
            f"Coverage basis: {basis}."
        )
    frag = write_fragments(
        out / "ReportSectionFragments.json",
        {
            "theme_inference": (
                f"Inferred {len(registry)} themes for {len(theme_map)} symbols; "
                f"coverage {cov_display} ({basis}); "
                f"unassigned {unassigned_display}."
                f"{zero_mv_note}"
            )
        },
    )
    return SkillResult(
        skill="theme-map-inference",
        status="ok",
        artifacts=[str(reg_path), str(map_path), str(cov_path), str(log_path), str(met_path), str(frag)],
        metrics=metrics,
        messages=[f"Inferred theme registry and map ({len(registry)} themes)"],
    )
