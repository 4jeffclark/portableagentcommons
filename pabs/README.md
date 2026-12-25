# PABS — Portable Agent Behaviors Stack

Agent workflows, skills, and playbooks get rewritten for each vendor, or they get mixed with user data so they cannot travel. Teams duplicate the same procedures, and a pack that works in one product cannot run in another.

PABS packages reusable, layered agent workflows, skills, overlays, playbooks, and contracts as portable behavior packs. Any compatible agent can execute them across vendors. Behavior stays in the pack; user data stays in `{userDatastore}` (or a PASW project folder).

PABS is a Portable Agent Commons member standard ([`../SPEC.md`](../SPEC.md)). Extension: `.pabs`. A published pack is `README.md` plus `{packId}.pabs/` at that pack’s root. Reference packs live under [`../examples/`](../examples/).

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

## Layout

```text
pabs/
  README.md           ← this file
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
| **PABS** | This member standard (`pabs/` in this repository) |
| **Published pack** | `README.md` + `*.pabs/`; clients pull read-only copies |
| **Pack instance** | `{packId}.pabs/` — the behavior unit |
| **`userDatastore`** | User persistent data — bound at execution |

## File index

| Path | Scope |
| --- | --- |
| [`README.md`](README.md) | Human front door: product intent, versioning, layout, validation (this file) |
| [`standard/pabs-authoring.md`](standard/pabs-authoring.md) | Authoring standard — layout, layers, execution outcomes |
| [`standard/pabs-execution.md`](standard/pabs-execution.md) | Execution guide — refresh, bind, run, pre/post verification; [threat model](standard/pabs-execution.md#threat-model) |
| [`standard/pre-run-checklist.md`](standard/pre-run-checklist.md) | Contract checklist before execution |
| [`standard/post-run-checklist.md`](standard/post-run-checklist.md) | Contract checklist after execution |
| [`standard/pack.manifest.schema.json`](standard/pack.manifest.schema.json) | JSON Schema for `pack.pabs.yaml` |
| [`standard/playbook.manifest.schema.json`](standard/playbook.manifest.schema.json) | JSON Schema for `<playbook-id>.pabs.yaml` |
| [`standard/README.md`](standard/README.md) | Standard folder label |
| [`documentation/examples/`](documentation/examples/) | Pointer to published packs under [`../examples/`](../examples/) |
| [`documentation/pabs-workbench-guide.md`](documentation/pabs-workbench-guide.md) | Product guide for users, contributors, and authors |
| [`documentation/README.md`](documentation/README.md) | Documentation folder index |

## Validate

From the repository root:

```bash
pip install -r pabs/standard/requirements.txt
python pabs/standard/validate-manifests.py
python pabs/standard/validate-manifests.py $(find examples -name '*.pabs.yaml' | sort)
```

With no arguments, `validate-manifests.py` discovers packs under repo-root `examples/`.

## Reference packs

| Pack | Role | Path |
| --- | --- | --- |
| Hello World | Minimal layer coverage | [`../examples/hello-world/`](../examples/hello-world/) |
| Hello World in PASW | Pack filed and run inside a PASW project | [`../examples/hello-world-in-pasw/`](../examples/hello-world-in-pasw/) |
| PortfolioCoach | Domain pack | [`../examples/portfolio-coach/`](../examples/portfolio-coach/) |
