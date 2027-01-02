---
name: datastore-inventory
compatibility: Requires Python 3.11+ when running included scripts
description: Inventory the bound user datastore for coverage, quality, and activity ranges. Core output for datastore-inventory playbook.
metadata:
  outputCompleteness: scaffold
---

## Procedure

1. Run `scripts/run.py` with `--datastore` and `--workspace`
2. Read `DataStoreInventory.csv`, `AccountCoverage.csv`, `Metrics.csv`, `RawManifestDrift.csv`, and `ReportSectionFragments.json`
3. Merge all scaffold output into the delivered report file per `contracts/report-delivery-contract.md` and the playbook output contract; extend narrative from canonical tables where fragments are scaffold text
4. When `manifestDriftDetected` is true in `Metrics.csv`, surface drift rows from `RawManifestDrift.csv` in sections 1 and 5. Drift includes missing paths, extra on-disk files, **and** `content_hash_mismatch` (SHA-256 of raw file bytes vs `SourceHash`; no CRLF/LF normalization).
5. Read and validate the persisted remote `{userDatastore}` copy. Do not trust a workspace working copy or a self-attested `datastore-merge-complete` gate.
6. Keep `localValidationPass` (local data/schema/reconciliation) separate from `persistenceVerified` (remote `verify-persistence` read-back). Overall `validationPass = localValidationPass and persistenceVerified` — an unverified remote run never emits overall `validationPass=true`. Inventory must **not** compare local files against themselves and claim `persistenceVerified=True`. Leave `persistenceVerified` false unless `verify-persistence` against a transfer plan / remote snapshot succeeded (or `--remote-verified true` after that check). Before marking `persistenceVerified=true`, read back every planned file fresh from remote `{userDatastore}` and confirm exact byte-size and SHA-256 equality (`PersistenceVerification.csv`). Profile all 10 canonical tables, including sharded `*.parts.json` + parts. Fail closed on 0-row raw parses, missing/corrupt required canonical files or shards, empty `cash.csv` / missing `PortfolioCashOnDeposit` when the export contained `CASH`, `$0` market value on non-empty positions, `TOTAL` not reconciling to positions MV + `PortfolioCashOnDeposit`, content-hash mismatches, 0-byte destinations, and placeholder-only canonical files.

### Report sections (agent merges fragments + CSVs)

1. Inventory the datastore
2. Profile account coverage
3. Profile activity coverage
4. Profile cash and income history
5. Profile derived data quality

## Scripts

Run from this skill directory. Paths are relative to the skill root per [agentskills.io](https://agentskills.io/specification).

| Script | Purpose |
| --- | --- |
| `scripts/run.py` | Execute skill logic; writes workspace artifacts and `skill-result.json` |

```bash
python scripts/run.py --datastore "$USER_DATASTORE" --workspace "$AGENT_WORKSPACE"
```

```powershell
python scripts/run.py --datastore $env:USER_DATASTORE --workspace $env:AGENT_WORKSPACE
```

Pass `--workspace` as the active ephemeral directory for this run (execution agent chooses when `{agentWorkspace}` is not supplied).

## References

- `contracts/datastore-contract.md` — canonical schemas and date columns

## Outputs

Assembly-only under `{agentWorkspace}` (embed tables in delivered report):

- `DataStoreInventory.csv`, `AccountCoverage.csv`, `Metrics.csv`, `RawManifestDrift.csv`
- `ReportSectionFragments.json` — scaffold text for report sections 1–5

## Used by

- `playbooks/datastore-inventory`
