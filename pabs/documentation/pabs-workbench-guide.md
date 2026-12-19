# PABS Workbench Guide

Human-facing guide for users, contributors, and pack authors. **Not** the PABS execution standard.

| Need | Read |
| --- | --- |
| Author or validate pack structure | [`../standard/pabs-authoring.md`](../standard/pabs-authoring.md) and JSON Schemas in [`../standard/`](../standard/) |
| Execute a pack | [`../standard/pabs-execution.md`](../standard/pabs-execution.md), [`../standard/pre-run-checklist.md`](../standard/pre-run-checklist.md), and [`../standard/post-run-checklist.md`](../standard/post-run-checklist.md) |
| See working instances | [`../../examples/`](../../examples/) |
| Workbench map | [`../README.md`](../README.md) |

Execution agents learn PABS from [`../standard/pabs-authoring.md`](../standard/pabs-authoring.md) and [`../standard/pabs-execution.md`](../standard/pabs-execution.md), then consume pack instances from a **distribution repo** (`README.md` + `{packId}.pabs/` at repo root). In this commons repository, published packs live under [`../../examples/`](../../examples/). This document does not define runtime bootstrap or engine integration.

Standalone distribution repos contain only `README.md` and `*.pabs/` at repo root. This commons repo hosts those reference packs under `examples/` in addition to the workbench.

---

## What PABS is

**Portable Agent Behaviors Stack** (PABS) is a portable, runtime-neutral format for domain workflows that agents discover and execute.

A pack describes:

- User intents (playbooks)
- Inputs to resolve
- Skills, workflows, overlays, and contracts to compose
- Primary outputs to produce

PABS is **fire-and-forget**: it supplies behavioral instructions for execution agents. It has no ongoing involvement after primary outputs are written. Execution tracking is out of scope.

PABS is not a replacement for [Agent Skills](https://agentskills.io), MCP, a runtime orchestrator, or an application framework.

---

## Workbench layout

The `pabs/` tree in Portable Agent Commons is the **PABS Standards Workbench** — format definition and reference material. It is **not** a PABS distribution repo.

```text
pabs/
  README.md           workbench map
  standard/           normative standard (authoring + JSON Schema)
  documentation/      product guide and historical material
    pabs-workbench-guide.md
    examples/         index pointing at ../../examples/
```

| Folder | Role |
| --- | --- |
| [`standard/`](../standard/) | Authoritative standard. Manifests are YAML; validity is defined by JSON Schema. Includes `pabs-authoring.md`, `pabs-execution.md`, `pre-run-checklist.md`, and `post-run-checklist.md`. |
| [`documentation/`](../documentation/) | Product context for humans and format reference instances. |
| [`documentation/examples/`](examples/) | Index only. Published packs: [`../../examples/`](../../examples/). Must conform to `standard/`. |

When `standard/` and an example disagree, **update the example** to match the standard.

---

## Repository shapes

**Distribution repo** (published product):

```text
my-product-app/
  README.md              pack index (user welcome)
  {packId}.pabs/
```

Only `README.md` and `*.pabs/` folders at repo root.

**Pack instance** (`{packId}.pabs/`):

```text
{packId}.pabs/
  pack.pabs.yaml          entry manifest
  README.md              user welcome (not execution authority)
  layer0-workflows/
  layer1-skills/
  layer2-overlays/
  layer3-playbooks/<id>/          playbook manifests only (<id>.pabs.yaml)
  contracts/
```

Same shape in [`../../examples/`](../../examples/) and in a distribution repo.

---

## Vocabulary

| Term | Meaning |
| --- | --- |
| Pack | Domain package: playbooks, skills, workflows, overlays, contracts, manifests |
| Playbook | User-intent workflow (layer 3) |
| Skill | Granular capability — [agentskills.io](https://agentskills.io) directory under `layer1-skills/` |
| Workflow | Shared lifecycle step — markdown under `layer0-workflows/` |
| Overlay | Optional augmentation — markdown under `layer2-overlays/`; referenced from playbook manifest `overlays:` |
| Contract | Durable data, artifact, or naming rule — markdown under `contracts/` |
| Gate | Playbook precondition — declared on `<playbook-id>.pabs.yaml`; cleared by workflows |
| `{userDatastore}` | User persistent data; bound at execution; never in PABS repos |
| `{agentWorkspace}` | Optional ephemeral working area; execution agent chooses when not supplied; cleaned up after the run |
| **Execution closure** | The set of pack artifacts and datastore paths authorized as inputs for one run; default denies prior reports and other runs' workspace |
| **Ambient context** | Session chat, indexed workspace files, and undirected search results — non-authoritative during execution unless promoted into closure |
| **Continuity mode** | Named relaxation of default closure when user or manifest explicitly authorizes reading prior deliverables |

Layer numbering (0–3), manifest fields, and execution outcomes are defined in [`../standard/pabs-authoring.md`](../standard/pabs-authoring.md). Execution closure is defined in [`../standard/pabs-execution.md`](../standard/pabs-execution.md#execution-closure-and-memory-planes).

---

## Playbook modes

| Mode | Outcome |
| --- | --- |
| Discovery | Answer what the pack can do |
| Execution | Run a playbook after intent is clear |
| Factory | Modify the pack itself |

Keep discovery from triggering datastore reads or report generation.

At execution handoff, agents re-resolve inputs from manifests — prior chat and visible old reports are not implicit inputs unless the user declares continuity. See [Execution closure](#execution-closure) below.

---

## Execution closure

PABS execution is **closure-first**: each run may treat as authoritative only what the pack manifest, contracts, and resolved inputs authorize. This preserves pack supremacy over agent session memory and prevents prior report folders from acting as a shadow prompt library.

| What | Default during execution |
| --- | --- |
| Pack manifests, referenced skills, contracts | **In closure** — authoritative |
| Contract-declared datastore (raw, canonical, knowledge) | **In closure** — authoritative |
| `{userDatastore}/reports/` from prior runs | **Out of closure** — do not read for synthesis |
| Other runs' `{agentWorkspace}` | **Out of closure** |
| User-confirmed durable knowledge | **In closure** when persistence contract declares it |
| Session chat, workspace index | **Non-authoritative** unless bound as a resolved input |

**Continuity** (revise a prior report, compare runs, continue a thread) requires an explicit mode and named paths — not undirected search. Normative rules: [`../standard/pabs-execution.md`](../standard/pabs-execution.md#execution-closure-and-memory-planes).

### Execution closure platform patterns

Non-normative patterns hosts may adopt to reinforce closure (PABS still requires agent attestation):

| Pattern | Host | Effect |
| --- | --- | --- |
| Ignore prior reports | `.cursorignore` on `{userDatastore}/reports/**` | Reduces accidental reads in IDE agents |
| Clean fixture datastore | CI with minimal `UserData/` snapshot | Isolated regression runs |
| Fresh session per run | Cursor / SDK session boundary | Weakens ambient chat carryover |
| Run-scoped workspace | Per-run subdirectory under `.tmp/runs/` | Prevents cross-run workspace reuse |
| Closure attestation in report appendix | Any | Auditable pass/fail without sandbox |

Platforms that cannot enforce reads rely on checklist attestation and post-run self-reporting of violations.

---

## Core vs augmented output

Every playbook defines **core output** that runs without optional overlays. Overlays add evaluation, enrichment, presentation, policy, or similar behavior when manifest conditions match.

---

## Naming

| Item | Convention |
| --- | --- |
| Product name | Portable Agent Behaviors Stack; shorthand **PABS** |
| Pack folder | `{packId}.pabs/` (kebab-case `packId`) |
| Pack manifest | `pack.pabs.yaml` |
| Playbook manifest | `layer3-playbooks/<playbook-id>/<playbook-id>.pabs.yaml` |
| Skill directory | `layer1-skills/<skill-id>/` matching `SKILL.md` frontmatter `name` |
| Overlay file | `layer2-overlays/<overlay-id>.md` (kebab-case; referenced from playbook manifest `overlays:`) |
| Playbook / gate ids | kebab-case |

---

## Authoring a pack

1. Read [`../standard/pabs-authoring.md`](../standard/pabs-authoring.md).
2. Study [`../../examples/hello-world/hello-world.pabs/`](../../examples/hello-world/hello-world.pabs/) for minimal layer coverage.
3. Create `{packId}.pabs/` with `pack.pabs.yaml` as entry.
4. Add layer 0–3 artifacts and `contracts/`; reference them from manifests.
5. Write pack `README.md` as user welcome content — examples and narrative, not a manifest duplicate.
6. Validate manifests:

```bash
pip install -r standard/requirements.txt
python standard/validate-manifests.py path/to/pack.pabs.yaml path/to/hello-world.pabs.yaml
```

7. Publish as a distribution repo (`README.md` + `*.pabs/` only). Example: [`../../examples/hello-world/`](../../examples/hello-world/).

---

## Contributing to the workbench

- Propose standard changes in [`../standard/pabs-authoring.md`](../standard/pabs-authoring.md) and JSON Schemas together.
- Add or update published packs under [`../../examples/`](../../examples/) to exercise standard features.
- Run `python standard/validate-manifests.py` with no arguments to validate all example manifests and layout rules (discovers repo-root `examples/`).
- Do not duplicate normative rules in this folder — keep product prose here, standard prose in `standard/`.

---

## Distribution (future)

A Pack Store or registry is not part of the current standard. Distribution today is: a public git repo with `README.md` and one or more `{packId}.pabs/` folders.
