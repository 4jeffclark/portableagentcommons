---
name: holdings-map-confirmation
compatibility: Requires Python 3.11+ when scripts are shipped
description: "Agent-only holdings map confirmation interact."
metadata:
  migrationPhase: 'Phase 2'
  shipped: "true"
  outputCompleteness: scaffold
---

## Procedure

1. Run immediately after `holdings-standards-map` in the same workspace (`python -m pc_lib.composition_runner --auto-confirm true`, or `--auto-confirm false` when a confirmed `HoldingsMap.csv` already exists). Fail closed if the inferred map is missing or empty.
2. Read skill output CSVs and `ReportSectionFragments.json`
3. Merge all scaffold output into the delivered report file per `contracts/report-delivery-contract.md` and the playbook output contract; extend narrative where scaffold

## Scripts

```powershell
python scripts/run.py --datastore $env:USER_DATASTORE --workspace $env:AGENT_WORKSPACE
```

See skill module for additional flags (`--period-start`, `--rollup-lens`, `--symbol`, etc.).

## References

- `contracts/holdings-taxonomy.md` (when applicable)

## Outputs

TBD per legacy capability contract.

## Used by

See `playbooks/` manifests referencing this skill.
