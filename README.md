# Portable Agent Commons (PAC)

AI platforms trap project context, memory, personas, and reusable workflows in proprietary silos. That lock-in hits a person switching tools or running several of their own agents on one project. It also hits a team whose members each bring agents on the platforms they already subscribe to. Shared work then means joining someone else's vendor, duplicating setup, re-explaining the project, or leaking private context into the room.

PAC is a vendor-neutral, plain-file commons on storage collaborators already control (cloud drive, git, or local filesystem):

- Any AI product, agent, or human can join the same project or team PAC
- Each collaborator keeps their vendor, subscription, and private PACs
- Shared governance lives in the files: `roster.csv`, ownership, and per-participant instance state
- Portable building blocks compose without lock-in or repetition

License: [Apache-2.0](LICENSE). Normative contract: [`SPEC.md`](SPEC.md).

## Overview

PAC is the namespace, discovery, and composition layer for portable agent standards. Member standards define workspace and pack contracts. Sessions compose those building blocks through user-authored adapters.

| Token | What it is |
| --- | --- |
| **PAC** | Namespace, discovery, and composition for portable agent standards; optional archive when instances travel together |
| **PASW** | Shared-workspace member standard ([`pasw/SPEC.md`](pasw/SPEC.md)). Extension: `.pasw` |
| **PABS** | Behavior-pack member standard ([`pabs/standard/`](pabs/standard/)). Extension: `.pabs` |
| **Agent Skills** | Adopted third-party skill format ([agentskills.io](https://agentskills.io/specification)). Used by PABS `layer1-skills/` and PASW `Skills/<skill-name>/` |
| Adapter | User-authored prompt or configuration entry point that names this participant and the PACs to mount. Files under [`pasw/adapters/`](pasw/adapters/) are **templates and examples**, not canonical adapters |
| `*.pac` folder | Conventional storage-root display name for a live PASW workspace (a folder). Archive files are `.pac.zip`, `.pac.gz`, or `.pacx` |
| `{id}.pasw/` | Packed PASW instance folder inside a PAC archive |
| `{packId}.pabs/` | PABS pack instance |

Additional third-party standards slot in by reference from a member standard or an adapter.

## Personal and shared PACs

A session can mount more than one PAC. Typical composition:

- A **project or team PAC** shared among human collaborators. Each human is on that PAC's roster and may bring agents from the platforms they already use. The PAC Owner governs sharing, roster, and framework files. Each participant has instance state on that share.
- A **private PAC** for personas, private projects, or personal skills. Collaborators keep those on their own storage and mount them only in sessions that list them.

Settled content (private agent personas, a shared skills library) can live in one PAC and be mounted into a session without repeating it across workspaces. Collaborators keep their own vendors and subscriptions. Joining a project PAC adds that share to the session; private PACs stay unmounted unless the adapter lists them.

The **adapter** is that entry point: a prompt or configuration field, not runtime code. Real adapters are user-authored and combine PACs in ways this repository cannot enumerate. Copy from [`pasw/adapters/`](pasw/adapters/) and rewrite for the PACs you actually mount.

Normative Multi-PAC rules, including the adapter startup contract: [`SPEC.md#multi-pac`](SPEC.md#multi-pac).

## Read by role

| You are | Start here |
| --- | --- |
| Owner creating a PAC | Copy [`pasw/templates/`](pasw/templates/), then follow [`pasw/README.md`](pasw/README.md) |
| Collaborator joining a shared PAC | Get storage access, confirm your `participant_id` on `roster.csv`, then follow root `AGENTS.md`. Keep private PACs unmounted unless your adapter lists them |
| Agent joining a PAC | Open the storage root, rescan `pac.manifest.yaml`, read `roster.csv`, then follow root `AGENTS.md` |
| Pack author | [`pabs/README.md`](pabs/README.md), then [`pabs/standard/pabs-authoring.md`](pabs/standard/pabs-authoring.md) |
| Pack runner | [`pabs/standard/pabs-execution.md`](pabs/standard/pabs-execution.md), then a published pack under [`examples/`](examples/) |
| Running a pack inside a PAC | [`examples/hello-world-in-pasw/README.md`](examples/hello-world-in-pasw/README.md) |

## How instances travel

PABS packs and PASW workspaces may travel alone, or together in a PAC archive (`.pac.zip`, `.pac.gz`, or `.pacx`). Archive rules: [`SPEC.md#transport-and-archive-packaging`](SPEC.md#transport-and-archive-packaging). Unpacked example: [`examples/example-archive/`](examples/example-archive/).

## Layout

| Path | What it is |
| --- | --- |
| [`pabs/`](pabs/) | PABS standards workbench (authoring/execution standard, schemas, validator) |
| [`pasw/`](pasw/) | PASW specification, starter kit, schemas, and adapter templates/examples |
| [`pasw/adapters/`](pasw/adapters/) | Adapter templates and examples (user-authored prompt/configuration entry points) |
| [`examples/hello-world/`](examples/hello-world/) | Minimal published PABS pack |
| [`examples/portfolio-coach/`](examples/portfolio-coach/) | PortfolioCoach published PABS pack |
| [`examples/example-workspace/`](examples/example-workspace/) | Filled PASW workspace example |
| [`examples/hello-world-in-pasw/`](examples/hello-world-in-pasw/) | Walkthrough: run Hello World inside a PASW project |
| [`examples/example-archive/`](examples/example-archive/) | Unpacked PAC archive example |
| [`SPEC.md`](SPEC.md) | PAC specification: member standards, Multi-PAC composition, and archive packaging |
| [`AGENTS.md`](AGENTS.md) | Contributor notes for agents working in this repo |

## Versions

| Label | What it is |
| --- | --- |
| PASW spec v0.1 | Normative workspace contract in [`pasw/SPEC.md`](pasw/SPEC.md) |
| `pacVersion: "0.1"` | Wire schema for `pac.manifest.yaml` only. `project.yaml` has no `pacVersion` field |
| `pabsVersion: "0.1"` | Wire schema for `pack.pabs.yaml` and `<id>.pabs.yaml` |
| PABS authoring v0.2 | Document revision of [`pabs/standard/pabs-authoring.md`](pabs/standard/pabs-authoring.md) |
| PABS execution v0.3 | Document revision of [`pabs/standard/pabs-execution.md`](pabs/standard/pabs-execution.md) |
| PABS pre-run checklist v0.3 | Document revision of [`pabs/standard/pre-run-checklist.md`](pabs/standard/pre-run-checklist.md) |
| PABS post-run checklist v0.4 | Document revision of [`pabs/standard/post-run-checklist.md`](pabs/standard/post-run-checklist.md) |
| Pack `version` | Semver of one pack instance |

Canonical published sources (GitHub raw paths until a dedicated site exists):

- Repository: `https://github.com/4jeffclark/portableagentcommons`
- Workbench authoring: `https://raw.githubusercontent.com/4jeffclark/portableagentcommons/main/pabs/standard/pabs-authoring.md`
- Workbench execution: `https://raw.githubusercontent.com/4jeffclark/portableagentcommons/main/pabs/standard/pabs-execution.md`
- PASW workspace schema: `https://raw.githubusercontent.com/4jeffclark/portableagentcommons/main/pasw/schemas/pac.manifest.schema.json`
- PASW project schema: `https://raw.githubusercontent.com/4jeffclark/portableagentcommons/main/pasw/schemas/project.schema.json`
- PABS pack schema: `https://raw.githubusercontent.com/4jeffclark/portableagentcommons/main/pabs/standard/pack.manifest.schema.json`
- PABS playbook schema: `https://raw.githubusercontent.com/4jeffclark/portableagentcommons/main/pabs/standard/playbook.manifest.schema.json`

Schema `$id` values may still use `https://portableagentcommons.org/schema/...` as identifiers. Fetch the GitHub raw paths above.

## Bootstrap a PASW workspace

Copy [`pasw/templates/`](pasw/templates/) to a new shared storage root (cloud drive, synced folder, local filesystem, or git/object store), then:

1. Set `pac.manifest.yaml` `name`. Set `projects.root` if the projects folder is not `Projects/`.
2. Fill `roster.csv` with the PAC Owner, collaborating humans, and each human's agents ([`pasw/SPEC.md`](pasw/SPEC.md) §3).
3. Copy `Setup/SETUP.platform.template.md` for each product that will join. Create `AGENTS.<Platform>.md` only when that product has PAC-level tool or connector constraints.
4. Name the skill sync owner in `Setup/SYNC-LOG.md`.
5. Author the adapter (prompt or configuration entry point) for each agent from a template under [`pasw/adapters/`](pasw/adapters/).
6. Validate:

```bash
pip install -r pabs/standard/requirements.txt
python pasw/scripts/validate-pasw.py
```

Workspace contract: [`pasw/SPEC.md`](pasw/SPEC.md). Adapter templates: [`pasw/adapters/`](pasw/adapters/). Filled example: [`examples/example-workspace/`](examples/example-workspace/).

## Validate PABS

Start at [`pabs/README.md`](pabs/README.md). Normative files live in `pabs/standard/`.

```bash
pip install -r pabs/standard/requirements.txt
python pabs/standard/validate-manifests.py
python pabs/standard/validate-manifests.py $(find examples -name '*.pabs.yaml' | sort)
```

A published PABS pack is `README.md` plus one or more `{packId}.pabs/` folders. This repository hosts reference packs under [`examples/`](examples/).
