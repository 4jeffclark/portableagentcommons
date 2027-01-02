---
name: datastore-ingest
compatibility: Requires Python 3.11+ when running included scripts
description: Stage session exports, rebuild canonical E*TRADE tables, and validate merged datastore.
metadata:
  outputCompleteness: scaffold
---

## Procedure

1. Run `scripts/run.py` with `--datastore` and `--workspace`. Default `--max-file-bytes 0` writes each canonical table as one human-readable CSV (including `positions_lot_level.csv`). Pass `--max-file-bytes N` (`N > 0`) only to opt in to sharding.
2. Read `MergeLog.csv`, `Metrics.csv`, `TransferPlan.json`, and `ReportSectionFragments.json`
3. Merge all scaffold output into the delivered report file per `contracts/report-delivery-contract.md` and `contracts/datastore-ingest-report-artifact-contract.md`
4. Persist every planned file in `TransferPlan.json` (staged raw exports, all 10 canonical CSVs, and the delivered `.md` report) to remote `{userDatastore}` using whatever write mechanism the host platform's storage integration supports. Raw exports already in remote `inputs/` use `action: copy_from_input` and `sourceRelativePath` when the host can copy server-side. Do not apply inline-text size heuristics or user-assisted upload UX in this persona.
5. After every planned file is in remote `{userDatastore}`, download a fresh snapshot and run `python -m pc_lib.cli verify-persistence --plan TransferPlan.json --remote-snapshot <dir>`. `datastore-ingest` always emits `persistenceVerified=False` until that check passes. Never hash the local working copy against itself. Only then mark `persistenceVerified=True` and continue to downstream playbooks.
6. Keep `localValidationPass` (local data/schema/reconciliation) separate from `persistenceVerified` (remote `verify-persistence` read-back). Overall `validationPass = localValidationPass and persistenceVerified`. Process exit is 0 when `localValidationPass=true` because persistence happens after local ingest; the expected pre-upload state is `localValidationPass=true`, `persistenceVerified=false`, `validationPass=false`. Fail closed on 0-row raw parses, missing/corrupt required canonical files (single CSV or shards), empty `cash.csv` / missing `PortfolioCashOnDeposit` when the export contained `CASH`, `$0` market value on non-empty positions, and `TOTAL` not reconciling to positions MV + `PortfolioCashOnDeposit`.
7. Empty `account_history.csv` and `balances.csv` are written with standard column headers and LF line endings. `ingestion_manifest.csv` `OriginalFileName` is the original upload name, not the staged timestamped name. Report `personaVersion` and `personaCommitSha`.

## Scripts

```powershell
python scripts/run.py --datastore $env:USER_DATASTORE --workspace $env:AGENT_WORKSPACE
python -m pc_lib.cli verify-persistence --plan TransferPlan.json --remote-snapshot $env:REMOTE_SNAPSHOT
```

Opt-in sharding (only when needed):

```powershell
python scripts/run.py --datastore $env:USER_DATASTORE --workspace $env:AGENT_WORKSPACE --max-file-bytes 40000
```

## References

- `contracts/datastore-contract.md` — merge and rebuild rules
- `contracts/report-delivery-contract.md` — platform-neutral persistence and `verify-persistence`

## Outputs

Assembly-only under `{agentWorkspace}` (embed in delivered report):

- `MergeLog.csv` — staging outcomes for `inputs/` attachments
- `Metrics.csv` — rebuild and validation summary, including `portfolioSymbolCountBefore`, `portfolioSymbolCountAfter`, `portfolioSymbolCountDelta`, `positionRowsBefore`, `positionRowsAfter` when rebuild runs (before/after use the same `mapping_universe` inputs). `persistenceVerified` is `False` until remote `verify-persistence`.
- `TransferPlan.json` — every physical remote path (raw `copy_from_input`, all 10 canonical tables/parts with manifest last, reports). Each file includes `destRelativePath`, `destFolderRelativePath`, `destFileName`, `bytes`, `sha256`, `action`, and `sourceRelativePath` when copying from `inputs/`.
- `ReportSectionFragments.json` — scaffold text for ingest report sections

## Used by

- `playbooks/datastore-ingest`
