# Portable Agent Commons (PAC)

AI platforms trap project context, memory, personas, and reusable workflows in proprietary silos. That lock-in hits a person switching tools or running several of their own agents on one project. It also hits a team whose members each bring agents on the platforms they already subscribe to. Shared work then means joining someone else's vendor, duplicating setup, re-explaining the project, or leaking private context into the room.

PAC is a vendor-neutral, plain-file commons on storage collaborators already control (cloud drive, git, or local filesystem):

- Any AI product, agent, or human can join the same project or team PAC
- Each collaborator keeps their vendor, subscription, and private PACs
- Shared governance lives in the files: `roster.csv`, ownership, and per-participant instance state
- Portable building blocks compose without lock-in or repetition

PAC is the namespace, discovery, and composition layer for portable agent standards. It hosts first-party `PA*`-prefixed specifications, composes adopted third-party standards by reference, and publishes informative platform and tool adapters.

| | |
| --- | --- |
| Commons | **PAC** — Portable Agent Commons |
| Role | Namespace, discovery, and composition: first-party `PA*` specs, adopted third-party standards, informative adapters |
| License | [Apache-2.0](LICENSE) |

First-party member-standard names are four letters starting with **PA**, such as **PASW** and **PABS**.

## Extensibility

| Kind | What it is | In this tree |
| --- | --- | --- |
| First-party `PA*` specs | Normative contracts authored here | **PABS**, **PASW** |
| Adopted third-party standards | External contracts PAC composes by reference | [Agent Skills](https://agentskills.io/specification) (`agentskills.io`) |
| Informative adapters | Platform and storage bindings | [`pasw/adapters/`](pasw/adapters/) |

Additional third-party standards slot in by **reference** from a `PA*` spec or an adapter.

| Subspec | Expansion | Extension | Role |
| --- | --- | --- | --- |
| **PABS** | Portable Agent Behaviors Stack | `.pabs` | Portable behavior packs (workflows, skills, overlays, playbooks, contracts) |
| **PASW** | Portable Agent Shared Workspace | `.pasw` | Shared workspace for hosted agents, private agents, and humans |

PABS `layer1-skills/` and PASW `Skills/<skill-name>/` use [Agent Skills](https://agentskills.io/specification) as the skill format.

## Naming map

| Token | What it is |
| --- | --- |
| **PAC** | Namespace, discovery, and composition layer for portable agent standards, and the archive bundle that can carry instances together |
| **PASW** | The shared-workspace contract. Spec: [`pasw/SPEC.md`](pasw/SPEC.md) |
| **PABS** | The behavior-pack contract. Spec: [`pabs/standard/`](pabs/standard/) |
| **Agent Skills** | Adopted third-party skill format ([agentskills.io](https://agentskills.io/specification)). Used by PABS `layer1-skills/` and PASW `Skills/<skill-name>/` |
| Adapters | Informative platform and storage bindings. [`pasw/adapters/`](pasw/adapters/) |
| `*.pac` folder | Conventional **storage-root display name** for a live PASW workspace (for example `example-workspace.pac`). A folder, not an archive file |
| `{id}.pasw/` | Packed PASW instance folder inside a PAC archive |
| `{packId}.pabs/` | PABS pack instance |
| `.pac.zip` / `.pac.gz` / `.pacx` | PAC archive files. Do **not** use a bare `.pac` file extension (Proxy Auto-Config clash) |

Root [`SPEC.md`](SPEC.md) is the PAC specification: member standards, Multi-PAC composition, and archive packaging. The workspace contract is [`pasw/SPEC.md`](pasw/SPEC.md).

## Read by role

| You are | Start here |
| --- | --- |
| Owner creating a PAC | Copy [`pasw/templates/`](pasw/templates/), then follow [`pasw/README.md`](pasw/README.md) |
| Collaborator joining a shared PAC | Get storage access, confirm your `participant_id` on `roster.csv`, then follow root `AGENTS.md`. Keep private PACs unmounted |
| Agent joining a PAC | Open the storage root, rescan `pac.manifest.yaml`, read `roster.csv`, then follow root `AGENTS.md` |
| Pack author | [`pabs/README.md`](pabs/README.md), then [`pabs/standard/pabs-authoring.md`](pabs/standard/pabs-authoring.md) |
| Pack runner | [`pabs/standard/pabs-execution.md`](pabs/standard/pabs-execution.md), then a published pack under [`examples/`](examples/) |
| Running a pack inside a PAC | [`examples/hello-world-in-pasw/README.md`](examples/hello-world-in-pasw/README.md) |

A participant is either on `roster.csv` or not a member of that PAC.

## How instances travel

A **PABS pack instance** (`{packId}.pabs/`) or a **PASW workspace instance** may travel **alone** (copied or published as its own tree).

They may also travel **together** inside a **PAC archive**:

| Form | Use |
| --- | --- |
| `.pac.zip` | PAC archive (zip) |
| `.pac.gz` | PAC archive (gzip) |
| `.pacx` | Single-extension alternative for the same archive |

Archive packaging: [`SPEC.md`](SPEC.md#transport-and-archive-packaging). Unpacked archive example: [`examples/example-archive/`](examples/example-archive/).

## Layout

| Path | What it is |
| --- | --- |
| [`pabs/`](pabs/) | PABS standards workbench (authoring/execution standard, schemas, validator) |
| [`pasw/`](pasw/) | PASW specification, starter kit, schemas, and informative adapters |
| [`pasw/adapters/`](pasw/adapters/) | Informative platform and storage bindings |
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
2. Fill `roster.csv` with the PAC Owner, collaborating humans, and each human's agents. Look up identities by `participant_id`, never by hardcoded accounts. Once assigned, a `participant_id` is never renamed.
3. Copy `Setup/SETUP.platform.template.md` for each product that will join. Create `AGENTS.<Platform>.md` only when that product has PAC-level tool or connector constraints.
4. Name the skill sync owner in `Setup/SYNC-LOG.md`.
5. Validate:

```bash
pip install -r pabs/standard/requirements.txt
python pasw/scripts/validate-pasw.py
```

Normative spec: [`pasw/SPEC.md`](pasw/SPEC.md). Informative platform bindings: [`pasw/adapters/`](pasw/adapters/). Filled example: [`examples/example-workspace/`](examples/example-workspace/).

## Validate PABS

Start at [`pabs/README.md`](pabs/README.md). Normative files live in `pabs/standard/`.

```bash
pip install -r pabs/standard/requirements.txt
python pabs/standard/validate-manifests.py
python pabs/standard/validate-manifests.py $(find examples -name '*.pabs.yaml' | sort)
```

A published PABS pack is `README.md` plus one or more `{packId}.pabs/` folders. This repository hosts reference packs under [`examples/`](examples/).
