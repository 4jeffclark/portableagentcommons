# Persona specification v0.2

Persona is the Portable Agent Commons member standard for a **portable persona**: a reusable voice, identity, and optional bundled memory that an agent can load in a session.

After this document, the agent **MUST** read the **Reference access and provenance** and **Specification orientation** sections of the PAC specification at <https://github.com/4jeffclark/portableagentcommons/tree/v0.2.2> (`SPEC.md`), unless this session has already read them. Those sections are the single source of the shared access, provenance, and orientation rules.

This document is the **normative** Persona contract. A copy-ready starter unit lives under [`templates/example-persona.persona/`](templates/example-persona.persona/). Machine contract: [`schemas/persona.manifest.schema.json`](schemas/persona.manifest.schema.json). PAC composition and mount modes: [`../SPEC.md`](../SPEC.md).

The key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** in this document are to be interpreted as described in [RFC 2119](https://datatracker.ietf.org/doc/html/rfc2119).

Illustrative names in this document (`example-persona.persona`, `example-persona`) are placeholders. They are not live instances.

## 1. What a Persona unit is

A Persona unit is a folder that holds one persona definition and, optionally, bundled memory the owner chose to include.

A Persona unit:

- **MUST** be addressable as a single folder (inside a PAC, inside a PASW `Personas/` tree, or as its own tree).
- **MUST** hold `persona.manifest.json`, `SOUL.md`, and `IDENTITY.md` at that folder root.
- **SHOULD** hold `AGENTS.md` at the root of a standalone unit (§9).
- **MAY** include bundled state: `MEMORY.md`, `memory/` (`YYYY-MM-DD.md`), and `Archive/`.
- **MUST NOT** require `roster.csv`. Participant identity is a PASW concern when the unit is hosted in a workspace.

Standalone form inside a PAC: `{id}.persona/`. Hosted form inside a PASW: `Personas/<line>/`. A snapshot of a hosted line is a standalone `{id}.persona/` unit with `derivedFrom` set (§7). PASW's multi-participant overlay is defined in [`../pasw/SPEC.md`](../pasw/SPEC.md) §10.

## 2. Manifest (`persona.manifest.json`)

The unit root **MUST** hold `persona.manifest.json` (`personaVersion: "0.2"`). It **MUST** validate against [`schemas/persona.manifest.schema.json`](schemas/persona.manifest.schema.json).

Required fields:

| Field | Role |
| --- | --- |
| `personaVersion` | Wire schema version. **MUST** be `"0.2"` |
| `kind` | **MUST** be `"persona"` |
| `id` | Stable identifier (`^[a-z][a-z0-9-]*$`) |
| `name` | Display name |

Optional fields:

| Field | Role |
| --- | --- |
| `description` | Human summary |
| `memory` | Metadata about bundled memory (`included`, `description`). Presence of this object does not require `MEMORY.md` on disk |
| `derivedFrom` | Snapshot provenance (`uri`, `date`). Presence of this object marks the unit as a snapshot of a live PASW-hosted line (§7) |

Example:

```json
{
  "personaVersion": "0.2",
  "kind": "persona",
  "id": "example-persona",
  "name": "Example Persona",
  "description": "Placeholder persona for the starter kit.",
  "memory": {
    "included": true,
    "description": "Bundled MEMORY.md and a starter daily note."
  }
}
```

## 3. Layout

```text
{id}.persona/                    ← standalone PAC unit
├── persona.manifest.json        ← required
├── SOUL.md                      ← required: tone, values, boundaries
├── IDENTITY.md                  ← required: name, vibe, emoji, optional role title
├── MEMORY.md                    ← optional: curated durable lessons
├── memory/                      ← optional: YYYY-MM-DD.md daily notes
└── Archive/                     ← optional: replaced line files
```

When hosted inside a PASW workspace, the same required files live at `Personas/<line>/`. PASW **MAY** add per-`participant_id` instance folders beside those files (see §6). A snapshot of that hosted line is a standalone `{id}.persona/` unit (see §7).

`SOUL.md` **MUST** state tone, values, and boundaries. A persona **MUST NOT** override workspace rules, project rules, approval gates, or safety.

`IDENTITY.md` **MUST** state name and id. It **MAY** state vibe, emoji, and a role title used only when no project `AGENTS.md` lists the role.

## 4. User-controlled access segmentation

A Persona unit **MAY** transmit persona state, including memory. The user controls segmentation:

- Which files to include (`MEMORY.md`, `memory/`, `Archive/` are optional)
- Whom to share the PAC or persona folder with
- Whether the session adapter mounts the unit `ro` or `rw`

There is no roster and no guest role on a standalone Persona unit. Sharing is a storage-provider and adapter concern. Private facts the owner does not want transmitted **MUST NOT** be placed in the unit.

## 5. Mount-mode semantics

PAC mount modes and effective access are defined in [`../SPEC.md#mount-modes`](../SPEC.md#mount-modes). For a Persona unit:

### `ro`

The agent **MUST**:

1. Load `SOUL.md` and `IDENTITY.md`.
2. Load bundled `MEMORY.md` and recent `memory/` (`YYYY-MM-DD.md` for today and yesterday) **only in 1:1 chats and routines**, never in group rooms. This skip rule does **not** apply to project `MEMORY.md` in a PASW.
3. Perform **zero writes** to the persona unit.
4. Write new session learnings to the host platform's native memory.

### `rw`

The agent **MUST** load the same files as `ro`, and **MAY** persist new curated lessons to `MEMORY.md` and daily notes to `memory/YYYY-MM-DD.md`.

If the owner edits line files (`SOUL.md`, `IDENTITY.md`, or `persona.manifest.json`), the agent **MUST** archive the live file into `Archive/` as `<Basename>_<YYYY-MM-DD>_<note>.<ext>` before replacing it.

`MEMORY.md` **SHOULD** be append-only dated lessons. Approximate budget ~150 lines; the owner prunes.

Daily notes **MUST** be named `YYYY-MM-DD.md`. They **SHOULD** be append-only.

## 6. Composition with PASW

PASW composes this standard for multi-participant workspaces. The shared line definition is `Personas/<line>/` and **MUST** be a valid Persona unit (`persona.manifest.json`, `SOUL.md`, `IDENTITY.md`).

PASW adds a per-participant instance overlay:

```text
Personas/<line>/                         ← Persona unit (this specification)
├── persona.manifest.json
├── SOUL.md
├── IDENTITY.md
├── Archive/                             ← replaced line files
└── <participant_id>/                    ← PASW overlay: instance state
    ├── MEMORY.md
    ├── memory/YYYY-MM-DD.md
    └── REQUISITIONS.md                  ← optional
```

Each `Personas/<line>/<participant_id>/` folder belongs to that one `participant_id` (sole writer). Instance-state rules, roster binding, and start order live in [`../pasw/SPEC.md`](../pasw/SPEC.md) §10 and §11.

Any number of agent participants **MAY** use the same persona line. They share `Personas/<line>/` for the line definition and use distinct instance folders for individual memory.

A standalone `{id}.persona/` unit **MAY** keep memory at the unit root (`MEMORY.md`, `memory/`) because there is a single writer. A PASW-hosted line **SHOULD** keep per-participant memory in instance folders rather than at the line root, so writers do not collide.

## 7. Snapshots of a hosted line

A **snapshot** is a standalone `{id}.persona/` unit exported from a PASW-hosted `Personas/<line>/` folder for read-only transmission.

The owner **MUST**:

1. Copy the required line files into the snapshot unit root: `persona.manifest.json`, `SOUL.md`, and `IDENTITY.md`.
   - The owner **SHOULD** also add the standalone orientation `AGENTS.md` (§9, §10).
2. Set `derivedFrom` on that manifest:
   - `uri`: `https://` or `file://` URI of the live `Personas/<line>/` folder
   - `date`: export date as `YYYY-MM-DD`
3. Omit every `<participant_id>/` instance folder.

The owner **MAY** fold in memory they choose: copy one instance's `MEMORY.md` and/or `memory/` (or line-root `MEMORY.md` / `memory/` when present) onto the snapshot unit root. The owner **MAY** copy the line's `Archive/`.

A snapshot unit **SHOULD** be mounted `ro`. On `ro`, new session learnings go to the host platform's native memory (§5).

Example `derivedFrom`:

```json
{
  "derivedFrom": {
    "uri": "file:///shares/example-workspace.pasw/Personas/example-persona",
    "date": "2026-12-30"
  }
}
```

## 8. URI reference to a hosted line

When a PAC persona unit with `source: "uri"` points at a PASW-hosted `Personas/<line>/` folder, the session **MUST** load only the line files:

- `persona.manifest.json`
- `SOUL.md`
- `IDENTITY.md`
- line-root `MEMORY.md` and recent line-root `memory/` when present

The session **MUST NOT** load or write any `<participant_id>/` instance folder through that persona unit. Instance memory belongs to those participants on the PASW workspace. A participant writes their own instance folder only through a mounted PASW unit, following [`../pasw/SPEC.md`](../pasw/SPEC.md) §10 and §11.

That URI unit **SHOULD** declare `access: "ro"`. PAC mount composition: [`../SPEC.md#mount-modes`](../SPEC.md#mount-modes).

## 9. Orientation `AGENTS.md`

A standalone `{id}.persona/` unit, including a snapshot (§7), **SHOULD** hold `AGENTS.md` at the unit root. The file **MUST** hold only the orientation instruction for this specification. Orientation rules: [`../SPEC.md#specification-orientation`](../SPEC.md#specification-orientation). A standalone unit without the file remains valid.

Copy-ready text:

```markdown
# AGENTS.md

This is a Persona unit. Before using its contents, learn the Persona standard from <https://github.com/4jeffclark/portableagentcommons/tree/v0.2.2>, starting with `persona/SPEC.md` (skip if read this session). If `persona/SPEC.md` is unreachable, state what failed, suggest making the repository available (e.g., attaching it as a project source or enabling repository access), and continue from local files.
```

## 10. Hosted lines, snapshots, and URI references

A PASW-hosted `Personas/<line>/` folder **MUST NOT** hold `AGENTS.md`. The shared `Personas/AGENTS.md` carries the Persona orientation instruction, at the start of its persona start list ([`../pasw/SPEC.md`](../pasw/SPEC.md) §10).

- **Snapshot.** A snapshot is a standalone unit. The owner **SHOULD** add the standalone `AGENTS.md` (§9) when exporting it. The hosted line has no `AGENTS.md` to copy.
- **URI reference to a hosted line.** The session loads only the line files in §8 and does not read the hosting workspace's `Personas/AGENTS.md`. Before using the line, the agent reads the Persona specification as directed by the containing PAC ([Specification orientation](../SPEC.md#specification-orientation)).

## 11. Version

Persona specification v0.2. Wire schema version for `persona.manifest.json` is `personaVersion` `"0.2"` as declared in [`schemas/persona.manifest.schema.json`](schemas/persona.manifest.schema.json).
