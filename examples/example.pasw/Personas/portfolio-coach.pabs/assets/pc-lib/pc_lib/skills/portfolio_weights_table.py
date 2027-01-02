"""Portfolio weights table skill."""

from __future__ import annotations

from pc_lib.analytics import weights_table
from pc_lib.canonical import read_csv, write_csv
from pc_lib.cli import SkillArgs, SkillResult
from pc_lib.skills._skill_io import skill_out, write_fragments, write_rollup_lens


def _lens(args: SkillArgs) -> str:
    from pc_lib.skills._skill_io import resolve_rollup_lens

    if args.rollup_lens:
        return args.rollup_lens.strip()
    if args.thematic is True:
        return "theme"
    if args.thematic is False:
        return "standards"
    return resolve_rollup_lens(args)


def _held_symbols(sym_weights: list[dict[str, str]]) -> list[str]:
    held: list[str] = []
    seen: set[str] = set()
    for row in sym_weights:
        sym = (row.get("Symbol") or "").upper()
        if not sym or sym in seen:
            continue
        start = float(row.get("PeriodStartMV") or 0)
        end = float(row.get("PeriodEndMV") or 0)
        if start or end:
            seen.add(sym)
            held.append(sym)
    return held


def run(args: SkillArgs) -> SkillResult:
    out = skill_out(args, "portfolio-weights-table")
    lens = _lens(args)
    write_rollup_lens(args.workspace, lens)
    weights_src = args.input_dir or (args.workspace / "period-weight-reconstruction")
    weights_path = weights_src / "SymbolWeights.csv"
    sym_weights = read_csv(weights_path) if weights_path.is_file() else []

    map_missing = False
    map_empty = False
    map_label = ""
    mapped_syms: set[str] = set()
    unmapped_held: list[str] = []
    bucket_fn = lambda s: "Unassigned"  # noqa: E731
    outfile = "ThemeExposure.csv"

    if lens == "standards":
        map_src = args.workspace / "holdings-map-confirmation"
        map_path = map_src / "HoldingsMap.csv"
        map_label = "holdings-map-confirmation/HoldingsMap.csv"
        map_missing = not map_path.is_file()
        hmap = read_csv(map_path) if map_path.is_file() else []
        map_empty = not hmap
        sector_by_sym = {(r.get("Symbol") or "").upper(): r.get("GICSSector") or "Unclassified" for r in hmap}
        mapped_syms = {s for s in sector_by_sym if s}
        bucket_fn = lambda s: sector_by_sym.get(s, "Unclassified")  # noqa: E731
        outfile = "SectorExposure.csv"
    elif lens == "thesis":
        map_src = args.workspace / "thesis-registry-confirmation"
        map_path = map_src / "ThesisAssignment.csv"
        map_label = "thesis-registry-confirmation/ThesisAssignment.csv"
        map_missing = not map_path.is_file()
        amap = read_csv(map_path) if map_path.is_file() else []
        map_empty = not amap
        thesis_by_sym = {(r.get("Symbol") or "").upper(): r.get("ThesisId") or "Unassigned" for r in amap}
        mapped_syms = {s for s, tid in thesis_by_sym.items() if s and tid and tid != "Unassigned"}
        bucket_fn = lambda s: thesis_by_sym.get(s, "Unassigned")  # noqa: E731
        outfile = "ThesisExposure.csv"
    else:
        map_src = args.workspace / "theme-map-confirmation"
        map_path = map_src / "ThemeMap.csv"
        map_label = "theme-map-confirmation/ThemeMap.csv"
        map_missing = not map_path.is_file()
        tmap = read_csv(map_path) if map_path.is_file() else []
        map_empty = not tmap
        theme_by_sym = {(r.get("Symbol") or "").upper(): r.get("ThemeId") or "Unassigned" for r in tmap}
        mapped_syms = {s for s, tid in theme_by_sym.items() if s and tid and tid != "Unassigned"}
        bucket_fn = lambda s: theme_by_sym.get(s, "Unassigned")  # noqa: E731
        outfile = "ThemeExposure.csv"

    start_mv = {r["Symbol"]: float(r.get("PeriodStartMV") or 0) for r in sym_weights}
    end_mv = {r["Symbol"]: float(r.get("PeriodEndMV") or 0) for r in sym_weights}
    start_total = sum(start_mv.values())
    end_total = sum(end_mv.values())
    empty_input = not weights_path.is_file() or not sym_weights
    zero_mv = bool((start_mv or end_mv) and start_total == 0 and end_total == 0)
    held = _held_symbols(sym_weights)
    if held:
        unmapped_held = [s for s in held if s not in mapped_syms]

    messages = []
    fail_closed = False
    if empty_input:
        fail_closed = True
        messages.append(
            "Fail-closed: upstream SymbolWeights.csv is empty; cannot compute exposure weights."
        )
    if map_missing:
        fail_closed = True
        messages.append(
            f"Fail-closed: {map_label} is missing. Run the ordered composition pipeline "
            "through confirmation before portfolio-weights-table."
        )
    elif map_empty:
        fail_closed = True
        messages.append(
            f"Fail-closed: {map_label} is empty; refusing to label 100% of market value Unassigned."
        )
    elif unmapped_held:
        fail_closed = True
        messages.append(
            f"Fail-closed: {map_label} leaves held symbol(s) unmapped: " + ", ".join(unmapped_held)
        )
    if zero_mv:
        fail_closed = True
        messages.append(
            "Fail-closed: positions/symbols exist yet total MarketValue is 0; "
            "weight percents are undefined and must not be treated as 100% coverage."
        )

    rows = weights_table(start_mv, end_mv, bucket_fn, start_total, end_total)
    for row in rows:
        row["PeriodStartWeightSource"] = "observed_snapshot"
        row["PeriodEndWeightSource"] = "observed_snapshot"
        if lens == "thesis":
            row["ThesisId"] = row.pop("Bucket")
        elif lens == "theme":
            row["ThemeId"] = row.pop("Bucket")
        else:
            row["GICSSector"] = row.pop("Bucket")

    if lens == "thesis":
        fields = [
            "ThesisId", "PeriodStartMV", "PeriodEndMV",
            "PeriodStartWeightPct", "PeriodEndWeightPct", "DeltaPp",
            "PeriodStartWeightSource", "PeriodEndWeightSource",
        ]
    elif lens == "theme":
        fields = [
            "ThemeId", "PeriodStartMV", "PeriodEndMV",
            "PeriodStartWeightPct", "PeriodEndWeightPct", "DeltaPp",
            "PeriodStartWeightSource", "PeriodEndWeightSource",
        ]
    else:
        fields = [
            "GICSSector", "PeriodStartMV", "PeriodEndMV",
            "PeriodStartWeightPct", "PeriodEndWeightPct", "DeltaPp",
            "PeriodStartWeightSource", "PeriodEndWeightSource",
        ]
    path = write_csv(out / outfile, fields, rows)
    frag = write_fragments(
        out / "ReportSectionFragments.json",
        {
            "primary_weights_table": (
                f"Primary weights table ({lens} lens): {len(rows)} rollup rows in {outfile}."
            )
        },
    )
    if not fail_closed:
        messages.append(f"Wrote {lens} exposure weights table")
    validation_pass = not fail_closed
    return SkillResult(
        skill="portfolio-weights-table",
        status="ok" if validation_pass else "error",
        artifacts=[str(path), str(frag)],
        metrics={
            "rollupLens": lens,
            "rowCount": len(rows),
            "zeroMarketValue": zero_mv,
            "emptyInput": empty_input,
            "mapMissing": map_missing,
            "mapEmpty": map_empty,
            "unmappedHeldCount": len(unmapped_held),
            "validationPass": validation_pass,
        },
        messages=messages,
    )
