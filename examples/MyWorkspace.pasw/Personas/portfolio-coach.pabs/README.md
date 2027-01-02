# PortfolioCoach

PortfolioCoach is a PABS persona for portfolio coaching. It reviews and analyses an investment portfolio from E*TRADE exports: six member playbooks with composable overlays. Scaffold skills; agent-authored narrative per PABS. v4.1.0 adds position-aware theme inference from holdings catalogs, GICS seeds, and knowledge precedence.

This folder is read-only behavior. It is not financial advice. Persistent data and reports belong under the bound `{userDatastore}`.

## Execution model

Scaffold skills write CSVs and `ReportSectionFragments.json` under `{agentWorkspace}`. Agents merge all content into a single delivered report file:

```text
{userDatastore}/reports/
{timestamp}-{PlaybookReportId}-{params}/
{timestamp}-{PlaybookReportId}-{params}.md
```

See [`contracts/report-delivery-contract.md`](contracts/report-delivery-contract.md). Playbook ids and input presets: [`contracts/playbook-index.md`](contracts/playbook-index.md).

## Try it

- *Inventory my datastore.*
- *Portfolio composition review for May 2026.*
- *Symbol trade review for MSFT.*

## Fresh baseline

This persona does not include user data. Bind `{userDatastore}` to a new, user-provided writable directory outside this folder, place the user's E*TRADE exports in `{userDatastore}/inputs/`, and run `datastore-ingest` to create a fresh baseline. See [`contracts/user-datastore-layout.md`](contracts/user-datastore-layout.md).
