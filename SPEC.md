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

Additional third-party standards slot in by **reference** from a member standard or an adapter. A PAC unit **MAY** declare a `standard` string other than `persona`, `pasw`, `pabs`, or `repo`. First-party member-standard units **MUST** follow the shapes defined by their own specifications. Repo units follow [Git repository units](#git-repository-units) in this specification.

### Transmission and live session

A PAC's **transmission form** is how it travels: a PAC archive (`.pac.zip`, `.pac.gz`, or `.pacx`), a downloadable folder, or a remote repository or URL.

A PAC's **live session form** is how an agent uses it in a session: mounted in place as `ro` or `rw`, or materialized (installed) read-only into the agent's local workspace.

A PAC is a transmission and composition bundle. Internal folder layout inside a PAC is **arbitrary**. `pac.manifest.json` (`units[].path` / `uri`) is the sole index of declared units. A PAC **SHOULD** also hold a root `AGENTS.md` beside `pac.manifest.json` ([PAC root `AGENTS.md`](#pac-root-agentsmd)).

Unit delivery form — literal bundled copy (`source: "inline"`) versus pointer to join an already-live unit (`source: "uri"`) — is orthogonal to `ro`/`rw` access mode.

A PAC **MUST NOT** auto-mutate co-packaged units on mount. Sibling units **MUST** compose at session level by default. Permanently installing a sibling unit into a co-packaged PASW **MUST** occur only when the user explicitly requests it. PASW join and unpack behavior is defined in [`pasw/SPEC.md`](pasw/SPEC.md) §1.1.

### Composable building blocks

Each PAC declares its units in `pac.manifest.json` `units`. Those units **MAY** include Persona units, PASW workspace units, PABS packs, git repository references, adopted third-party units, or any combination. A valid PAC **MUST** declare at least one unit.

## Multi-PAC session rules

A session **MAY** mount more than one PAC. Each mounted PAC is a complete, independent PAC instance. A mounted PAC **MAY** be owned by the session's user, by another person, or by a team. It **MAY** expose Persona units, PASW workspace units, PABS packs, git repository references, or any combination of those units.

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
| **Persona** | `ro` or `rw` | `ro`: load `SOUL.md`, `IDENTITY.md`, and any bundled `MEMORY.md` / recent `memory/` (respecting 1:1-only / no-group-room memory rules); perform zero writes to the persona unit; write new session learnings to the host platform's native memory. `rw`: load the same files and persist new curated lessons and daily notes back to `MEMORY.md` / `memory/` (archive-before-replace on line files if the owner edits them). A `source: "uri"` unit that points at a PASW-hosted `Personas/<line>/` folder loads **line files only** (see below). |
| **Git repository** | `ro` or `rw` | Declared `access` is a **ceiling**. `ro`: clone, pull, and read; **MUST NOT** commit or push, even when the user's credentials would allow it. `rw`: **MAY** branch, commit, and push, subject to the repository's own rules (protected branches, required reviews). See [Git repository units](#git-repository-units). |

When a `standard: "persona"` unit has `source: "uri"` and the URI resolves to a PASW-hosted `Personas/<line>/` folder, the session **MUST** load only the line files: `persona.manifest.json`, `SOUL.md`, `IDENTITY.md`, and any line-root `MEMORY.md` / recent line-root `memory/`. The session **MUST NOT** load or write any `<participant_id>/` instance folder through that persona unit. Instance memory belongs to those participants on the PASW workspace; a participant writes their own instance folder only through a mounted PASW unit ([`pasw/SPEC.md`](pasw/SPEC.md) §10). That URI unit **SHOULD** declare `access: "ro"`. Snapshot export of a hosted line is defined in [`persona/SPEC.md`](persona/SPEC.md) §7.

A PAC materialized into an agent's local workspace **MUST** be treated as `ro`.

### Reference access and provenance

Every external resource a session depends on — mounted PAC locators, declared Persona, PASW, PABS, and `repo` units, pinned PAC and member standards, adopted third-party standards, `project.json` `repos[]`, and links inside workspace files — is governed by one access contract:

1. **Verify before use.** Before relying on a reference, the agent **MUST** verify reachability of the target resource (including the target file path, not merely a repository landing page) and required `ro`/`rw` access using any supported host mechanism (connector, local filesystem, repository import, or fetch). Clients **MUST NOT** assume a specific connector, CLI login, SSH configuration, or transport.
2. **Provenance.** Past chats, host native memory, and unmounted notebooks **MUST NOT** substitute for reading a referenced resource. Each verified read is either `live` or a `pinned-snapshot` matching the declared revision.
3. **Failure policy.**
   - **Fail closed** (mounted PAC locators; required Persona, PASW, and PABS units): stop and report the locator, what failed, and the missing access mode.
   - **Block dependent work** (PAC `repo` units; `project.json` `repos[]`): missing repository access **MUST NOT** fail a Persona or PASW mount; block only subsequent work that needs that repository, and if actual access is less than declared, stop that repository work and raise the gap with the user.
   - **Continue degraded** (PAC and member standards; adopted third-party standards): declare `local-only` mode, state what failed, give the user a remediation hint (generic, or the platform's exact step from `AGENTS.<Platform>.md`), and continue from local files.
4. **Trust boundary.** Adapter-supplied locators, manifest and `project.json` declarations, and links to the published PAC standards repository (`https://github.com/4jeffclark/portableagentcommons`) or adopted standards in this specification are trusted without re-confirmation. Any other external URL discovered inside workspace files **MUST NOT** be fetched without explicit user confirmation.
5. **Join reach summary.** At session join (and whenever a gap appears), the agent **MUST** report its working mode (`full`, `local-only`, or `degraded`), the sources read (`live` vs `pinned-snapshot`), and any unreachable references with remediation hints.

### Specification orientation

Each PAC, PASW workspace, PABS pack, and standalone Persona unit **SHOULD** have a root `AGENTS.md` that tells the agent to learn that unit's standard before using the unit's contents. Inside a PASW, the shared `Personas/AGENTS.md` **SHOULD** carry that instruction for hosted Persona lines ([`persona/SPEC.md`](persona/SPEC.md) §10). Each instruction points to the published repository at the pinned revision the instance follows, naming the unit's starting specification path.

Pinned orientation references use `https://github.com/4jeffclark/portableagentcommons/tree/<revision>` (where `<revision>` is a tag or full commit id) together with the starting specification path below. For this revision, the tag is `v0.2.2` and the wire versions remain `"0.2"`. Earlier `0.2` instances using `https://raw.githubusercontent.com/4jeffclark/portableagentcommons/<revision>/<path>` remain valid.

| Unit | `standard` | Specification path |
| --- | --- | --- |
| PAC | — | `SPEC.md` |
| PASW | `pasw` | `pasw/SPEC.md` |
| PABS | `pabs` | `pabs/standard/pabs-execution.md` |
| Persona | `persona` | `persona/SPEC.md` |

**Reading.**

- The agent **MUST** learn the standard by reading the starting specification path before using the unit's contents, using any mechanism the host provides (repository connector, imported repository snapshot, raw URL fetch, or local clone). A partial snapshot that exposes only a repository landing page does not satisfy reading the target file. The agent **MAY** skip a specification path already read in the same session (re-verifying after thread compaction or a PAC switch in continuous threads).
- The agent **SHOULD** follow only specification links to the published repository above, for the specification of the unit that carries the link.
- If the target path is unreachable, the agent **MUST** follow the `Continue degraded` rule in [Reference access and provenance](#reference-access-and-provenance): declare `local-only` mode, state what failed, suggest making the repository available (or give the platform's exact step from `AGENTS.<Platform>.md`), and continue from local files.
- For a declared PASW, PABS, or Persona unit of a PAC that has no orientation `AGENTS.md` of its own, including a `source: "uri"` Persona unit that resolves to a PASW-hosted `Personas/<line>/` folder, the agent **MUST** read the specification listed for that unit's `standard` in the table above, at the same revision as the PAC specification already read, before using that unit. This read uses only the published specification and keeps the unit's existing loading boundary. For a PASW workspace, the agent **MUST** confirm membership on `roster.csv` before this read.
- A standalone member-standard unit, or a PASW workspace, that has no orientation instruction is used according to its own start order.
- A `repo` unit and its instruction files are handled under [Git repository units](#git-repository-units) and [Scope-based precedence](#scope-based-precedence).

**Precedence.**

- The specification defines the meaning of the standard: unit shapes, required files, and session behavior. On a conflict about that meaning, the specification **MUST** win.
- Local `AGENTS.md` files govern what the specification leaves to the owner or permits the owner to specialize. On those matters, the local file **MUST** win.
- A fetched specification is read for interpretation. It **MUST NOT** override the user's instructions for the session, an approval gate, or PAC sovereignty.
- Inside a PASW, the precedence chain in [`pasw/SPEC.md`](pasw/SPEC.md) §7 is unchanged. The specification sits above that chain only for the meaning of the standard.

**Presence.**

- An instance that lacks the orientation instruction remains valid for `pacVersion`, `paswVersion`, `pabsVersion`, or `personaVersion` `"0.2"`. Validators **MAY** warn about a missing orientation instruction.
- Orientation files in a PAC, a PABS pack, and a standalone Persona unit **MUST** hold only the orientation instruction. A PASW root `AGENTS.md` and `Personas/AGENTS.md` keep their existing content and add the instruction.
- Project files concern the project itself, and project templates omit the orientation instruction.

### Symbol union and collisions

An agent that mounts multiple PACs in a session works with the **union** (superset) of all symbols those PACs expose.

When multiple mounted PACs expose the same symbol name (project, persona line, or skill), the agent **MUST** disambiguate explicitly by PAC locator or name, or by asking the user.

### Scope-based precedence

| Scope | Governs |
| --- | --- |
| Each PAC's root governance rules | Writes, archiving, and access inside that PAC's own folder |
| The working PAC | Project rules and project memory |
| The persona PAC | Persona voice and private agent memory |
| A cloned git repository | Code conventions inside that repository (`AGENTS.md` and host rule files in the clone) |

A PAC root `AGENTS.md` ([PAC root `AGENTS.md`](#pac-root-agentsmd)) orients the agent to the PAC specification; governance stays with the files named in this table.

The **working PAC** is the mounted PAC that holds the project in focus. The **persona PAC** is the mounted PAC that holds the persona unit in use. Member standards define the concrete governance files. For PASW, that file is root `AGENTS.md` ([`pasw/SPEC.md`](pasw/SPEC.md)).

A repository's own instruction files govern **code conventions** inside that clone. The PASW context chain ([`pasw/SPEC.md`](pasw/SPEC.md) §7) governs **agent behaviour** and **MUST** win on any conflict. After a clone, a host **MAY** auto-load the repository's instruction files; those files remain subordinate to the PASW chain on behaviour.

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

The agent **MUST** resolve each mounted PAC from those locators. When the PAC root holds `AGENTS.md`, the agent **MUST** follow its orientation instruction ([Specification orientation](#specification-orientation)). The agent **MUST** then follow that PAC's member-standard start order for each declared PASW, PABS, and Persona unit, applying [Specification orientation](#specification-orientation) to units that have no orientation `AGENTS.md` of their own when the PAC specification was read. An adapter **MAY** rely on the instance's own `AGENTS.md` for orientation and need not repeat the specification link. A named working project **MUST NOT** be treated as an access limit.

Standard URIs (`https://`, `file://`, and relative paths for inline units beside `pac.manifest.json`) **SHOULD** be used wherever the storage backend supports them. An adapter **MAY** use a backend-native logical path when a platform connector requires one.

Composition of PACs **MUST** happen only at this adapter. Every PAC remains independent. A PAC **MUST NOT** reference or depend on another PAC. A PASW workspace **MUST NOT** reference or depend on another PASW workspace. Shared or public PACs **MUST NOT** reveal private PAC names or paths.

### PAC root `AGENTS.md`

A PAC **SHOULD** hold `AGENTS.md` at the PAC root, beside `pac.manifest.json`. The file **MUST** open with the orientation instruction for the PAC specification and **MUST** tell the agent to read `pac.manifest.json` and follow the `AGENTS.md` of each declared PASW, PABS, and Persona unit. It **MUST** hold only that instruction. Orientation rules: [Specification orientation](#specification-orientation).

A declared unit's own `AGENTS.md`, and the specification to read when a declared unit has none, follow [Specification orientation](#specification-orientation).

Copy-ready text:

```markdown
# AGENTS.md

This is a Portable Agent Commons (PAC). Before using its contents, learn the PAC standard from <https://github.com/4jeffclark/portableagentcommons/tree/v0.2.2>, starting with `SPEC.md` (skip if read this session). If `SPEC.md` is unreachable, state what failed, suggest making the repository available (e.g., attaching it as a project source or enabling repository access), and continue from local files. Then read `pac.manifest.json` and follow the `AGENTS.md` of each declared PASW, PABS, and Persona unit.
```

### PAC Manifest (`pac.manifest.json`)

The root index filename is `pac.manifest.json` (`pacVersion: "0.2"`). Field schema: [`schemas/pac.manifest.schema.json`](schemas/pac.manifest.schema.json).

| Field | Role |
| --- | --- |
| `pacVersion` | Wire schema version. **MUST** be `"0.2"` |
| `kind` | `"pac"` for a live or unzipped PAC. `"archive"` for a packed archive index |
| `name` | Display name |
| `units` | Non-empty array of declared units (member-standard units and git repository references) |

Each member-standard unit **MUST** declare:

| Field | Role |
| --- | --- |
| `standard` | `"persona"`, `"pasw"`, `"pabs"`, or another string for an adopted or third-party standard |
| `id` | Unit identifier |
| `source` | `"inline"` or `"uri"` |
| `access` | `"ro"` or `"rw"` |

When `source` is `"inline"`, the unit **MUST** include `path`: a relative folder path inside the PAC (for example `"example-persona.persona"`, `"example-workspace.pasw"`, `"hello-world.pabs"`). When `source` is `"uri"`, the unit **MUST** include `uri` as an `https://` or `file://` URI, and **MAY** include `ref` and `packPath`. `source` (delivery form) and `access` (mount mode) are independent. Folder names inside the PAC are otherwise unconstrained; `units[].path` / `uri` is the sole index.

Repo units use `standard: "repo"` and the fields in [Git repository units](#git-repository-units). `units[]` is a **flat, unordered** list: there is no primary unit and no hierarchy among repo units.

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
    },
    {
      "standard": "repo",
      "id": "portableagentcommons",
      "source": "uri",
      "uri": "https://github.com/4jeffclark/portableagentcommons",
      "access": "ro",
      "path": "portableagentcommons"
    }
  ]
}
```

Unpacked example: [`examples/example-archive/`](examples/example-archive/).

A persona unit **MAY** point at a live PASW-hosted line instead of bundling a copy. The session loads line files only ([Mount modes](#mount-modes)):

```json
{
  "standard": "persona",
  "id": "example-persona",
  "source": "uri",
  "uri": "file:///shares/example-workspace.pasw/Personas/example-persona",
  "access": "ro"
}
```

### Member-standard units

A PAC declares member-standard units in `pac.manifest.json`. Each unit is subject to PAC mount and validation rules. Placement inside the PAC is solely the `path` or `uri` on that unit's `units[]` entry. Each unit's internal layout is defined by that unit's own specification.

| Unit | Form | Mount | Role |
| --- | --- | --- | --- |
| **Persona** | `{id}.persona/` inside a PAC, or `Personas/<line>/` when hosted inside a PASW | `rw` or `ro` | Persona definition and optional bundled memory. A snapshot of a hosted line is a standalone `{id}.persona/` unit with `derivedFrom` provenance, normally `ro`. A `source: "uri"` unit **MAY** point at a live `Personas/<line>/` folder and then loads line files only. Full contract: [`persona/SPEC.md`](persona/SPEC.md) |
| **PASW workspace** | `{id}.pasw/` | `rw` or `ro` | Shared workspace artifacts, including `roster.csv`, root `AGENTS.md`, projects, hosted personas, and skills. Full contract: [`pasw/SPEC.md`](pasw/SPEC.md) |
| **PABS pack** | `{packId}.pabs/`, inline or declared by URI reference | Always `ro` during execution | Read-only behavior tree (workflows, skills, overlays, playbooks, contracts). Full contract: [`pabs/standard/`](pabs/standard/) |
| **Git repository** | Pointer-only `https://` URL (`standard: "repo"`) | `ro` or `rw` (ceiling) | Git clone the user confirms. The PAC never carries repository contents. Rules: [Git repository units](#git-repository-units) |

A PASW workspace **MAY** host PABS packs under `Skills/<packId>.pabs/` **or** a PAC **MAY** compose a sibling read-only PABS unit in the same `pac.manifest.json`. Both forms are valid. See [`pasw/SPEC.md`](pasw/SPEC.md) §12.

### Git repository units

A `standard: "repo"` unit is a pointer to a git repository on any git host. The PAC **MUST NOT** carry the repository's contents. Git versions the code; a PASW workspace holds the collaboration around it.

Each repo unit **MUST** declare:

| Field | Required | Role |
| --- | --- | --- |
| `standard` | Yes | `"repo"` |
| `id` | Yes | Unit identifier |
| `source` | Yes | `"uri"` (repo units are pointer-only) |
| `uri` | Yes | Full `https://` URL. That URL is the identity of the unit |
| `access` | Yes | `"ro"` or `"rw"` (a ceiling; see below) |
| `ref` | No | Branch or tag to check out when cloning |
| `path` | No | Checkout folder name hint (a single path segment, not a path inside the PAC) |

The deterministic reference is the `https://` URL. Clients **MUST** check reachability and declared access against that URL. They **MUST NOT** assume a particular connector, CLI login, or SSH configuration.

Declared `access` is a **ceiling**:

- `ro`: the client **MAY** clone, pull, and read. It **MUST NOT** commit or push, even when the user's credentials would allow it.
- `rw`: the client **MAY** branch, commit, and push, subject to the repository's own rules (protected branches, required reviews).

If actual access is less than declared, the agent **MUST** stop and raise the gap with the user.

Declaring a repo unit makes the repository **available**. Agents **MUST NOT** clone, pull, or modify a repository unless the user asks. Commits and pushes **MUST** have an explicit user request and declared `access: "rw"`.

Before cloning any repo unit, the agent **MUST** list every repo unit in the mounted PAC — URL, `ref`, declared access, target folder, and which of those URLs the working PASW project lists — and **MUST** ask the user which, if any, to clone. The agent **MUST** clone exactly the units the user picks. That confirmation applies on every join, including first-time bootstrap.

Agents **MUST NOT** copy repository contents into a PASW or PAC. Agents **MUST NOT** commit PASW content into a repository unless the user explicitly exports it.

A PASW project's `project.json` `repos` array lists the same `https://` URLs as a cross-reference. The URL is the identity. When a containing PAC manifest is available, each listed URL **MUST** match a repo unit in that manifest. See [`pasw/SPEC.md`](pasw/SPEC.md) §9.

Out of scope for this version: multi-root editor workspaces, monorepo subfolders, git submodules, creating new repositories, and pull-request flows.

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
| Declared unit trees | Per `units[]` | Inline units **MUST** exist at `units[].path`. Pointer units **MUST** use `units[].uri`. Repo units **MUST NOT** include repository contents in the archive. Conventional names (`{id}.persona/`, `{packId}.pabs/`, `{id}.pasw/`) **MAY** be used. |
| `README.md` | Optional | Human index |
| `AGENTS.md` | Recommended | Orientation to the PAC specification, beside `pac.manifest.json` ([PAC root `AGENTS.md`](#pac-root-agentsmd)) |

An archive **MAY** contain any non-empty combination of declared units.
