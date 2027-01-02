# Portable Agent Commons (PAC)

AI platforms trap project context, memory, personas, and
reusable workflows in proprietary silos. Switching tools,
or running several agents on one project, means repeating
setup or leaking private context.

PAC is a vendor-neutral, plain-file commons on storage the
collaborators already control: a cloud drive, git, or a
local folder. Humans and agents join the same files. Each
collaborator keeps their vendor, their subscription, and
their private work.

License: [Apache-2.0](LICENSE).
Normative contract: [`SPEC.md`](SPEC.md).

## Three unit formats

PAC keeps three formats strictly distinct. Say **package**,
never bundle.

| Format | What it is |
| --- | --- |
| **PAC** | A package. A pure index of workspaces, personas, and projects. Folder: `{name}.pac/` |
| **PASW** | A workspace. Shared files, personas, and projects. Folder: `{name}.pasw/` |
| **PABS** | A persona. One persona, one instance. Folder: `{name}.pabs/` |

Projects live inside a PASW workspace. A project is not a
fourth format.

A package holds only `manifest.json` and `AGENTS.md`. Every
persona and project keeps its own manifest at its own root,
with no pointer back to a package. A workspace has no
manifest.

One persona is one instance. A line of instances is a clone
of an archetype, with a single parent in `lineage`.

## How a session uses them

An adapter — a user-authored prompt or config, not runtime
code — names the workspace or package and the platform. The
agent reads this spec, then the unit in focus, then
workspace rules, then the platform adapter, then the
project and persona when those are in use.

Writes stay inside the workspace. Text files stay plain
files. `Archive/` sits at the workspace root only; it is
never loaded as context.

What a platform does with git repositories belongs in that
platform's adapter.

Persona `inputs` declare what must be bound at run time.
The binding mechanism is not yet designed. An unbound
optional input means the agent decides.

## Standards PAC uses

- [agents.md](https://agents.md/) (AAIF) for `AGENTS.md`
- [Agent Skills](https://agentskills.io/specification)
  for skills

Reserved persona filenames (`SOUL.md`, `IDENTITY.md`,
`USER.md`, `MEMORY.md`, `memory/`) originate in OpenClaw.
This spec defines what they mean here.

`format_version` is `"0.0-draft"` until the owner locks the
spec.

## Example

The filled example is the only example. Index:
[`examples/README.md`](examples/README.md). Locations are
relative, so the tree is self-contained.

```text
examples/
  MyPackage.pac/
  MyWorkspace.pasw/
  pac-manager.pabs/
  SKIPPED.md
```

`pac-manager.pabs` is PAC Manager: a persona that
stubs, clones, reindexes, and validates units. Its
`validate` skill is this repository's validator.

`MyWorkspace.pasw` holds two personas (Churchill
and PortfolioCoach) and four projects. Project
working files are omitted; see `examples/SKIPPED.md`.

## Getting started

- Read [`SPEC.md`](SPEC.md).
- Copy a unit from [`examples/`](examples/), or ask PAC
  Manager to stub one.
- Add one `AGENTS.<Platform>.md` at the workspace root for
  each platform you support.

## Validation

From the repository root:

```bash
python \
  examples/pac-manager.pabs/skills/\
validate/scripts/run.py examples
```

PAC Manager tests, from
`examples/pac-manager.pabs/assets/pac-lib`:

```bash
PYTHONPATH=. python -m unittest \
  discover -s tests -q
```

PortfolioCoach tests, from
`examples/MyWorkspace.pasw/Personas/`
`portfolio-coach.pabs/assets/pc-lib`:

```bash
python -m unittest discover -s tests -q
```

## Repository layout

| Path | What it is |
| --- | --- |
| [`SPEC.md`](SPEC.md) | Normative spec: Model, Session behavior, Artifact Specifications |
| [`examples/`](examples/) | The example package, workspace, and PAC Manager persona |
| [`docs/decisions/`](docs/decisions/) | Decision records |
| [`PROVENANCE.md`](PROVENANCE.md) | Source trees this repository was copied from |
| [`AGENTS.md`](AGENTS.md) | Contributor notes for agents working in this repo |
| [`LICENSE`](LICENSE) | Apache-2.0 |
