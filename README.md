# Portable Agent Commons (PAC)

AI platforms trap project context, memory, personas, and reusable workflows in proprietary silos. That lock-in hits a person switching tools or running several of their own agents on one project. It also hits a team whose members each bring agents on the platforms they already subscribe to. Shared work then means joining someone else's vendor, duplicating setup, re-explaining the project, or leaking private context into the room.

PAC is a vendor-neutral, plain-file commons on storage collaborators already control (cloud drive, git, or local filesystem):

- Any AI product, agent, or human can join the same project or team PAC
- Each collaborator keeps their vendor, subscription, and private PACs
- Shared governance lives in the files: workspace roster, ownership, and per-participant instance state
- Portable building blocks compose without lock-in or repetition

License: [Apache-2.0](LICENSE). Normative contract: [`SPEC.md`](SPEC.md).

## Overview

PAC is the namespace, discovery, and composition layer for portable agent standards. Member standards define workspace, persona, and pack contracts. Sessions compose those building blocks through user-authored adapters.

| Token | What it is |
| --- | --- |
| **PAC** | Namespace, discovery, and composition for portable agent standards; optional archive when instances travel together |
| **PASW** | Shared-workspace member standard ([`pasw/SPEC.md`](pasw/SPEC.md)). Live roots use `{id}.pasw/` |
| **PABS** | Behavior-pack member standard ([`pabs/README.md`](pabs/README.md)). Extension: `.pabs` |
| **Persona** | Persona member standard ([`persona/SPEC.md`](persona/SPEC.md)). Standalone roots use `{id}.persona/` |
| **Agent Skills** | Adopted third-party skill format ([agentskills.io](https://agentskills.io/specification)). Used by PABS `layer1-skills/` and PASW `Skills/<skill-name>/` |
| Adapter | User-authored prompt or configuration entry point that names this participant and the PACs to mount. Templates and examples: [`pasw/adapters/`](pasw/adapters/) |
| `pac.manifest.json` | Root index for a live PAC or PAC archive (`pacVersion: "0.2"`). Schema: [`SPEC.md#pac-manifest-pacmanifestjson`](SPEC.md#pac-manifest-pacmanifestjson) |
| `pasw.manifest.json` | PASW workspace index (`paswVersion: "0.2"`) |
| `persona.manifest.json` | Persona unit index (`personaVersion: "0.2"`) |
| `pack.pabs.json` | PABS pack index (`pabsVersion: "0.2"`) |
| `roster.csv` | PASW participant roster mapping `participant_id` values to human collaborators and their agents ([`pasw/SPEC.md`](pasw/SPEC.md)) |
| `AGENTS.md` | Root instructions of a unit. At a PAC root, a PABS pack root, and a standalone Persona unit it orients the agent to that unit's specification. At a PASW root it also holds workspace governance and the agent start order ([`SPEC.md#specification-orientation`](SPEC.md#specification-orientation), [`pasw/SPEC.md`](pasw/SPEC.md)) |
| `.pac.zip` / `.pac.gz` / `.pacx` | PAC archive files. Rules: [`SPEC.md#pac-archive-paczip--pacgz--pacx`](SPEC.md#pac-archive-paczip--pacgz--pacx) |
| `{id}.pasw/` | PASW instance folder |
| `{id}.persona/` | Standalone Persona instance folder |
| `{packId}.pabs/` | PABS pack instance |
| `repo` unit | Pointer-only git repository reference in `pac.manifest.json` (`https://` URL). The PAC never carries the clone. Rules: [`SPEC.md#git-repository-units`](SPEC.md#git-repository-units) |

Additional third-party standards slot in by reference from a member standard or an adapter.

## Personal and shared PACs

A session can mount more than one PAC. Typical composition:

- A **project or team PAC** shared among human collaborators. Each human is on that PAC's PASW workspace roster and may bring agents from the platforms they already use. The PASW Owner governs sharing, roster, and framework files. Each participant has instance state on that share.
- A **private PAC** for personas, private projects, or personal skills. Collaborators keep those on their own storage and mount them only in sessions that list them.

Settled content (private agent personas, a shared skills library) can live in one PAC and be mounted into a session without repeating it across workspaces. Collaborators keep their own vendors and subscriptions. Joining a project PAC adds that share to the session; private PACs stay unmounted unless the adapter lists them. A PASW workspace may exist only to host live persona lines and their participants' instance state (`Projects/` empty).

A PAC travels as an archive, a downloadable folder, or a remote URL, then becomes live when an agent mounts it in place or installs a read-only copy. Each mount is `ro` (read-only) or `rw` (read-write). Effective access is the stricter of the session mount mode, the unit's declared `access`, and the member standard's own rule. A PABS pack stays read-only during execution even inside a writable PAC. A PASW workspace may be `ro` or `rw`. A Persona unit on `ro` is loaded but not written; new session learnings go to the host platform's native memory. On `rw`, updates persist back to the persona unit. A PAC persona unit that points at a PASW-hosted `Personas/<line>/` folder (`source: "uri"`) loads the line files only. A snapshot of a hosted line is a standalone `{id}.persona/` unit with `derivedFrom` provenance, normally mounted `ro`. A git repository unit is a pointer to an `https://` URL; declared `access` is a ceiling (`ro`: clone and read; `rw`: may commit and push). Missing repo access blocks only work that needs that repository. Agents list repo units at join and clone only what the user confirms.

You can mount a PABS pack PAC from Git on its own and return outputs in the platform's native channel, or mount it beside a personal or team PASW workspace when you need durable shared files. A PASW workspace can install a pack under `Skills/<packId>.pabs/` or compose the same pack as a sibling read-only unit in the PAC.

Normative Multi-PAC rules, including mount modes: [`SPEC.md#multi-pac-session-rules`](SPEC.md#multi-pac-session-rules). Session adapter: [`SPEC.md#session-adapter`](SPEC.md#session-adapter).

## How instances travel

Persona units, PABS packs, and PASW workspaces may travel alone, or together in a PAC archive (`.pac.zip`, `.pac.gz`, or `.pacx`). Each of them can carry a root `AGENTS.md` that tells an agent which specification to read before using the contents, so the instance explains itself even when no adapter says so. Inside a PASW, the shared `Personas/AGENTS.md` does this for hosted persona lines. Rules: [`SPEC.md#specification-orientation`](SPEC.md#specification-orientation). Archive rules: [`SPEC.md#pac-archive-paczip--pacgz--pacx`](SPEC.md#pac-archive-paczip--pacgz--pacx). Unpacked example: [`examples/example-archive/`](examples/example-archive/).

## Getting started

- **PASW workspace:** copy [`pasw/templates/`](pasw/templates/) and follow [`pasw/README.md`](pasw/README.md).
- **Persona unit:** copy [`persona/templates/`](persona/templates/) and follow [`persona/README.md`](persona/README.md).
- **PABS pack:** start at [`pabs/README.md`](pabs/README.md).

## Read by role

| You are | Start here |
| --- | --- |
| Owner creating a shared workspace | Copy [`pasw/templates/`](pasw/templates/), then follow [`pasw/README.md`](pasw/README.md) |
| Owner creating a portable persona | Copy [`persona/templates/`](persona/templates/), then follow [`persona/README.md`](persona/README.md) |
| Collaborator joining a shared workspace | Get storage access, confirm your `participant_id` on `roster.csv`, then follow root `AGENTS.md`. Keep private PACs unmounted unless your adapter lists them |
| Agent joining a PAC | Open the storage root, rescan `pac.manifest.json`, follow each declared unit's member-standard start order, and list `repo` units for the user to confirm before any clone |
| Pack author | [`pabs/README.md`](pabs/README.md), then [`pabs/standard/pabs-authoring.md`](pabs/standard/pabs-authoring.md) |
| Pack runner | [`pabs/standard/pabs-execution.md`](pabs/standard/pabs-execution.md), then a published pack under [`examples/`](examples/) |
| Running a pack inside a PASW | [`examples/hello-world-in-pasw/README.md`](examples/hello-world-in-pasw/README.md) |

## Repository layout

| Path | What it is |
| --- | --- |
| [`persona/`](persona/) | Persona member standard (specification, schema, validator, starter template) |
| [`pasw/`](pasw/) | PASW specification, starter kit, schemas, and adapter templates/examples |
| [`pasw/adapters/`](pasw/adapters/) | Adapter templates and examples (user-authored prompt/configuration entry points) |
| [`pabs/`](pabs/) | PABS member standard (authoring/execution, schemas, validator) |
| [`examples/hello-world/`](examples/hello-world/) | Minimal published PABS pack |
| [`examples/portfolio-coach/`](examples/portfolio-coach/) | PortfolioCoach published PABS pack |
| [`examples/example-workspace/`](examples/example-workspace/) | Filled PASW workspace example |
| [`examples/hello-world-in-pasw/`](examples/hello-world-in-pasw/) | Walkthrough: run Hello World inside a PASW project |
| [`examples/example-archive/`](examples/example-archive/) | Unpacked PAC with Persona, PASW, and PABS units |
| [`SPEC.md`](SPEC.md) | PAC specification: architecture, session rules, and named artifacts |
| [`schemas/pac.manifest.schema.json`](schemas/pac.manifest.schema.json) | PAC manifest wire schema (`pacVersion: "0.2"`) |
| [`scripts/validate-pac.py`](scripts/validate-pac.py) | PAC manifest validator (dispatches to member-standard validators) |
| [`AGENTS.md`](AGENTS.md) | Contributor notes for agents working in this repo |

## Versions

| Label | What it is |
| --- | --- |
| `pacVersion: "0.2"` | Wire schema for `pac.manifest.json` |
| PASW spec v0.2 | Normative workspace contract in [`pasw/SPEC.md`](pasw/SPEC.md); wire schema `paswVersion: "0.2"` |
| Persona spec v0.2 | Normative persona contract in [`persona/SPEC.md`](persona/SPEC.md); wire schema `personaVersion: "0.2"` |
| `pabsVersion: "0.2"` | Wire schema for `pack.pabs.json` and `<id>.pabs.json` |
| PABS authoring v0.2 | Document revision of [`pabs/standard/pabs-authoring.md`](pabs/standard/pabs-authoring.md) |
| PABS execution v0.3 | Document revision of [`pabs/standard/pabs-execution.md`](pabs/standard/pabs-execution.md) |
| PABS pre-run checklist v0.3 | Document revision of [`pabs/standard/pre-run-checklist.md`](pabs/standard/pre-run-checklist.md) |
| PABS post-run checklist v0.4 | Document revision of [`pabs/standard/post-run-checklist.md`](pabs/standard/post-run-checklist.md) |
| Pack `version` | Semver of one pack instance |

Canonical published sources (GitHub raw paths until a dedicated site exists):

- Repository: `https://github.com/4jeffclark/portableagentcommons`
- PAC manifest schema: `https://raw.githubusercontent.com/4jeffclark/portableagentcommons/main/schemas/pac.manifest.schema.json`
- Persona manifest schema: `https://raw.githubusercontent.com/4jeffclark/portableagentcommons/main/persona/schemas/persona.manifest.schema.json`
- PASW workspace schema: `https://raw.githubusercontent.com/4jeffclark/portableagentcommons/main/pasw/schemas/pasw.manifest.schema.json`
- PASW project schema: `https://raw.githubusercontent.com/4jeffclark/portableagentcommons/main/pasw/schemas/project.schema.json`
- PABS pack schema: `https://raw.githubusercontent.com/4jeffclark/portableagentcommons/main/pabs/standard/pack.manifest.schema.json`
- PABS playbook schema: `https://raw.githubusercontent.com/4jeffclark/portableagentcommons/main/pabs/standard/playbook.manifest.schema.json`
- PABS authoring: `https://raw.githubusercontent.com/4jeffclark/portableagentcommons/main/pabs/standard/pabs-authoring.md`
- PABS execution: `https://raw.githubusercontent.com/4jeffclark/portableagentcommons/main/pabs/standard/pabs-execution.md`

Schema `$id` values may still use `https://portableagentcommons.org/schema/...` as identifiers. Fetch the GitHub raw paths above.
