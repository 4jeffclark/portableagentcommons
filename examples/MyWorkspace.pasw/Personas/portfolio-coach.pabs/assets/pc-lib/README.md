# PortfolioCoach Python library

Shared stdlib-only helpers for `skills/*/scripts/run.py`.

Skill scripts resolve this path:

```text
../../../assets/pc-lib
```

(relative to each skill's `scripts/` directory under `portfolio-coach.pabs/skills/<name>/`)

## Layout resolution

`pc_lib.canonical.resolve_layout()` selects datastore paths:

| Precedence | Canonical | Raw E*TRADE | Knowledge |
| --- | --- | --- | --- |
| Standard (preferred) | `{userDatastore}/data/canonical/` | `{userDatastore}/data/raw/etrade/` | `{userDatastore}/data/knowledge/` |
| Legacy | `{userDatastore}/canonical/` | `{userDatastore}/raw/etrade/` | `{userDatastore}/knowledge/` |

When both exist, standard wins. `validate_layout()` fails fast with a clear error when no usable layout is found.

## Period helpers

`default_period_windows(analysis_start_ymd, analysis_end_ymd)` computes lookback and follow-through defaults per `period-scope-confirmation` workflow.

## Workspace

Skills write under `{agentWorkspace}/<skill-id>/`. Pass the active ephemeral workspace directory as `--workspace`. When the user does not supply `{agentWorkspace}`, the execution agent chooses the path and removes it after post-run verification.

## Date columns

`CANONICAL_DATE_COLUMNS` maps each canonical table to contract-defined date fields (e.g. `orders.csv` uses `Date`, not `ExportedAtLocal`).

## E*TRADE ingest and rebuild

- `pc_lib.etrade_ingest` — classify and stage `inputs/` attachments into `raw/etrade/`
- `pc_lib.etrade_rebuild` — rebuild canonical CSV tables from all raw exports (including derived cash tables)
- `pc_lib.derived_cash` — rebuild `cash_activity_daily.csv`, `cash_balance_estimated.csv`, and `income_events.csv`
- `datastore-ingest` skill — orchestrates staging, rebuild, and validation for the ingest playbook
- Canonical tables are single human-readable CSVs by default (`--max-file-bytes 0`). Pass `--max-file-bytes N` (`N > 0`) to store larger tables as LF-only shards plus `<stem>.parts.json`; `load_canonical` / `read_csv` reconstruct them
- `TransferPlan.json` lists every planned remote file with `destRelativePath`, `destFolderRelativePath`, `destFileName`, `bytes`, `sha256`, `action`, and `sourceRelativePath` when copying from `inputs/`
- Persist planned files with the host platform storage integration; `python -m pc_lib.cli verify-persistence --plan TransferPlan.json --remote-snapshot DIR` is the only path that may set `persistenceVerified=true`. Overall `validationPass` requires `localValidationPass` and `persistenceVerified`
