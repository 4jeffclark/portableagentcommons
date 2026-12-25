# Portable Agent Commons (PAC) Specification

## Scope and conventions

Portable Agent Commons (PAC) is the namespace, discovery, and composition contract for portable agent building blocks. It specifies first-party member standards, adopted third-party standards composed by reference, Multi-PAC composition, and optional archive packaging.

The key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** in this document are to be interpreted as described in [RFC 2119](https://datatracker.ietf.org/doc/html/rfc2119).

The active wire schema remains `pacVersion: "0.1"` (single-root validation). Multi-PAC mounting, URI-referenced external units, and non-PASW live PAC manifests are conceptual targets under iteration, pending a future `pacVersion: "0.2"` refactor.

## Architecture and lifecycle

### First-party member standards

| Standard | Contract | Role |
| --- | --- | --- |
| **PASW** | [`pasw/SPEC.md`](pasw/SPEC.md) | Shared workspaces used by hosted agents, private agents, and humans |
| **PABS** | [`pabs/standard/`](pabs/standard/) | Portable behavior packs (workflows, skills, overlays, playbooks, contracts) |

### Adopted third-party standards

PAC composes external contracts **by reference**. It **MUST NOT** fork, duplicate, or re-host those contracts.

Current adopted third-party standard: [Agent Skills](https://agentskills.io/specification). PABS `layer1-skills/` and PASW `Skills/<skill-name>/` use that specification as the skill format.

Additional third-party standards slot in by **reference** from a member standard or an adapter.

### Transmission and live session

A PAC's **transmission form** is how it travels: a PAC archive (`.pac.zip`, `.pac.gz`, or `.pacx`), a downloadable folder, or a remote repository or URL.

A PAC's **live session form** is how an agent uses it in a session: mounted in place as `ro` or `rw`, or materialized (installed) read-only into the agent's local workspace.

### Composable building blocks

Each PAC declares whichever standard units it holds. Those units **MAY** include PASW workspace units, PABS packs, or any combination of standard units. A valid PAC **MUST** declare at least one member-standard unit (inline or referenced). A PASW workspace is optional.

## Multi-PAC session rules

A session **MAY** mount more than one PAC. Each mounted PAC is a complete, independent PAC instance. A mounted PAC **MAY** be owned by the session's user, by another person, or by a team. It **MAY** expose PASW workspace units, PABS packs, or any combination of standard units.

### Mount modes

Each mounted PAC locator **MUST** carry a mount mode: `ro` (read-only) or `rw` (read-write).

Effective access is the stricter of the mount mode and the unit's own contract. A PABS pack is always read-only during execution, including when its containing PAC is mounted `rw`. A PASW workspace **MAY** be mounted `rw` or `ro`.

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

The **working PAC** is the mounted PAC that holds the project in focus. The **persona PAC** is the mounted PAC that holds the persona line in use. Member standards define the concrete governance files. For PASW, that file is root `AGENTS.md` ([`pasw/SPEC.md`](pasw/SPEC.md)).

### Sovereignty and privacy

Only explicitly mounted PACs are in scope for a session. A session **MAY** mount a PAC owned by another person or team. Sovereignty remains strict against unmounted PACs. Private-scoped project data stays inside its project; it **MUST NOT** leak into shared persona memory. Member standards define the concrete schema fields. For PASW, that field is `sensitivity: private` ([`pasw/SPEC.md`](pasw/SPEC.md)).

### Output binding

When a session mounts no `rw` PASW workspace, the PAC provides no shared file-level datastore. The agent **MAY** write outputs locally and deliver them through the platform's native channel.

## Artifact: Session Adapter

The participant's **adapter** is a user-authored prompt or configuration entry point. It **MUST** supply:

| Input | Required | Role |
| --- | --- | --- |
| Mounted PAC locators | Yes | Storage roots or equivalent locators for every PAC this session mounts |
| Mount mode | Yes, per locator | `ro` or `rw` for that PAC |
| `participant_id` | Yes, on each mounted PAC that uses a roster | This participant's identity on that PAC |
| Persona line | When that participant uses a persona | Selects the persona line in use |
| Working project | No | Usual project as working focus |

The agent **MUST** resolve each mounted PAC from those locators, then follow that PAC's member-standard start order. A named working project **MUST NOT** be treated as an access limit.

Standard URIs (`https://`, `file://`, and relative paths for inline units beside `pac.manifest.yaml`) **SHOULD** be used wherever the storage backend supports them. An adapter **MAY** use a backend-native logical path when a platform connector requires one.

Composition of PACs **MUST** happen only at this adapter. Every PAC remains independent. A PAC **MUST NOT** reference or depend on another PAC. A PASW workspace **MUST NOT** reference or depend on another PASW workspace. Shared or public PACs **MUST NOT** reveal private PAC names or paths.

## Artifact: PAC Manifest (pac.manifest.yaml)

The root index filename is `pac.manifest.yaml` (`pacVersion: "0.1"`). Field schema: [`pasw/schemas/pac.manifest.schema.json`](pasw/schemas/pac.manifest.schema.json). A PAC **archive** uses `kind: archive`. A PASW **workspace** uses the same filename with `kind: pasw-workspace` (see [`pasw/SPEC.md`](pasw/SPEC.md)).

A PAC manifest **MAY** declare read-only external units (such as PABS packs) by URI reference rather than bundling them inline. Refresh semantics defer to the member standard (such as PABS pre-run refresh) unless the manifest pins a ref or version.

Archive example (placeholders only):

```yaml
pacVersion: "0.1"
kind: archive
instances:
  pabs:
    - hello-world.pabs
  pasw:
    - example-workspace.pasw
```

Packed PASW folders inside an archive use the `.pasw` suffix. Unpacked example: [`examples/example-archive/`](examples/example-archive/). Copy-ready workspace manifest: [`pasw/templates/pac.manifest.yaml`](pasw/templates/pac.manifest.yaml).

## Artifact: Member-Standard Units (PASW and PABS)

A PAC declares member-standard units in `pac.manifest.yaml` (inline or by URI reference). Each unit is subject to PAC mount and validation rules. Internal layout is defined by that unit's own specification.

| Unit | Form | Mount | Role |
| --- | --- | --- | --- |
| **PASW workspace** | `{id}.pasw/` inside an archive, or a live storage-root tree | `rw` or `ro` | Owns workspace artifacts, including `roster.csv`, root `AGENTS.md`, projects, personas, and skills. Full contract: [`pasw/SPEC.md`](pasw/SPEC.md) |
| **PABS pack** | `{packId}.pabs/`, inline or declared by URI reference | Always `ro` during execution | Read-only behavior tree (workflows, skills, overlays, playbooks, contracts). Full contract: [`pabs/standard/`](pabs/standard/) |

Additional first-party or adopted third-party member-standard units **MAY** be declared in `pac.manifest.yaml`. When declared, they **MUST** follow PAC mount and validation rules. Internal layout is defined by their own specification.

## Artifact: PAC Archive (.pac.zip / .pac.gz / .pacx)

A PABS pack (`{packId}.pabs/`) or a PASW workspace tree **MAY** travel without an archive. The archive is optional packaging when instances travel together, or when a single instance should be hashed or transported as one file. Those files and folders, and remote repositories or URLs, are transmission forms. Live session mounting is defined in [Architecture and lifecycle](#architecture-and-lifecycle) and [Multi-PAC session rules](#multi-pac-session-rules).

| Extension | Meaning |
| --- | --- |
| `.pac.zip` | Zip archive of a PAC bundle |
| `.pac.gz` | Gzip (typically tar-then-gzip) archive of a PAC bundle |
| `.pacx` | Single-extension alternative for the same bundle |

Archive files **MUST** use one of those extensions. A bare `.pac` file extension is widely used for Proxy Auto-Config; it **MUST NOT** identify a PAC archive. A live storage-root display name **MAY** end in `.pac` (a folder); that form is defined in [`pasw/SPEC.md`](pasw/SPEC.md).

| Entry | Required | Notes |
| --- | --- | --- |
| `pac.manifest.yaml` | Yes, when using the archive form | Index; `kind: archive` |
| `{packId}.pabs/` | Optional | PABS pack instances ([`pabs/standard/pabs-authoring.md`](pabs/standard/pabs-authoring.md)) |
| `{id}.pasw/` or a PASW storage-root tree | Optional | PASW instance ([`pasw/SPEC.md`](pasw/SPEC.md)) |
| `README.md` | Optional | Human index |

An archive **MAY** contain only PABS instances, only a PASW instance, or both.
