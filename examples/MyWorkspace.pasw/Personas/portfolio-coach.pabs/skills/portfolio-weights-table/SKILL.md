---
name: portfolio-weights-table
compatibility: Requires Python 3.11+ when scripts are shipped
description: "Primary weights table (start % to end %)."
metadata:
  migrationPhase: 'Phase 2'
  shipped: "true"
  outputCompleteness: scaffold
---

## Procedure

1. Run **after** `theme-map-confirmation` (theme lens) and `period-weight-reconstruction` in the same workspace. Prefer `python -m pc_lib.composition_runner`.
2. Read skill output CSVs and `ReportSectionFragments.json`
3. Merge all scaffold output into the delivered report file per `contracts/report-delivery-contract.md` and the playbook output contract; extend narrative where scaffold
4. Fail closed (`status: error`, `validationPass: false`) when upstream `SymbolWeights.csv` is empty, total market value is `$0`, or `theme-map-confirmation/ThemeMap.csv` is missing/empty or leaves held symbols unmapped (do not silently label 100% of market value `Unassigned` with HHI 1.0)

## Scripts

```powershell
python scripts/run.py --datastore $env:USER_DATASTORE --workspace $env:AGENT_WORKSPACE --rollup-lens theme
```

When this skill runs in `portfolio-composition-review`, pass `--rollup-lens` matching the playbook `rollupLens` input. The skill writes `RollupLens.txt` for downstream lens-aware skills.

See skill module for additional flags (`--period-start`, `--rollup-lens`, `--symbol`, etc.).

## References

- `contracts/holdings-taxonomy.md` (when applicable)

## Outputs

TBD per legacy capability contract.

## Used by

See `playbooks/` manifests referencing this skill.
