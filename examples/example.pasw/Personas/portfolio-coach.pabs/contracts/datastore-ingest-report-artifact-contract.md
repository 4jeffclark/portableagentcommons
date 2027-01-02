# Datastore ingest report artifact contract

See [`report-delivery-contract.md`](report-delivery-contract.md) for delivery rules.

## Report folder pattern

```text
{userDatastore}/reports/<ReportBasename>/
```

| Token | Format |
| --- | --- |
| `ReportBasename` | `<GenerationTimestamp>-DatastoreIngest-<AnalysisStart>-<AnalysisEnd>` |

## Delivered artifact

| File | Role |
| --- | --- |
| `<ReportBasename>.md` | Ingest and validation summary |

## Assembly inputs (workspace only)

Merge into the delivered file:

- `MergeLog.csv`, `Metrics.csv`, `PersistenceVerification.csv`, `ReportSectionFragments.json`

## Delivered report — minimum sections

1. **Datastore layout** — resolved layout and path warnings
2. **Session attachments** — per-file staging outcomes (embed `MergeLog.csv`)
3. **Canonical validation** — readability and validation outcomes (embed `Metrics.csv` flags). Report `personaVersion` and `personaCommitSha` (or `"unknown"` when unpacked without `.git`). Separate `localValidationPass` from `persistenceVerified`; overall `validationPass` requires both. The expected pre-upload ingest state is `localValidationPass=true`, `persistenceVerified=false`, `validationPass=false` (process exit 0 when local ingest succeeded). Embed the local-vs-destination SHA-256 and byte-size comparison table from `PersistenceVerification.csv`.
4. **Rebuild changelog** — when `portfolioSymbolCountDelta` ≠ 0, explain symbol-universe and position-row before/after counts (lot-detail ingest fixes may reduce inflated universes)
5. **Available date range** — summary for downstream playbooks
6. **Appendix: Inputs Resolved** — final resolved playbook inputs

## Post-run verification

Self-verify per [post-run checks](post-run-checks.md) and [`report-delivery-contract.md`](report-delivery-contract.md). Fresh-read every expected file from remote `{userDatastore}` (never a local working copy). Require exact SHA-256 **and** byte-size equality versus local source. A 0-byte or mismatched remote file fails the run. Overall pass requires `localValidationPass` **and** `persistenceVerified`. Chat-only delivery does not waive `{userDatastore}/reports/` persistence unless explicitly waived.
