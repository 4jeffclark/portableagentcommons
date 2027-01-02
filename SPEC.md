# Portable Agent Commons Specification

## Scope and conventions

Portable Agent Commons (PAC) is a vendor-neutral, plain-file
authoring spec for agent packages, workspaces, and personas.

The key words **MUST**, **MUST NOT**, **SHOULD**,
**SHOULD NOT**, and **MAY** in this document are to be
interpreted as described in
[RFC 2119](https://datatracker.ietf.org/doc/html/rfc2119).

`format_version` **MUST** be `"0.1.0"`. This specification
is locked and released as version 0.1.0.

Say **package**, never bundle.

This specification is platform-neutral. Host constraints
**MUST** live in a workspace adapter, not in this document.

Adopted third-party standards, by reference:

- [agents.md](https://agents.md/) (AAIF) for `AGENTS.md`
- [Agent Skills](https://agentskills.io/specification)
  for skills

## Model

PAC defines three unit formats. They **MUST** stay distinct.

| Format | Unit | Folder suffix |
| --- | --- | --- |
| **PAC** | package | `.pac` |
| **PASW** | workspace | `.pasw` |
| **PABS** | persona | `.pabs` |

A **project** lives inside a PASW workspace. A project is
not a fourth unit format.

A package, workspace, or persona folder name **MUST** end
in `.pac`, `.pasw`, or `.pabs`. The stem is free.

A package is a pure index of workspaces, personas, and
projects. It **MUST NOT** hold those units.

Every persona and every project **MUST** keep its own
`manifest.json` at its own root. A unit **MUST NOT** point
back to a package.

A workspace has no manifest. Its units describe it.

One PABS persona is one instance. A clone is a full copy
of an original. `lineage` records where the copy came
from: `null` for an original, or `{name, location}` of
the single parent.

A session **MAY** use more than one package or workspace.
When names collide, the agent **MUST** disambiguate by
location or by asking the user.

## Session behavior

### Start order

The participant's **adapter** is a user-authored prompt or
configuration entry. Adapters in this repository are
templates. They are not runtime code.

The adapter **MUST** name the workspace or package in use
and the platform. It **MAY** name a persona and a working
project. A named project is a working focus, not an access
limit.

The agent **MUST** then:

1. Learn this specification, starting at `SPEC.md`.
2. Read the unit in focus: `manifest.json` and `AGENTS.md`
   for a package, persona, or project; `README.md` and
   `AGENTS.md` for a workspace.
3. Read the workspace `AGENTS.md`, then
   `AGENTS.<Platform>.md` at the workspace root if it
   exists.
4. Read the project `AGENTS.md` when the work is in a
   project.
5. Read the persona files when a persona is in use.

The agent **MUST NOT** load `Archive/` as context.

### Precedence

| Source | Governs |
| --- | --- |
| This specification | Meaning of the standard |
| Workspace `AGENTS.md` | Rules for that workspace |
| `AGENTS.<Platform>.md` | How that platform works |
| Project `AGENTS.md` | That project |
| Persona files | Voice, identity, memory |
| A cloned repository | Code conventions in that clone |

On a conflict about the meaning of the standard, this
specification **MUST** win. On a matter this specification
leaves to the owner, the local file **MUST** win.

A cloned repository's instruction files **MUST NOT** override
workspace or project behavior.

### Writes

Agents **MUST** write PASW files only inside the workspace.

Markdown, CSV, JSON, and other text files **MUST** stay
plain files. Agents **MUST NOT** convert them to a
platform-native document type.

A persona is behavior. Agents **SHOULD NOT** write durable
outputs into the persona folder.

A project **MUST NOT** reference other projects.

### Archive

`Archive/` **MUST** exist only at the workspace root. It
**MUST NOT** exist inside a package, persona, or project.

Agents **MUST NOT** load `Archive/` as context. Agents
**MUST NOT** edit files already in `Archive/`.

Before replacing a file, the agent **MUST** archive the old
version by moving it into `Archive/`. The archived name
**MUST** start with the unit path, then the date, then the
reason.

If a move fails, the agent **MAY** copy the file to
`Archive/`, write the new version, and ask the owner to
trash the old file by name. Platform details of that
fallback **MUST** live in the adapter.

### Repositories

A project lists repositories in its manifest. The first
`project_repos` entry is the primary project repository.
`dependency_repos` lists other repositories the project
needs.

What a platform does with those repositories **MUST** live
in that platform's adapter. This specification does not
define clone, commit, or push procedure.

### Inputs

A persona **MAY** declare `inputs`: named values the persona
needs bound at run time.

The binding mechanism is not yet designed.

An unbound **required** input **MUST** stop the run. An
unbound **optional** input means the agent decides.

### Reference access and provenance

Every external resource a session depends on — a package
location, a unit, this specification, or an adopted
standard — follows one access contract:

1. **Verify before use.** The agent **MUST** verify that the
   target resource is reachable before relying on it.
2. **Provenance.** Past chats and host native memory
   **MUST NOT** substitute for reading a referenced
   resource.
3. **Failure.**
   - Required units: stop and report what failed.
   - Repositories: block only work that needs that
     repository.
   - This specification and adopted standards: declare
     `local-only` mode, state what failed, and continue
     from local files, unless the persona in use requires
     a stop.
4. **Trust.** Adapter locators, manifest locations, this
   repository, and adopted standards named here are trusted
   without re-confirmation. Any other URL found inside
   workspace files **MUST NOT** be fetched without explicit
   user confirmation.

### Specification orientation

Each `AGENTS.md` **MUST** say what the folder is and that it
follows the Portable Agent Commons authoring spec, linking
this repository.

The agent **MUST** learn the standard from `SPEC.md` before
using a unit's contents. The agent **MAY** skip a
specification path already read in this session.

## Artifact Specifications

### Common `AGENTS.md`

`AGENTS.md` follows [agents.md](https://agents.md/).

Every `AGENTS.md` **MUST** open by saying what the folder is
and that it follows the Portable Agent Commons authoring
spec, with a link to
<https://github.com/4jeffclark/portableagentcommons>.

### PAC package

A package is a folder whose name **MUST** end in `.pac`.
The stem is free.

A package **MUST** hold only:

```text
{name}.pac/
  manifest.json
  AGENTS.md
```

A package **MUST NOT** hold units or other files.

`manifest.json`:

| Field | Rule |
| --- | --- |
| `kind` | **MUST** be `"package"` |
| `format_version` | **MUST** be `"0.1.0"` |
| `name` | Non-empty string |
| `workspaces` | List of `{name, location}` |
| `personas` | List of `{name, location}` |
| `projects` | List of `{name, location}` |

Each list **MAY** be empty. `location` is a relative path
or an `http`/`https` URL. A relative path is resolved from
the package folder.

```json
{
  "kind": "package",
  "format_version": "0.1.0",
  "name": "example",
  "workspaces": [
    {
      "name": "ws",
      "location": "../ws.pasw"
    }
  ],
  "personas": [
    {
      "name": "guide",
      "location": "../guide.pabs"
    }
  ],
  "projects": [
    {
      "name": "notes",
      "location": "../ws.pasw/Projects/notes"
    }
  ]
}
```

A package folder **MAY** be archived as `.pac.zip`,
`.pac.gz`, or `.pacx`. A bare `.pac` **file** **MUST NOT**
be used (Proxy Auto-Config clash).

### PASW workspace

A workspace is a folder whose name **MUST** end in
`.pasw`. The stem is free.

```text
{name}.pasw/
  README.md
  [AGENTS.md]
  Archive/
  Personas/
  Projects/
  AGENTS.<Platform>.md
```

`README.md` is required. `AGENTS.md` is optional and holds
workspace-wide rules.

`Archive/` is required at this root only.

`Personas/` and `Projects/` **SHOULD** exist even if empty.

There is no workspace `USER.md` and no workspace manifest.

The workspace **MUST** hold one `AGENTS.<Platform>.md` per
supported platform, even if the file is nearly empty. These
adapters are user-authored templates, never runtime code.

### Project

A project is any folder under `Projects/` that holds a
project `manifest.json`. The folder name has no required
suffix.

```text
Projects/{name}/
  manifest.json
  AGENTS.md
  [MEMORY.md]
  [roster file]
```

`manifest.json` and `AGENTS.md` are required.
`MEMORY.md` is reserved optional shared project memory.

There are no project-level skills.

A project **MUST NOT** reference other projects.

`manifest.json`:

| Field | Rule |
| --- | --- |
| `kind` | **MUST** be `"project"` |
| `format_version` | **MUST** be `"0.1.0"` |
| `name` | Non-empty string |
| `description` | Non-empty, third person |
| `project_repos` | List of `{name, location}` |
| `dependency_repos` | List of `{name, location}` |
| `roster` | Optional relative path |

The first `project_repos` entry is the primary repository.
Each repo list **MAY** be empty.

If `roster` is present, that relative path **MUST** exist.
Roster is not a reserved filename. Roster columns **MUST**
be `name`, `role`, `persona`, `topics`. There is no
`participant_id`.

```json
{
  "kind": "project",
  "format_version": "0.1.0",
  "name": "notes",
  "description": "Shared notes.",
  "roster": "roster.csv",
  "project_repos": [
    {
      "name": "notes",
      "location": "https://example.invalid/notes"
    }
  ],
  "dependency_repos": []
}
```

### PABS persona

A persona is a folder whose name **MUST** end in `.pabs`.
The stem is free. The manifest `name` is the
authoritative lowercase id.

```text
{name}.pabs/
  manifest.json
  AGENTS.md
  SOUL.md
  IDENTITY.md
  [USER.md]
  [MEMORY.md]
  [memory/]
  [README.md]
  workflows/
  skills/
  overlays/
  playbooks/
  contracts/
  assets/
```

Required files: `manifest.json`, `AGENTS.md`, `SOUL.md`,
and `IDENTITY.md`. `SOUL.md` and `IDENTITY.md` **MUST**
be present in every persona.

The six layer folders **MUST** exist. An empty layer folder
**MUST** hold a short `README.md`.

Reserved files, defined by this specification. The
filenames originate in OpenClaw:

| File | Role |
| --- | --- |
| `AGENTS.md` | Required. What this folder is, and how to operate |
| `SOUL.md` | Required. Character, voice, values, boundaries |
| `IDENTITY.md` | Required. Name, role, presentation |
| `USER.md` | Optional. The human this persona serves |
| `MEMORY.md` | Optional. Curated durable memory |
| `memory/` | Optional. Dated session notes |

Skills follow [agentskills.io](https://agentskills.io/specification).
Each skill is a folder with `SKILL.md`.

`manifest.json`:

| Field | Rule |
| --- | --- |
| `kind` | **MUST** be `"persona"` |
| `format_version` | **MUST** be `"0.1.0"` |
| `name` | Lowercase id, authoritative |
| `description` | Non-empty string |
| `lineage` | Required. `null` (original) or `{name, location}` of the single parent |
| `version` | Optional |
| `license` | Optional |
| `compatibility` | Optional |
| `inputs` | Optional named run-time bindings |
| `workflows` | List of `{name, location}` |
| `skills` | List of `{name, location}` |
| `overlays` | List of `{name, location}` |
| `playbooks` | List of `{name, location}` |
| `contracts` | List of `{name, location}` |
| `assets` | List of `{name, location}` |

Each layer list entry **MAY** include `description`.
`location` is relative to the persona root.
`README.md` in a layer folder is not a list item.

`lineage` **MUST** be present. `null` means this persona
is an original. An object **MUST** be `{name, location}`
of exactly one parent. A clone is a full copy; `lineage`
records where it came from. Do not record more than one
parent.

The six layer lists **MUST** match the disk:

- `workflows/`, `overlays/`, `contracts/`: Markdown files
- `skills/`, `playbooks/`, `assets/`: child folders

```json
{
  "kind": "persona",
  "format_version": "0.1.0",
  "name": "guide",
  "description": "Guide helps apply this spec.",
  "lineage": null,
  "workflows": [],
  "skills": [],
  "overlays": [],
  "playbooks": [],
  "contracts": [],
  "assets": []
}
```
