# PABS Post-Run Checklist v0.4

Contract-driven self-verification for execution agents after primary outputs are written. Complete this checklist before considering a run closed. Complete [`pre-run-checklist.md`](pre-run-checklist.md) before execution begins. PABS does not enforce either checklist automatically — the agent attests results in the run summary or report appendix.

Operational context: [`pabs-execution.md`](pabs-execution.md).

---

## How to use

1. Resolve the playbook's `outputs.primary.contract` (and any secondary contracts referenced by overlays or workflows).
2. Walk each section below; mark pass, fail, or not-applicable.
3. On fail: document the gap in the report appendix or run summary; do not claim the run is complete.

---

## Checklist

### Bindings and inputs

| # | Check | Source |
| --- | --- | --- |
| B1 | `{userDatastore}` was bound before any durable write | [`pabs-execution.md`](pabs-execution.md) |
| B2 | Playbook inputs resolved per layer 0 workflow and manifest defaults | Playbook manifest `inputs:`, `defaultResolution:` |
| B3 | **Inputs Resolved** block present when the output contract requires it | Output contract |

### Gates

| # | Check | Source |
| --- | --- | --- |
| G1 | Every required gate on the playbook manifest was cleared | `<playbook-id>.pabs.yaml` `gates:` |
| G2 | Minimum evidence recorded for each cleared gate (see [`pabs-authoring.md`](pabs-authoring.md#gates-and-evidence)) | Workflow or skill that clears the gate |
| G3 | Conditional gates (`when:`) skipped or cleared per resolved inputs | Playbook manifest |

### Skills and overlays

| # | Check | Source |
| --- | --- | --- |
| S1 | Each `uses:` skill ran per its `SKILL.md` Procedure | Playbook manifest |
| S2 | Bundled scripts invoked with `--datastore` / `--workspace` (or documented equivalent) when Scripts section requires | Skill `SKILL.md` |
| S3 | `scaffold` skills: agent filled narrative sections the script did not produce | Skill `outputCompleteness` |
| S4 | Quantitative tables in the delivered report trace to skill `Metrics.csv`, assembly CSVs, or contract-permitted narrative synthesis — not agent-invented figures | Skill outputs, output contract |
| S5 | When a skill returned `status: warn` or `exposureQualityValid: false`, attestation reflects failure or documents the gap — not silent pass | Skill `skill-result.json`, output contract |
| O1 | Overlays with matching `when:` applied; others omitted | Playbook manifest `overlays:` |

### Primary output

| # | Check | Source |
| --- | --- | --- |
| P1 | Report folder exists at path resolved from `outputs.primary.pathTemplate` | Playbook manifest |
| P2 | Path tokens substituted correctly (`{userDatastore}`, `{timestamp}`, playbook report id) | Playbook manifest, output contract |
| P3 | All **required artifacts** listed in the output contract exist on disk | Output contract |
| P4 | Report sections meet contract minimums (including overlay-conditional sections) | Output contract |
| P5 | Timestamps are actual generation time — no placeholders | Output contract |
| P6 | No overwrite of an existing report folder (new timestamp if collision) | Output contract |

### Datastore layout

| # | Check | Source |
| --- | --- | --- |
| D1 | Writes under `{userDatastore}` conform to layout contract when `pack.pabs.yaml` references one | `contracts/user-datastore-layout.md` or pack equivalent |
| D2 | Mismatches between contract paths and on-disk layout documented in the report | [`pabs-execution.md`](pabs-execution.md) |
| D3 | Portfolio linkage exposure symbols pass sanity check — no numeric-only tickers in weight tables; when `exposureQualityValid: false`, exposure tables omitted and attestation failed | Skill `Metrics.csv`, output contract |

### Workspace

| # | Check | Source |
| --- | --- | --- |
| W1 | Intermediate skill outputs written under ephemeral `{agentWorkspace}`, not mixed into `{userDatastore}` except contract-required deliverables | [`pabs-execution.md`](pabs-execution.md) |
| W2 | Ephemeral workspace for this run removed after verification passes (unless user requested retention or run failed) | [`pabs-execution.md`](pabs-execution.md) |

### Execution closure

| # | Check | Source |
| --- | --- | --- |
| E0 | Pre-run closure mode and exceptions recorded; post-run reads match attestation | [`pre-run-checklist.md`](pre-run-checklist.md#attestation) |
| E1 | When mode was `default`: no `{userDatastore}/reports/**` or other-run `{agentWorkspace}` reads used for synthesis | [`pabs-execution.md`](pabs-execution.md#default-deny) |
| E2 | Narrative sections synthesized from closure-set sources and skill-authorized fetches in this run (not verbatim prior report reuse unless continuity mode) | [`pabs-execution.md`](pabs-execution.md#structural-determinism-vs-narrative-independence) |
| E3 | When mode was not `default`: every non-closure read listed in report appendix or run summary | [`pabs-execution.md`](pabs-execution.md#continuity-modes) |

---

## Attestation

Record in the run summary or report appendix:

```text
Post-run checklist: <passed | failed>
Execution closure verified: <yes | no — list violations>
Non-closure reads (if any): <none | paths>
Failed items: <ids or "none">
Notes: <optional>
```
