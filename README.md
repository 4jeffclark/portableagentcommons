# Portable Agent Commons (PAC)

Open-standards umbrella for **portable agent behavior packs** and **shared workspaces**.

| | |
| --- | --- |
| Umbrella | **PAC** — Portable Agent Commons |
| License | [Apache-2.0](LICENSE) |

PAC defines two subspecs. Subspec names are four letters starting with **PA**, never `PAC*`.

| Subspec | Expansion | Extension | Role |
| --- | --- | --- | --- |
| **PABS** | Portable Agent Behaviors Stack | `.pabs` | Portable behavior packs (workflows, skills, overlays, playbooks, contracts) |
| **PASW** | Portable Agent Shared Workspace | `.pasw` | Shared workspace for hosted agents, private agents, and humans |

## Naming map

| Token | What it is |
| --- | --- |
| **PAC** | Umbrella name for the standards, and the archive bundle that can carry instances together |
| **PASW** | The shared-workspace contract. Spec: [`pasw/SPEC.md`](pasw/SPEC.md) |
| **PABS** | The behavior-pack contract. Spec: [`pabs/standard/`](pabs/standard/) |
| `*.pac` folder | Conventional **storage-root display name** for a live PASW workspace (for example `example-workspace.pac`). A folder, not an archive file |
| `{id}.pasw/` | Packed PASW instance folder inside a PAC archive |
| `{packId}.pabs/` | PABS pack instance |
| `.pac.zip` / `.pac.gz` / `.pacx` | PAC archive files. Do **not** use a bare `.pac` file extension (Proxy Auto-Config clash) |

Root [`SPEC.md`](SPEC.md) is the **archive** specification only. The workspace contract is [`pasw/SPEC.md`](pasw/SPEC.md).

## Read by role

| You are | Start here |
| --- | --- |
| Owner creating a PAC | Copy [`pasw/templates/`](pasw/templates/), then follow [`pasw/README.md`](pasw/README.md) |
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

Archive layout: [`SPEC.md`](SPEC.md). Unpacked archive example: [`examples/example-archive/`](examples/example-archive/).

## Layout

| Path | What it is |
| --- | --- |
| [`pabs/`](pabs/) | PABS standards workbench (authoring/execution standard, schemas, validator) |
| [`pasw/`](pasw/) | PASW specification, starter kit, schemas, and informative adapters |
| [`examples/hello-world/`](examples/hello-world/) | Minimal published PABS pack |
| [`examples/portfolio-coach/`](examples/portfolio-coach/) | PortfolioCoach published PABS pack |
| [`examples/example-workspace/`](examples/example-workspace/) | Filled PASW workspace example |
| [`examples/hello-world-in-pasw/`](examples/hello-world-in-pasw/) | Walkthrough: run Hello World inside a PASW project |
| [`examples/example-archive/`](examples/example-archive/) | Unpacked PAC archive example |
| [`SPEC.md`](SPEC.md) | PAC archive / container |
| [`AGENTS.md`](AGENTS.md) | Contributor notes for agents working in this repo |

## Versions

| Label | What it is |
| --- | --- |
| PASW spec v0.1 | Normative workspace contract in [`pasw/SPEC.md`](pasw/SPEC.md) |
| `pacVersion: "0.1"` | Wire schema for `pac.manifest.yaml` and `project.yaml` |
| `pabsVersion: "0.1"` | Wire schema for `pack.pabs.yaml` and `<id>.pabs.yaml` |
| PABS authoring / execution v0.2 | Document revisions of those two standard files |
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

1. Set `pac.manifest.yaml` `root.folderName` to the storage-root display name. Set `projects.root` if the projects folder is not `Projects/`.
2. Fill `roster.csv` (owner + agent participants). Look up identities by `participant_id`, never by hardcoded accounts.
3. Copy `AGENTS.platform.template.md` and `Setup/SETUP.platform.template.md` for each product that will join, or keep the starter `AGENTS.GrokBuild.md` / `AGENTS.example-bot.md` files and rename them.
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
