# Portable Agent Commons (PAC) Specification

## Scope and conventions

Portable Agent Commons (PAC) is the namespace, discovery, and composition contract for portable agent building blocks. It specifies first-party member standards, adopted third-party standards composed by reference, Multi-PAC composition, and optional archive packaging.

The key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** in this document are to be interpreted as described in [RFC 2119](https://datatracker.ietf.org/doc/html/rfc2119).

The active wire schema is `pacVersion: "0.2"`. The on-disk PAC index is `pac.manifest.json`. Field schema: [`schemas/pac.manifest.schema.json`](schemas/pac.manifest.schema.json).

## Architecture and lifecycle

### First-party member standards

| Standard | Contract | Role |
| --- | --- | --- |
| **PASW** | [`pasw/SPEC.md`](pasw/SPEC.md) | Shared workspaces used by hosted agents, private agents, and humans |
| **PABS** | [`pabs/standard/`](pabs/standard/) | Portable behavior packs (workflows, skills, overlays, playbooks, contracts) |
| **Persona** | [`persona/SPEC.md`](persona/SPEC.md) | Portable persona definition and optional bundled memory |

### Adopted third-party standards

PAC composes external contracts **by reference**. It **MUST NOT** fork, duplicate, or re-host those contracts.

Current adopted third-party standard: [Agent Skills](https://agentskills.io/specification). PABS `layer1-skills/` and PASW `Skills/<skill-name>/` use that specification as the skill format.

Additional third-party standards slot in by **reference** from a member standard or an adapter. A PAC unit **MAY** declare a `standard` string other than `persona`, `pasw`, or `pabs`. First-party units **MUST** follow the shapes defined by their own specifications.

### Transmission and live session

A PAC's **transmission form** is how it travels: a PAC archive (`.pac.zip`, `.pac.gz`, or `.pacx`), a downloadable folder, or a remote repository or URL.

A PAC's **live session form** is how an agent uses it in a session: mounted in place as `ro` or `rw`, or materialized (installed) read-only into the agent's local workspace.

A PAC is a transmission and composition bundle. Internal folder layout inside a PAC is **arbitrary**. `pac.manifest.json` (`units[].path` / `uri`) is the sole index of declared units.

Unit delivery form — literal bundled copy (`source: "inline"`) versus pointer to join an already-live unit (`source: "uri"`) — is orthogonal to `ro`/`rw` access mode.

A PAC **MUST NOT** auto-mutate co-packaged units on mount. Sibling units **MUST** compose at session level by default. Permanently installing a sibling unit into a co-packaged PASW **MUST** occur only when the user explicitly requests it. PASW join and unpack behavior is defined in [`pasw/SPEC.md`](pasw/SPEC.md) §1.1.

### Composable building blocks

Each PAC declares whichever standard units it holds in `pac.manifest.json` `units`. Those units **MAY** include Persona units, PASW workspace units, PABS packs, adopted third-party units, or any combination. A valid PAC **MUST** declare at least one member-standard unit (inline or referenced).

## Multi-PAC session rules

A session **MAY** mount more than one PAC. Each mounted PAC is a complete, independent PAC instance. A mounted PAC **MAY** be owned by the session's user, by another person, or by a team. It **MAY** expose Persona units, PASW workspace units, PABS packs, or any combination of standard units.

### Mount modes

Each mounted PAC locator **MUST** carry a mount mode: `ro` (read-only) or `rw` (read-write).

Each declared unit carries `access`: `ro` or `rw`. Effective access is the stricter of:

1. The session mount mode for the containing PAC
2. The unit's declared `access`
3. The member standard's own rule

Member-standard access rules:

| Unit | Allowed mount | Rule |
| --- | --- | --- |
| **PABS pack** | Always `ro` during execution | A PABS unit **MUST** declare `access: "ro"`. Execution **MUST NOT** write the pack, including when the containing PAC is mounted `rw`. |
| **PASW workspace** | `ro` or `rw` | `rw` permits writes that the PASW specification allows. `ro` permits reads only. |
| **Persona** | `ro` or `rw` | `ro`: load `SOUL.md`, `IDENTITY.md`, and any bundled `MEMORY.md` / recent `memory/` (respecting 1:1-only / no-group-room memory rules); perform zero writes to the persona unit; write new session learnings to the host platform's native memory. `rw`: load the same files and persist new curated lessons and daily notes back to `MEMORY.md` / `memory/` (archive-before-replace on line files if the owner edits them). |

A PAC materialized into an agent's local workspace **MUST** be treated as `ro`.

### Mount and materialization validation

Before executing work, the agent **MUST** verify reachability and required `ro`/`rw` access for every mounted PAC locator and referenced unit. If a required mount or reference is unreachable or lacks the declared mode, the agent **MUST** fail closed and report the locator and missing access mode.

### Symbol union and collisions

An agent that mounts multiple PACs in a session works with the **union** (superset) of all symbols those PACs expose.

When multiple mounted PACs expose the same symbol name (project, persona line, or skill), the agent **MUST** disambiguate explicitly by PAC locator or name, or by asking the user.

### Scope-based precedence

| Scope | Governs |
| --- | --- |
| Each PAC's root governance rules | Writes, archiving, and access inside that PAC's own folder |
| The working PAC | Project rules and project memory |
| The persona PAC | Persona voice and private agent memory |

The **working PAC** is the mounted PAC that holds the project in focus. The **persona PAC** is the mounted PAC that holds the persona unit in use. Member standards define the concrete governance files. For PASW, that file is root `AGENTS.md` ([`pasw/SPEC.md`](pasw/SPEC.md)).

### Sovereignty and privacy

Only explicitly mounted PACs are in scope for a session. A session **MAY** mount a PAC owned by another person or team. Sovereignty remains strict against unmounted PACs. Private-scoped project data stays inside its project; it **MUST NOT** leak into shared persona memory. Member standards define the concrete schema fields. For PASW, that field is `sensitivity: private` ([`pasw/SPEC.md`](pasw/SPEC.md)).

A Persona unit **MAY** transmit persona state including memory. The user controls segmentation by choosing which files to include in the unit and whom they share the PAC with.

### Output binding

When a session mounts no `rw` PASW workspace, the PAC provides no shared file-level datastore. The agent **MAY** write outputs locally and deliver them through the platform's native channel.

## Artifact Specifications

### Session Adapter

The participant's **adapter** is a user-authored prompt or configuration entry point. Adapters in this repository are templates and examples; they are not runtime code. An adapter **MUST** supply:

| Input | Required | Role |
| --- | --- | --- |
| Mounted PAC locators | Yes | Storage roots or equivalent locators for every PAC this session mounts |
| Mount mode | Yes, per locator | `ro` or `rw` for that PAC |
| `participant_id` | Yes, on each mounted PAC that uses a roster | This participant's identity on that workspace |
| Persona line | When that participant uses a persona | Selects the persona line in use |
| Working project | No | Usual project as working focus |

The agent **MUST** resolve each mounted PAC from those locators, then follow that PAC's member-standard start order. A named working project **MUST NOT** be treated as an access limit.

Standard URIs (`https://`, `file://`, and relative paths for inline units beside `pac.manifest.json`) **SHOULD** be used wherever the storage backend supports them. An adapter **MAY** use a backend-native logical path when a platform connector requires one.

Composition of PACs **MUST** happen only at this adapter. Every PAC remains independent. A PAC **MUST NOT** reference or depend on another PAC. A PASW workspace **MUST NOT** reference or depend on another PASW workspace. Shared or public PACs **MUST NOT** reveal private PAC names or paths.

### PAC Manifest (`pac.manifest.json`)

The root index filename is `pac.manifest.json` (`pacVersion: "0.2"`). Field schema: [`schemas/pac.manifest.schema.json`](schemas/pac.manifest.schema.json).

| Field | Role |
| --- | --- |
| `pacVersion` | Wire schema version. **MUST** be `"0.2"` |
| `kind` | `"pac"` for a live or unzipped PAC. `"archive"` for a packed archive index |
| `name` | Display name |
| `units` | Non-empty array of declared member-standard units |

Each unit **MUST** declare:

| Field | Role |
| --- | --- |
| `standard` | `"persona"`, `"pasw"`, `"pabs"`, or another string for an adopted or third-party standard |
| `id` | Unit identifier |
| `source` | `"inline"` or `"uri"` |
| `access` | `"ro"` or `"rw"` |

When `source` is `"inline"`, the unit **MUST** include `path`: a relative folder path inside the PAC (for example `"example-persona.persona"`, `"example-workspace.pasw"`, `"hello-world.pabs"`). When `source` is `"uri"`, the unit **MUST** include `uri` as an `https://` or `file://` URI, and **MAY** include `ref` and `packPath`. `source` (delivery form) and `access` (mount mode) are independent. Folder names inside the PAC are otherwise unconstrained; `units[].path` / `uri` is the sole index.

A PAC manifest **MAY** declare read-only external units (such as PABS packs) by URI reference rather than bundling them inline. Refresh semantics defer to the member standard (such as PABS pre-run refresh) unless the manifest pins a `ref`.

Live/unzipped example:

```json
{
  "pacVersion": "0.2",
  "kind": "pac",
  "name": "Example PAC",
  "units": [
    {
      "standard": "persona",
      "id": "example-persona",
      "source": "inline",
      "path": "example-persona.persona",
      "access": "rw"
    },
    {
      "standard": "pasw",
      "id": "example-workspace",
      "source": "inline",
      "path": "example-workspace.pasw",
      "access": "rw"
    },
    {
      "standard": "pabs",
      "id": "hello-world",
      "source": "inline",
      "path": "hello-world.pabs",
      "access": "ro"
    }
  ]
}
```

Unpacked example: [`examples/example-archive/`](examples/example-archive/).

### Member-standard units

A PAC declares member-standard units in `pac.manifest.json`. Each unit is subject to PAC mount and validation rules. Placement inside the PAC is solely the `path` or `uri` on that unit's `units[]` entry. Each unit's internal layout is defined by that unit's own specification.

| Unit | Form | Mount | Role |
| --- | --- | --- | --- |
| **Persona** | `{id}.persona/` inside a PAC, or `Personas/<line>/` when hosted inside a PASW | `rw` or `ro` | Persona definition and optional bundled memory. Full contract: [`persona/SPEC.md`](persona/SPEC.md) |
| **PASW workspace** | `{id}.pasw/` | `rw` or `ro` | Shared workspace artifacts, including `roster.csv`, root `AGENTS.md`, projects, hosted personas, and skills. Full contract: [`pasw/SPEC.md`](pasw/SPEC.md) |
| **PABS pack** | `{packId}.pabs/`, inline or declared by URI reference | Always `ro` during execution | Read-only behavior tree (workflows, skills, overlays, playbooks, contracts). Full contract: [`pabs/standard/`](pabs/standard/) |

A PASW workspace **MAY** host PABS packs under `Skills/<packId>.pabs/` **or** a PAC **MAY** compose a sibling read-only PABS unit in the same `pac.manifest.json`. Both forms are valid. See [`pasw/SPEC.md`](pasw/SPEC.md) §12.

### PAC Archive (`.pac.zip` / `.pac.gz` / `.pacx`)

A PABS pack (`{packId}.pabs/`), a Persona unit (`{id}.persona/`), or a PASW workspace tree **MAY** travel without an archive. The archive is optional packaging when instances travel together, or when a single instance should be hashed or transported as one file. Those files and folders, and remote repositories or URLs, are transmission forms. Live session mounting is defined in [Architecture and lifecycle](#architecture-and-lifecycle) and [Multi-PAC session rules](#multi-pac-session-rules).

| Extension | Meaning |
| --- | --- |
| `.pac.zip` | Zip archive of a PAC bundle |
| `.pac.gz` | Gzip (typically tar-then-gzip) archive of a PAC bundle |
| `.pacx` | Single-extension alternative for the same bundle |

Archive files **MUST** use one of those extensions. A bare `.pac` file extension **MUST NOT** identify a PAC archive.

| Entry | Required | Notes |
| --- | --- | --- |
| `pac.manifest.json` | Yes, when using the archive form | Sole index; `kind` is `"archive"` when packed, `"pac"` when live or unzipped |
| Declared unit trees | Per `units[]` | Inline units **MUST** exist at `units[].path`. Pointer units **MUST** use `units[].uri`. Conventional names (`{id}.persona/`, `{packId}.pabs/`, `{id}.pasw/`) **MAY** be used. |
| `README.md` | Optional | Human index |

An archive **MAY** contain any non-empty combination of declared units.
