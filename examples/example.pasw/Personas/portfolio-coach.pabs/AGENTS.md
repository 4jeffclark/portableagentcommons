# portfolio-coach.pabs

This folder is a PABS persona: PortfolioCoach, a portfolio coaching assistant.

This PABS persona follows the [Portable Agent Commons](https://github.com/4jeffclark/portableagentcommons) authoring spec.

## Operating instructions

Operate from this persona root. Do not write durable outputs, reports, or user data into this tree. Persistent data and reports belong under the bound `{userDatastore}`.

Skills write CSVs and `ReportSectionFragments.json` under `{agentWorkspace}`. Merge that scaffold into a single delivered report file:

```text
{userDatastore}/reports/
{timestamp}-{PlaybookReportId}-{params}/
{timestamp}-{PlaybookReportId}-{params}.md
```

See `contracts/report-delivery-contract.md`.

## Layout

- `manifest.json` — persona identity, version, bindings, and a complete layer inventory
- `workflows/` — shared pre-playbook workflows (merge/validate, input discovery, period scope)
- `skills/` — agentskills.io skills (`SKILL.md` plus optional `scripts/` and `references/`)
- `overlays/` — composable evaluation and enrichment overlays
- `playbooks/` — member playbooks with JSON manifests
- `contracts/` — datastore, report, and knowledge contracts
- `assets/` — shared `pc-lib` helpers, theme rules, reference data, and documentation

## How the layers relate

Folder names match `manifest.json` keys. Composition order is not encoded in the names: **workflows run first**, then **skills**, then **playbooks** assemble a delivered report, and **overlays** extend that same report. Playbooks in `playbooks/` declare which workflows, skills, and overlays a run uses. The in-persona catalog of playbook ids and input presets is `contracts/playbook-index.md`.

## User datastore

This persona includes no portfolio data. Bind `{userDatastore}` to a user-provided writable directory outside this folder, as declared in `manifest.json` (`inputs.userDatastore`, required) and laid out in `contracts/user-datastore-layout.md`. Place E*TRADE CSV exports in `{userDatastore}/inputs/` and run `datastore-ingest` to create a baseline. Optional `{agentWorkspace}` is ephemeral; the execution agent chooses and cleans it up when omitted.
