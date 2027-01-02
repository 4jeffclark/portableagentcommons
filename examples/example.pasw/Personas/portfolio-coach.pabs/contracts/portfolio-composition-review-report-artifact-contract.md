# Portfolio composition review report artifact contract

See [`report-delivery-contract.md`](report-delivery-contract.md) for delivery rules.

## Report folder pattern

```text
{userDatastore}/reports/<ReportBasename>/
```

| Token | Format |
| --- | --- |
| `ReportBasename` | `<GenerationTimestamp>-PortfolioCompositionReview-<AnalysisStart>-<AnalysisEnd>` |

## Delivered artifact

| File | Role |
| --- | --- |
| `<ReportBasename>.md` | Portfolio composition and change narrative |

## Assembly inputs (workspace only)

Merge into the delivered file:

- `HoldingsMap.csv`, `Metrics.csv`, `LiquidityBreakdown.csv`
- Lens-specific CSVs per [`holdings-taxonomy.md`](holdings-taxonomy.md):
  - `rollupLens: theme` — `ThemeRegistry.csv`, `ThemeMap.csv`
  - `rollupLens: thesis` — above plus `ThesisRegistry.csv`, `ThesisAssignment.csv`
- Primary weights table from `portfolio-weights-table` skill
- Skill `ReportSectionFragments.json` outputs from composition skills
- When `evaluation: true`: entry interview, exit interview, and scorecard scaffold content
- When `rebalancingReview: true` or `riskReview: true`: overlay enrichment fragments

## Delivered report — minimum sections

Embed all quantitative tables from assembly CSVs. Include composition narrative, weights, flows, thesis health, evolution, liquidity, concentration, embedded market context, overlay sections when enabled, and evaluation/interview appendices when `evaluation: true`.

When `rollupLens` is `theme` or `thesis`, embed `ThemeCoverage.csv` summary and banner when `unassignedWeightPct` from skill metrics exceeds **25%**. When `zeroMarketValue` is true (or `unassignedWeightPct` is null), weight-based coverage is undefined — use symbol-count coverage (`inferenceCoverageBasis: symbol_count`) and still surface the unassigned banner whenever the symbol-count unassigned share exceeds 25%. Never treat `$0` total MV as `unassignedWeightPct: 0` / `inferenceCoveragePct: 100`.

## Post-run verification

Self-verify per [post-run checks](post-run-checks.md) and [`report-delivery-contract.md`](report-delivery-contract.md).

Run mapping through the **ordered composition pipeline** (`python -m pc_lib.composition_runner` or the same sequence in one workspace). Do not skip confirmation handoffs. Read canonical inputs from the persisted remote `{userDatastore}` copy.

Destination verification: fresh read-back from `{userDatastore}` with exact SHA-256 **and** byte-size equality versus local source. Embed the comparison table. Overall pass requires `localValidationPass` **and** `persistenceVerified`. Report metadata must include `personaVersion` and `personaCommitSha` (or `"unknown"`).
