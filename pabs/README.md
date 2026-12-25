# Portable Agent Behaviors Stack — PABS Standards Workbench

Entry point for the PABS Standards Workbench. Published packs live under [`../examples/`](../examples/).

**PABS** (Portable Agent Behaviors Stack) is a first-party `PA*` member standard of Portable Agent Commons ([`../SPEC.md`](../SPEC.md)) — portable capability stacks for agent execution.

A published pack is `README.md` plus `{packId}.pabs/` at that pack’s root. This repository hosts reference packs under [`../examples/`](../examples/).

## Versioning

PABS version numbers are independent axes. Wire schema `pabsVersion` `"0.1"`, authoring standard v0.2, execution guide v0.3, pre-run checklist v0.3, and post-run checklist v0.4 each version a different contract.

| Axis | Where it lives | What it versions | Bumps when |
| --- | --- | --- | --- |
| Wire schema `pabsVersion` `"0.1"` | `pack.pabs.yaml` and `<id>.pabs.yaml`; const in [`standard/pack.manifest.schema.json`](standard/pack.manifest.schema.json) and [`standard/playbook.manifest.schema.json`](standard/playbook.manifest.schema.json) | Manifest wire format | The JSON Schema `pabsVersion` const changes |
| Authoring standard v0.2 | Title of [`standard/pabs-authoring.md`](standard/pabs-authoring.md) | Authoring rules (layout, layers, manifests, outcomes) | That file’s normative content changes |
| Execution guide v0.3 | Title of [`standard/pabs-execution.md`](standard/pabs-execution.md) | Execution procedure (refresh, bind, run, verify) | That file’s normative content changes |
| Pre-run checklist v0.3 | Title of [`standard/pre-run-checklist.md`](standard/pre-run-checklist.md) | Pre-run refresh and closure contract | That file’s checklist contract changes |
| Post-run checklist v0.4 | Title of [`standard/post-run-checklist.md`](standard/post-run-checklist.md) | Post-run self-verification contract | That file’s checklist contract changes |
| Pack `version` | `pack.pabs.yaml` `version` | That pack instance | That pack’s published behavior changes |

---

## Workbench layout

```text
pabs/
  README.md           ← this file (workbench map + agent instructions)
  standard/           ← normative PABS standard
  documentation/      ← product guide
    pabs-workbench-guide.md
    examples/         ← index only; published packs live in ../../examples/
```

```text
Published pack                                    Pack instance ({packId}.pabs/)
my-product-app/                                   pack.pabs.yaml
  README.md                                       README.md
  {packId}.pabs/                                   layer0-workflows/
                                                  layer1-skills/
                                                  layer2-overlays/
                                                  layer3-playbooks/
                                                  contracts/
```

| Term | Meaning |
| --- | --- |
| **Standards Workbench** | This `pabs/` tree inside Portable Agent Commons |
| **Published pack** | `README.md` + `*.pabs/` only; clients pull read-only copies |
| **Pack instance** | `{packId}.pabs/` — the behavior unit |
| **`userDatastore`** | User persistent data — bound at execution; never in PABS trees |

---

## File scope

| Path | Scope |
| --- | --- |
| [`README.md`](README.md) | Workbench identity, layout, vocabulary, agent instructions (this file) |
| [`standard/pabs-authoring.md`](standard/pabs-authoring.md) | Authoring standard — layout, layers, execution outcomes |
| [`standard/pabs-execution.md`](standard/pabs-execution.md) | Execution guide — refresh, bind, run, pre/post verification; [threat model](standard/pabs-execution.md#threat-model) |
| [`standard/pre-run-checklist.md`](standard/pre-run-checklist.md) | Contract checklist before execution (workbench and pack refresh) |
| [`standard/post-run-checklist.md`](standard/post-run-checklist.md) | Contract checklist after execution |
| [`standard/pack.manifest.schema.json`](standard/pack.manifest.schema.json) | JSON Schema for `pack.pabs.yaml` |
| [`standard/playbook.manifest.schema.json`](standard/playbook.manifest.schema.json) | JSON Schema for `<playbook-id>.pabs.yaml` |
| [`standard/README.md`](standard/README.md) | Standard folder label |
| [`documentation/examples/`](documentation/examples/) | Pointer to published packs under [`../examples/`](../examples/) |
| [`documentation/pabs-workbench-guide.md`](documentation/pabs-workbench-guide.md) | Workbench product guide for users, contributors, and authors |
| [`documentation/README.md`](documentation/README.md) | Documentation folder index |

---

## Agent instructions

For AI agents working in this `pabs/` tree. Human contributors may also use [`documentation/pabs-workbench-guide.md`](documentation/pabs-workbench-guide.md).

### Agent roles

| Role | Context | Purpose |
| --- | --- | --- |
| **Workbench agent** | This `pabs/` tree | Learn the standard; study reference instances; author or validate packs |
| **Execution agent** | A published pack | Learn PABS from [`standard/pabs-authoring.md`](standard/pabs-authoring.md), [`standard/pabs-execution.md`](standard/pabs-execution.md), and checklists; refresh workbench and pack before execution; consume `{packId}.pabs/` manifests and referenced layer artifacts |

Published packs in this repository live under [`../examples/`](../examples/). They are the execution and validation targets. `documentation/examples/` is an index only.

### Read order (workbench agents)

| Need | Read |
| --- | --- |
| Authoring standard | [`standard/pabs-authoring.md`](standard/pabs-authoring.md) |
| Execution guide | [`standard/pabs-execution.md`](standard/pabs-execution.md) |
| Pre-run checklist | [`standard/pre-run-checklist.md`](standard/pre-run-checklist.md) |
| Post-run checklist | [`standard/post-run-checklist.md`](standard/post-run-checklist.md) |
| JSON Schemas and validator | [`standard/`](standard/) |
| Human product guide | [`documentation/pabs-workbench-guide.md`](documentation/pabs-workbench-guide.md) |
| Reference pack instances | [`../examples/`](../examples/) |

Pack `README.md` files are user welcome only — not execution authority.

### Work rules

- Treat `standard/` as normative; when `standard/` and an example disagree, update the example.
- Validate manifests and layout: `python standard/validate-manifests.py` (schema, overlay paths under `layer2-overlays/`, playbook index, forbidden generic `playbook.pabs.yaml` filenames). With no arguments this discovers packs under repo-root `examples/`.
- Gate metadata lives on `<playbook-id>.pabs.yaml` only (no `gates/` folder).
- All overlays live under `layer2-overlays/` (not under `layer3-playbooks/`).
- Pack shell entry is `pack.pabs.yaml`.
- Execution agents read [`standard/pabs-execution.md`](standard/pabs-execution.md), [`standard/pre-run-checklist.md`](standard/pre-run-checklist.md), and [`standard/post-run-checklist.md`](standard/post-run-checklist.md) after the authoring standard; refresh workbench standard and published pack before running any playbook unless the run request pins a `ref`.
- PABS is fire-and-forget: behavioral instructions only; no run manifests or execution tracking.
- Use Sketch-Then-Materialize: do not create whole example trees unless explicitly requested.

### Reference instances

| Instance | Workbench role | Path in this repo |
| --- | --- | --- |
| Hello World | Minimal layer coverage | [`../examples/hello-world/`](../examples/hello-world/) |
| Hello World in PASW | Pack filed and run inside a PASW project | [`../examples/hello-world-in-pasw/`](../examples/hello-world-in-pasw/) |
| PortfolioCoach | Domain pack | [`../examples/portfolio-coach/`](../examples/portfolio-coach/) |
