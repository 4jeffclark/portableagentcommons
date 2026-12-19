# Portable Agent Behaviors Stack — PABS Standards Workbench

Entry point for the workbench. Defines the PABS format. **Not** a PABS distribution repo.

**PABS** (Portable Agent Behaviors Stack) — portable capability stacks for agent execution.

Standalone **distribution repos** contain only `README.md` and `*.pabs/` at repo root. This commons repository also hosts reference packs under [`../examples/`](../examples/).

### Versions

| Label | What it is |
| --- | --- |
| `pabsVersion: "0.1"` | **Wire schema** version on `pack.pabs.yaml` and `<id>.pabs.yaml`. Required by [`standard/pack.manifest.schema.json`](standard/pack.manifest.schema.json) and [`standard/playbook.manifest.schema.json`](standard/playbook.manifest.schema.json). Do not change it without a schema revision. |
| Document title (`v0.2`, `v0.3`, …) | **Document revision** of an individual standard file (`pabs-authoring.md`, `pabs-execution.md`, checklists). Independent of `pabsVersion`. |
| Pack `version` | Semver of that pack instance (for example Hello World `1.0.0`, PortfolioCoach `4.1.0`). |

---

## Workbench layout

```text
pabs/
  README.md           ← this file (workbench map + agent instructions)
  standard/           ← normative PABS standard
  documentation/      ← product guide and historical material
    pabs-workbench-guide.md
    examples/         ← index only; published packs live in ../../examples/
```

```text
Distribution repo (published product)     Pack instance ({packId}.pabs/)
my-product-app/                           pack.pabs.yaml
  README.md                               README.md
  {packId}.pabs/                           layer0-workflows/
                                          layer1-skills/
                                          layer2-overlays/
                                          layer3-playbooks/
                                          contracts/
```

| Term | Meaning |
| --- | --- |
| **Standards Workbench** | This `pabs/` tree inside Portable Agent Commons |
| **Distribution repo** | `README.md` + `*.pabs/` only; clients pull read-only copies |
| **Pack instance** | `{packId}.pabs/` — the behavior unit |
| **`userDatastore`** | User persistent data — bound at execution; never in PABS repos |

---

## File scope

| Path | Scope |
| --- | --- |
| [`README.md`](README.md) | Workbench identity, layout, vocabulary, agent instructions (this file) |
| [`standard/pabs-authoring.md`](standard/pabs-authoring.md) | Authoring standard — layout, layers, execution outcomes |
| [`standard/pabs-execution.md`](standard/pabs-execution.md) | Execution guide — refresh, bind, run, pre/post verification |
| [`standard/pre-run-checklist.md`](standard/pre-run-checklist.md) | Contract checklist before execution (workbench and pack refresh) |
| [`standard/post-run-checklist.md`](standard/post-run-checklist.md) | Contract checklist after execution |
| [`standard/pack.manifest.schema.json`](standard/pack.manifest.schema.json) | JSON Schema for `pack.pabs.yaml` |
| [`standard/playbook.manifest.schema.json`](standard/playbook.manifest.schema.json) | JSON Schema for `<playbook-id>.pabs.yaml` |
| [`standard/README.md`](standard/README.md) | Standard folder label |
| [`documentation/examples/`](documentation/examples/) | Pointer to published packs under [`../examples/`](../examples/) |
| [`documentation/pabs-workbench-guide.md`](documentation/pabs-workbench-guide.md) | Workbench product guide for users, contributors, and authors |
| [`documentation/README.md`](documentation/README.md) | Documentation folder index |
| [`documentation/dev-archive/`](documentation/dev-archive/) | Historical session exports and superseded material (not normative; excluded from Cursor indexing via [`pabs/.cursorignore`](.cursorignore)) |

---

## Agent instructions

For AI agents working in this `pabs/` tree. Human contributors may also use [`documentation/pabs-workbench-guide.md`](documentation/pabs-workbench-guide.md).

### Agent roles

| Role | Context | Purpose |
| --- | --- | --- |
| **Workbench agent** | This `pabs/` tree | Learn the standard; study reference instances; author or validate packs |
| **Execution agent** | A distribution repo | Learn PABS from [`standard/pabs-authoring.md`](standard/pabs-authoring.md), [`standard/pabs-execution.md`](standard/pabs-execution.md), and checklists; refresh workbench and pack before execution; consume `{packId}.pabs/` manifests and referenced layer artifacts |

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
- Validate manifests and layout: `python standard/validate-manifests.py` (schema, overlay paths under `layer2-overlays/`, playbook index, forbidden legacy artifacts). With no arguments this discovers packs under repo-root `examples/`.
- Gate metadata lives on `<playbook-id>.pabs.yaml` only (no `gates/` folder).
- All overlays live under `layer2-overlays/` (not under `layer3-playbooks/`).
- Pack shell entry is `pack.pabs.yaml`.
- Execution agents read [`standard/pabs-execution.md`](standard/pabs-execution.md), [`standard/pre-run-checklist.md`](standard/pre-run-checklist.md), and [`standard/post-run-checklist.md`](standard/post-run-checklist.md) after the authoring standard; refresh workbench standard and distribution pack before running any playbook unless the run request pins a `ref`.
- PABS is fire-and-forget: behavioral instructions only; no run manifests or execution tracking.
- Use Sketch-Then-Materialize: do not create whole example trees unless explicitly requested.
- Treat `documentation/dev-archive/` as historical only; normative source is `standard/`.

### Reference instances

| Instance | Workbench role | Path in this repo |
| --- | --- | --- |
| Hello World | Minimal layer coverage | [`../examples/hello-world/`](../examples/hello-world/) |
| PortfolioCoach | Domain pack | [`../examples/portfolio-coach/`](../examples/portfolio-coach/) |
