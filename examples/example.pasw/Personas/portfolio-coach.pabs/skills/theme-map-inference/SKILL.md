---
name: theme-map-inference
compatibility: Requires Python 3.11+ when scripts are shipped
description: "Position-aware theme registry and map inference when rollupLens is theme or thesis."
metadata:
  migrationPhase: 'Phase 2'
  shipped: "true"
  outputCompleteness: scaffold
---

## Procedure

1. Run **after** `holdings-map-confirmation` in the same workspace (prefer `python -m pc_lib.composition_runner` so confirmation is not skipped)
2. Skill loads `holdings-map-confirmation/HoldingsMap.csv`, period-end positions for MV weighting, and optional `data/knowledge/themes/ThemeMapCurrent.csv`
3. **Fail closed** (`status: error`) when `HoldingsMap.csv` is missing or empty, when held snapshot symbols are absent from the map, or when positions exist and 0 symbols are mapped. Do not return `status=ok` with 0 themes.
4. Read `ThemeRegistry.csv`, `ThemeMap.csv`, `ThemeCoverage.csv`, `InferenceLog.csv`, and `Metrics.csv`
5. Merge scaffold output into the delivered report file per output contract. Include `personaVersion` and `personaCommitSha`.

## Scripts

```powershell
python scripts/run.py --datastore $env:USER_DATASTORE --workspace $env:AGENT_WORKSPACE --period-start $PERIOD_START --period-end $PERIOD_END
```

## References

- `contracts/holdings-taxonomy.md`
- `assets/theme-rules/` — sector and symbol override tables
- `assets/reference/` — ETF and equity GICS seed catalogs

## Outputs

Assembly-only under `{agentWorkspace}`:

- `ThemeRegistry.csv`, `ThemeMap.csv`
- `ThemeCoverage.csv` — theme-level MV weights
- `InferenceLog.csv` — per-symbol rule provenance
- `Metrics.csv` — `themeCount`, `unassignedWeightPct`, `inferenceCoveragePct`, `inferenceCoverageBasis`, `zeroMarketValue` (weight-based percents are undefined when total MV is `$0`; coverage then uses symbol counts so the >25% unassigned banner is not silently suppressed)

## Used by

`portfolio-composition-review` when `rollupLens` in `[theme, thesis]`
