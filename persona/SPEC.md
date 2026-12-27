# Persona specification v0.2

Persona is the Portable Agent Commons member standard for a **portable persona**: a reusable voice, identity, and optional bundled memory that an agent can load in a session.

This document is the **normative** Persona contract. A copy-ready starter unit lives under [`templates/example-persona.persona/`](templates/example-persona.persona/). Machine contract: [`schemas/persona.manifest.schema.json`](schemas/persona.manifest.schema.json). PAC composition and mount modes: [`../SPEC.md`](../SPEC.md).

The key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** in this document are to be interpreted as described in [RFC 2119](https://datatracker.ietf.org/doc/html/rfc2119).

Illustrative names in this document (`example-persona.persona`, `example-persona`) are placeholders. They are not live instances.

## 1. What a Persona unit is

A Persona unit is a folder that holds one persona definition and, optionally, bundled memory the owner chose to include.

A Persona unit:

- **MUST** be addressable as a single folder (inside a PAC, inside a PASW `Personas/` tree, or as its own tree).
- **MUST** hold `persona.manifest.json`, `SOUL.md`, and `IDENTITY.md` at that folder root.
- **MAY** include bundled state: `MEMORY.md`, `memory/` (`YYYY-MM-DD.md`), and `Archive/`.
- **MUST NOT** require `roster.csv`. Participant identity is a PASW concern when the unit is hosted in a workspace.

Standalone form inside a PAC: `{id}.persona/`. Hosted form inside a PASW: `Personas/<line>/`. PASW's multi-participant overlay is defined in [`../pasw/SPEC.md`](../pasw/SPEC.md) §10.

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

When hosted inside a PASW workspace, the same required files live at `Personas/<line>/`. PASW **MAY** add per-`participant_id` instance folders beside those files (see §6).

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

## 7. Version

Persona specification v0.2. Wire schema version for `persona.manifest.json` is `personaVersion` `"0.2"` as declared in [`schemas/persona.manifest.schema.json`](schemas/persona.manifest.schema.json).
