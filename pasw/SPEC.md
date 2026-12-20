# PASW specification v0.1

Portable Agent Shared Workspace (PASW) is the Portable Agent Commons subspec for a **shared workspace** used by hosted agents, private agents, and humans. Extension: `.pasw`.

This document is the **normative** PASW contract. Informative platform and storage bindings live under [`adapters/`](adapters/). A copy-ready starter kit lives under [`templates/`](templates/). Machine contracts: [`schemas/pac.manifest.schema.json`](schemas/pac.manifest.schema.json), [`schemas/project.schema.json`](schemas/project.schema.json), and [`schemas/roster.schema.json`](schemas/roster.schema.json).

## Conventions

The key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** in this document are to be interpreted as described in [RFC 2119](https://datatracker.ietf.org/doc/html/rfc2119).

Illustrative names in this document (`example-workspace.pac`, `example-project`, `example-persona.001`) are placeholders. They are not live instances.

## 1. What PASW is

PASW is a **shared storage root** that agents and humans treat as the durable work tree for one Portable Agent Commons (PAC) workspace.

Naming: **PAC** is the umbrella and the optional archive. **PASW** is this workspace contract. A live storage root **MAY** use a display name ending in `.pac`; that name is a folder. A packed instance in an archive **MAY** use `{id}.pasw/`. Archive files are `.pac.zip`, `.pac.gz`, or `.pacx`.

A PASW instance:

- **MUST** be addressable as a single storage root (cloud drive folder, synced folder, local filesystem directory, or a tree in a git or object store).
- **MUST** hold the canonical root files in §4 at that storage root.
- **MAY** travel alone (copied or published as its own tree) or inside a PAC archive (`.pac.zip`, `.pac.gz`, or `.pacx`; see [`../SPEC.md`](../SPEC.md)).
- **MUST NOT** be identified by a bare `.pac` *file* extension. A storage-root *display name* MAY end in `.pac` (for example `example-workspace.pac`); that name is a folder, not a PAC archive file.

When packed for a PAC archive, a PASW instance **MAY** be stored as `{id}.pasw/`. Unpackaged instances **MAY** use any storage-root display name the owner chooses, recorded in `pac.manifest.yaml` as `root.folderName`.

PASW is not a runtime. Behavior packs remain PABS (`{packId}.pabs/`). PASW is the shared place those packs and project data live when several agents and humans work together.

## 2. Storage

PASW is defined over **any shared storage root**. Access **MUST** be granted with the storage provider’s native sharing or ACL mechanism (share a folder, grant a role, mount a volume, or clone a repository). Agents **MUST** work as the work identity named for them in `roster.csv` (`share_identity`).

The shared storage root is the **only** work tree for PASW files. Agents **MUST NOT** write PASW artifacts to a private home directory, a personal drive root, or any other tree and treat that copy as canonical.

Google Drive is one informative storage binding ([`adapters/google-drive.md`](adapters/google-drive.md)), not the definition of PASW. Other providers **MAY** publish bindings under [`adapters/`](adapters/).

Exact permission roles (viewer, commenter, editor, manager), group versus individual ACLs, and account identifiers are storage-provider concerns. This spec does not enumerate them.

## 3. Access and roster

Formal per-project binding is **not** required inside one PAC. Access is compartmentalized by making additional PAC workspaces and adding participants to them.

A participant is either on `roster.csv` or not a member of this PAC. There is **no** guest role, project-only briefing, or partial-share contract. Sharing one project folder with a non-member does **not** make that person or agent a PASW participant.

Everyone on a PAC’s roster **MUST** be entitled to access **all** projects in that PAC. Agent-side controls (persona, role, and the request) decide which projects an agent actually works in.

`project` is a **working focus**, not an access wall. A platform adapter or join command **MAY** name a usual project; that **MUST NOT** be treated as an access limit.

Project files remain sovereign: they **MUST NOT** be rewritten to name other projects.

### 3.1 `roster.csv`

The storage root **MUST** hold `roster.csv`. That file is the access record. The owner **MUST** maintain it; agents **MUST** read it in the start order (§6) and **MUST NOT** edit it unless the owner explicitly asks. If this participant’s `participant_id` is not on `roster.csv`, the agent **MUST** stop: it is not a member of this PAC.

The header **MUST** be exactly these seven columns, in this order:

```text
participant_id,participant_name,type,platform,share_identity,owner,role
```

| Column | Meaning |
| --- | --- |
| `participant_id` | Deterministic lookup key for this participant on this PAC (§3.1.3) |
| `participant_name` | Display name |
| `type` | Participant kind (§3.1.1) |
| `platform` | How this participant reaches the share (§3.1.2) |
| `share_identity` | Work identity used on the share |
| `owner` | Owning `participant_id` (empty only on a Human PAC owner row) |
| `role` | What this participant is for on the PAC |

`persona_line`, `instance_id`, `status`, `notes`, and `project` **MUST NOT** appear as roster columns. Persona line folders under `Personas/` are not roster fields; do not conflate them with platform installation ids.

Every required cell other than `owner` **MUST** be non-empty. `participant_id` values **MUST** be unique. The roster **MUST** contain at least one **Human owner** row: `type` is `Human` and `owner` is empty or equal to that row’s `participant_id`. Every non-empty `owner` value **MUST** equal a `participant_id` present in the same file.

Participant lookup in setup guides and platform adapters **MUST** key on `participant_id`. `platform` **MUST NOT** be used as the lookup key: several rows **MAY** share a platform.

#### 3.1.1 `type` values

Normative vocabulary:

| Value | Meaning |
| --- | --- |
| `Human` | A person |
| `Agent-Team` | A multi-agent bot installation |
| `Agent` | A single agent surface (project chat, IDE, desktop client) |

Additional `type` tokens **MAY** be used when a participant does not fit those three; they **SHOULD** be stable ids.

#### 3.1.2 `platform` vocabulary

Recommended vocabulary (extensible). Each value is a single `participant_id` segment (`^[a-z0-9-]+$`):

| Value | Typical surface |
| --- | --- |
| `human` | The human owner or invited person |
| `grokbot` | Multi-agent bot platform |
| `grokbuild` | IDE / desktop client |
| `grokweb` | Project-scoped chat platform. One row per owner by default |
| `teamfoundry` | TeamFoundry platform agents. Instance segment is `<line>-<NNN>`. Do not use `oaw` |

Other platform ids **MAY** be used. They **SHOULD** match the `id` values listed under `platforms` in `pac.manifest.yaml` when that list is present. Platform ids **MUST** match `^[a-z0-9-]+$`.

#### 3.1.3 `participant_id` grammar

`.` is reserved as the **segment delimiter**. Every segment **MUST** match `^[a-z0-9-]+$` (lowercase ASCII letters, digits, hyphens). `participant_id` **MUST NOT** contain uppercase letters, underscores, empty segments, or any character other than `a-z`, `0-9`, `-`, and `.` as the delimiter.

| Kind | Segments | Form | When |
| --- | --- | --- | --- |
| Human | 1 | `<human>` | Every Human row |
| Agent | 2 | `<owner>.<platform>` | That owner has a **single** participant on that platform |
| Agent | 3 | `<owner>.<platform>.<instance>` | That owner has **multiple** distinct participants on that platform |

**Human (1 segment).** Examples: `owner-example`, `jane-doe`.

**Agent (2 or 3 segments).** This form applies to `Agent`, `Agent-Team`, and any additional non-Human `type` token.

- Segment 1 (`<owner>`) **MUST** equal that row’s `owner` column.
- Segment 2 (`<platform>`) **MUST** equal that row’s `platform` column.
- If that owner has exactly one non-Human row on that platform, `participant_id` **MUST** be `<owner>.<platform>` (two segments).
- If that owner has two or more non-Human rows on that platform, each `participant_id` **MUST** be `<owner>.<platform>.<instance>` (three segments). Instance tokens **MUST** be unique among those rows.

Examples:

| Form | Example |
| --- | --- |
| Single participant on the platform | `owner-example.grokbuild`, `owner-example.grokweb` |
| Several participants on the platform | `owner-example.grokbot.assistant`, `owner-example.teamfoundry.morgan-001`, `owner-example.teamfoundry.morgan-002` |

Persona instance folders (`Personas/<line>/<line>.<NNN>/`) are not roster fields. Do not put a persona instance id in `participant_id` unless it is also the `<instance>` token required by multiplicity on that platform.

Illustrative rows (not a live roster):

```text
participant_id,participant_name,type,platform,share_identity,owner,role
owner-example,Owner,Human,human,owner@example.com,,PAC Owner
jane-doe,Jane Doe,Human,human,jane@example.com,owner-example,Collaborator
owner-example.grokbuild,Grok Build,Agent,grokbuild,owner@example.com,owner-example,Desktop agent on the owner's workstation
owner-example.grokweb,Grok Web,Agent,grokweb,assistant@example.com,owner-example,Project chat
owner-example.grokbot.assistant,Assistant,Agent-Team,grokbot,assistant@example.com,owner-example,Lead
owner-example.teamfoundry.morgan-001,Morgan 001,Agent,teamfoundry,morgan-001@example.com,owner-example,Line Morgan instance 001
owner-example.teamfoundry.morgan-002,Morgan 002,Agent,teamfoundry,morgan-002@example.com,owner-example,Line Morgan instance 002
```

### 3.2 Operating workflow

The owner edits the roster, then tells the lead agent to read `roster.csv` and pass each bot its adapter pointer as needed. The pointer **MUST** state `participant_id` and `participant_name` for that row, and PAC = the storage root that holds `roster.csv`. Name a persona only when that participant has one. Agents **MUST** verify their own row on `roster.csv` by `participant_id`.

Until a platform’s interface shows the stored adapter pointer, `roster.csv` on the shared storage root **SHOULD** be treated as the record the owner can open of each participant’s persona and PAC. A quoted description is that bot’s own report of what it stored.

PAC-wide access is the default: `pac.manifest.yaml` **MUST** declare `access.scope: whole-pac` and `access.roster: roster.csv`.

## 4. Root layout

The storage root **MUST** contain:

```text
<storage root>/                 ← display name is pac.manifest.yaml root.folderName
├── pac.manifest.yaml           ← workspace index (identity, projects, access)
├── roster.csv                  ← PAC roster (access)
├── AGENTS.md                   ← common contract (all agents, all projects)
├── USER.md                     ← one shared human profile (owner approves changes)
├── AGENTS.<Platform>.md        ← optional platform adapters (not a platform/ folder)
├── Setup/                      ← SETUP.<Platform>.md, SYNC-LOG.md
├── Archive/                    ← history of replaced global files
├── Personas/                   ← Personas/AGENTS.md + line/instance folders
├── Skills/                     ← single behavior library (skills and PABS packs)
├── Templates/                  ← project.yaml
└── <projects.root>/            ← durable per-project user data (default Projects/)
```

There **MUST NOT** be a directory named `platform/` or `project/` at the storage root. Platform practice **MUST** live in files `AGENTS.<Platform>.md` beside the common `AGENTS.md`. Human setup notes **MUST** live under `Setup/`, not at the storage root. Project trees **MUST** live under the folder named by `pac.manifest.yaml` `projects.root` (default `Projects/`; a trailing slash is optional). Persona trees **MUST** live under `Personas/`.

That projects folder **MAY** contain **container** folders (grouping folders with no `AGENTS.md` of their own) and **project** folders (folders with the project skeleton in §9). Custom names such as `ProjectsDataStores/` are conformant when declared as `projects.root`.

## 5. Workspace index (`pac.manifest.yaml`)

`pac.manifest.yaml` is the workspace descriptor at the storage root. For a PASW workspace it **MUST** have `kind: pasw-workspace` and validate against [`schemas/pac.manifest.schema.json`](schemas/pac.manifest.schema.json).

Agents **MUST** start by rescanning from it. Paths in it **MUST** be relative to the storage root (`root.pathsRelativeTo: share-root`).

Required roles for `kind: pasw-workspace`:

| Field | Role |
| --- | --- |
| `pacVersion` | Wire schema version for this file (`"0.1"` for this specification) |
| `kind` | `pasw-workspace` at a PASW root; `archive` at a PAC archive root (see [`../SPEC.md`](../SPEC.md)) |
| `id` | Stable workspace id |
| `title` | Human title |
| `updated` | Date this index was last updated (`YYYY-MM-DD`) |
| `root.folderName` | Storage-root display name (`<share root>` in setup guides) |
| `root.pathsRelativeTo` | `share-root` |
| `owner.profile` | Owner identity file (`USER.md`) |
| `access` | Access declaration; **not** the roster rows |
| `contract` | Pointers to `AGENTS.md`, `USER.md`, platform adapters, precedence, start order, memory loading |
| `platforms` | Adapter and setup paths per platform id |
| `personas` | Lines and instances (`rules`, `layout`, `lines[]`); **not** a per-project binding |
| `projects` | Projects index. `projects.root` names the projects folder (default `Projects/`). `projects.items[]` lists `{id, path, descriptor}` |
| `behaviors` | Index of entries under `Skills/` (`kind: skill` or `kind: pabs-pack`) |
| `archive` | Archive-before-replace rule, unit roots, and archive filename pattern |
| `fileNames` | File-name rule and forbidden characters |
| `deletion` | Who may trash: agents only for owner-approved removals; otherwise the owner |
| `templates` | Templates folder name |
| `setup` | Setup folder name |
| `writeZones` | Owner-edited paths vs agent write rules |

`pac.manifest.yaml` **MUST NOT** be the access roster and **MUST NOT** list per-project bindings. Access **MUST** be declared as:

```yaml
access:
  method: native-share          # or the storage provider’s share method
  accounts: USER.md             # owner and work-account *names* live there, not here
  roster: roster.csv
  scope: whole-pac             # every roster participant may use every project here
```

`access.method` names the storage provider’s native share or ACL. `access.accounts` **MAY** point at `USER.md` for where owner and work-account *names* are recorded; account identifiers **MUST NOT** be copied into this public spec or into committed templates as live values.

The roster is `roster.csv` (`access.roster`).

`projects.root` **MUST** be treated as `Projects` when omitted. Implementations **MUST** accept both the default `Projects/` and a custom folder name declared in that field. Item `path` and `descriptor` values **MUST** be under that folder.

`behaviors.items[]` **MUST** use `kind: skill` or `kind: pabs-pack`. Scope is metadata (`global`, `persona:<line>`, or `project:<path>`), not folder location.

A copy-ready file is [`templates/pac.manifest.yaml`](templates/pac.manifest.yaml).

## 6. Start order

Root `AGENTS.md` **MUST** state this start order (platform-neutral):

1. Rescan the storage root (start from `pac.manifest.yaml`). Do not reuse file ids or paths from a prior session.
2. Read `roster.csv`. Look up this participant by `participant_id`. If that id is not on the roster, stop: this agent is not a member of this PAC. Every project in this storage root is open to every participant on the roster; persona, role, and the request decide which projects to work in.
3. Read the common `AGENTS.md`, then `USER.md`.
4. Read the matching `AGENTS.<Platform>.md` if it exists.
5. If the agent has a persona: read `Personas/AGENTS.md`, then the line `Personas/<line>/SOUL.md` → `IDENTITY.md`, then the instance `Personas/<line>/<line>.<NNN>/MEMORY.md` (**only** in 1:1 chats and routines; never group rooms; this skip rule does **not** apply to project `MEMORY.md`) → `memory/` for today and yesterday (`memory/YYYY-MM-DD.<platform>.md`, all platforms). Optional `REQUISITIONS.md` for personas that take a work queue.
6. For each project the agent works in, read that project-root `AGENTS.md` (if present), then that project’s `MEMORY.md` if present, and note skills in `Skills/` whose scope covers this persona line or those projects. If `project.yaml` `sensitivity` is `private`, keep facts from that project inside that folder.
7. Apply precedence (§7), then do the requested work (archive-before-replace, workspace boundary, edit-scope).

## 7. Precedence

Root `AGENTS.md` **MUST** state this order:

**root (this common `AGENTS.md`) > `USER.md` directives > platform (platform limits) > project > persona**

| Layer | Wins on |
| --- | --- |
| Root `AGENTS.md` | Shared work patterns: rescan, archive-before-replace, workspace boundary, identity of the share |
| `USER.md` | Standing human directives (including approval before irreversible, external, or spending work). Binds every agent; outranks project and persona files |
| `AGENTS.<Platform>.md` | Platform limits and entry points |
| Project-root `AGENTS.md` | What to do for that project (may add or specialize; may state a deliberate exception to common practice) |
| Persona (`SOUL.md` and related) | How (voice, style) only. A persona never overrides project rules, approval gates, or safety |

A platform adapter **MUST** name `participant_id` and `participant_name` for this participant and which PAC to start in, then **MUST** say to read the root `AGENTS.md` and follow its start order and precedence. It **MUST** name a persona only when that participant has one. It **MUST NOT** bind the agent to one project path as an access limit. A chat’s **usual** project **MAY** be named as working focus; that **MUST NOT** become the long-term store of rules.

Root `AGENTS.md` and each project `AGENTS.md` **MUST NOT** name specific AI platforms, tool names, or connector names. Platform practice **MUST** stay in `AGENTS.<Platform>.md`.

Projects **MUST NOT** reference other projects by name or content.

## 8. `USER.md`

The storage root **MUST** hold one shared profile of the human owner.

`USER.md` **SHOULD**:

- Record dated **active** / **superseded** directives
- Record stable preferences and communication style
- Stay near a budget of about 4,000 characters
- Be changed only with the owner’s approval

The shared storage root is the record; disposable bot memory is not. Health-sensitive or other private facts **MUST** stay in the relevant **project** folder, not in `USER.md`.

Do not copy a live `USER.md` into a public repository.

## 9. Projects

`pac.manifest.yaml` `projects.root` names the durable **user datastore** analogue used with PABS principles (default `Projects/`):

- One folder per project. A folder **MAY** be a **container** of projects (a grouping folder with no `AGENTS.md` of its own) or a **project** (a folder with the project skeleton).
- A project folder **MUST** include `project.yaml`, `AGENTS.md`, and `Archive/`. It **MAY** include `Reference/` for third-party read-only material. `MEMORY.md` **MAY** record project-scoped durable notes. When present, agents **SHOULD** read project `MEMORY.md` after that project’s `AGENTS.md`. Project memory is append-only, stays inside that project, and is distinct from persona `MEMORY.md`.
- `sensitivity: private` means facts from that project **MUST** stay in that project folder. Agents **MUST NOT** copy private project facts into `USER.md`, another project, or persona files that serve other projects.
- Each project’s `project.yaml` **MUST** validate against [`schemas/project.schema.json`](schemas/project.schema.json). Required fields: `id`, `kind` (`project`), `path`, `title`, `container` (folder path or `null`), `agents`, `archive`, `reference` (`Reference/` or `null`), `personas` (usual instances, not an access limit), `sensitivity` (`standard` or `private`), and `repo`.
- `repo` **MUST** be an `owner/repo` slug, an `https://` URL, or `null` when the project has none. Setup-guide verification check 2 (Project and repo) relies on it.
- `Templates/project.yaml` **SHOULD** record `personas: []` as **persona instances that usually work here (not an access limit)**.
- Only **final** outputs **MUST** be written there. Scratch belongs in the agent’s own environment, never on the shared storage root, and **MUST** be deleted after the run (same split as PABS `{userDatastore}` vs `{agentWorkspace}`).
- A project’s files **MUST** describe only that project. Do not rewrite them to name other projects.
- Project work **MUST** follow root `AGENTS.md` and that project’s `AGENTS.md`. Only roster members work in the PAC (§3).

## 10. Personas

`Personas/AGENTS.md` plus one **line** folder per persona. A line folder holds the persona definition. Each `Personas/<line>/<line>.<NNN>/` folder holds **instance state** for one agent instance.

Binding an agent to a PAC and persona is done on the client or agent side. The adapter pointer **MUST** name `participant_id`, the PAC root, and a persona only when that participant has one. Membership, platform, owner, and role live in `roster.csv`. Access scope is `pac.manifest.yaml` `access.scope: whole-pac`.

| Path | Role |
| --- | --- |
| `Personas/<line>/SOUL.md` | Persona, tone, values, boundaries (owner writes; agent may propose) |
| `Personas/<line>/IDENTITY.md` | Name, vibe, emoji; role title only when no project `AGENTS.md` lists the role |
| `Personas/<line>/Archive/` | Replaced line and instance files |
| `Personas/<line>/<line>.<NNN>/MEMORY.md` | Curated durable lessons (see §11) |
| `Personas/<line>/<line>.<NNN>/memory/YYYY-MM-DD.<platform>.md` | Daily working notes, one file per platform per day |
| `Personas/<line>/<line>.<NNN>/REQUISITIONS.md` | Optional request queue (append-only) for personas that take work requests |

**Forbidden** in a persona line folder or instance folder: `AGENTS.md` (the context chain owns that name), `USER.md` (one shared file at the storage root), `TOOLS` / `HEARTBEAT` / `BOOT` / `BOOTSTRAP` (platform matters → `AGENTS.<Platform>.md` or omitted). Persona-scoped skills live in the share library `Skills/` with scope metadata, not under the persona folder.

A persona instance folder **MUST** contain instance state only: `MEMORY.md`, `memory/`, and optional `REQUISITIONS.md`. Line definition lives in `Personas/<line>/IDENTITY.md` (with `SOUL.md`). Start order and memory-loading rules live in `Personas/AGENTS.md`. An instance folder is not an access-control list. Formal per-project binding is not required. The projects folder name comes from `pac.manifest.yaml` `projects.root` (default `Projects/`).

Any number of agent instances **MAY** use the same persona line. They share `Personas/<line>/` for the line definition (`SOUL.md`, `IDENTITY.md`) and use distinct `Personas/<line>/<line>.<NNN>/` folders for individual instance state. A persona **MAY** serve several projects.

## 11. Persona instance `MEMORY.md` loading

This section is the 1:1-only / skip-in-group-rooms rule for **persona instance** `MEMORY.md` (`Personas/<line>/<line>.<NNN>/MEMORY.md`). It does **not** apply to project `MEMORY.md`.

From `Personas/AGENTS.md` and the root start order:

- Load persona instance `MEMORY.md` **only in 1:1 chats and routines**, never in group rooms.
- Append-only dated lessons; do not rewrite. Approximate budget ~150 lines; the owner prunes.
- Single writer: the persona’s **designated platform binding** (named in `AGENTS.<Platform>.md` for that persona). That writer is **not** the human PAC owner. Other platforms propose durable lessons in their daily notes (`memory/YYYY-MM-DD.<platform>.md`).
- At start, also read `memory/` **today + yesterday** for all platforms.
- Daily notes are append-only. For a persona serving several projects, entries **MUST** be tagged with the project so concurrent chats do not collide.

## 12. Skills

`Skills/` at the storage root is the **single** behavior library.

| Kind | Location |
| --- | --- |
| Skill | `Skills/<skill-name>/` ([agentskills.io](https://agentskills.io/specification)) |
| PABS pack | `Skills/<packId>.pabs/` |

- One home per entry. Scope is metadata (`global`, `persona:<line>`, or `project:<path>`), not folder location. There **MUST NOT** be persona or project `Skills/` folders.
- The shared storage root is canonical. `SKILL.md` is the portable core (capability language, not one platform’s tool names). Platform mechanics **MUST** go in `references/platform-<platform>.md`.
- Each skill **MUST** declare `metadata.version` as `x.y` and **MUST** bump that version on every change. `metadata.portability` **MUST** be `core` or `platform`. `metadata.platforms` **SHOULD** be a comma-separated list of platform ids. `metadata.scope` **MUST** be `global`, `persona:<line>`, or `project:<path>`.
- Platform-only skills **SHOULD** live in the same `Skills/<skill-name>/` tree with `metadata.portability: platform`. `Skills/_platform/<Platform>/` **MUST** be used only when overriding a core skill.
- Inbound PABS packs **MUST** be filed as `Skills/<packId>.pabs/` (pinned version), **read-only**. Record source, version, and hash in `Setup/SYNC-LOG.md`.
- Closure: name the skill version and sources treated as authoritative. Attestation line on outputs: `ran with skill <name> v<N> on project <project> (<date>, <platform>)`.

A global startup skill, if present, **MUST** tell the agent to load `references/platform-<platform>.md` if present, rescan from `pac.manifest.yaml`, and follow the root `AGENTS.md` start order (the skill **MUST NOT** restate that order).

One agent **MUST** be the designated skill sync owner. Name that owner at the top of `Setup/SYNC-LOG.md` by `participant_id`. Only that agent syncs skills and writes `Setup/SYNC-LOG.md`. Other agents **MUST** propose skill changes, not apply them. Lines in `Setup/SYNC-LOG.md` **MUST** use:

```text
- <YYYY-MM-DD> | <platform> | <skill> | <version> | <sha256 (folder)> | <who>
```

under ``## Published to `<Storage>` `` and `## Syncs`.

`<sha256 (folder)>` **MUST** be the **folder digest** of that skill or pack folder, computed as follows so the value is deterministic across platforms:

1. Recurse through the folder and take every regular file (do not hash directory entries themselves; do not follow symbolic links).
2. For each file, compute the lowercase hexadecimal SHA-256 of its raw bytes.
3. Form one UTF-8 line per file: `<sha256-hex>  <posix-relative-path>` — lowercase hex digest, two ASCII spaces, then the path relative to the folder root using `/` separators and no leading `./`. Terminate every line with a single newline (`\n`), including the last line.
4. Sort those lines lexicographically by `<posix-relative-path>` (Unicode code-point order of the path string).
5. The folder digest is the lowercase hexadecimal SHA-256 of the UTF-8 encoding of that concatenated manifest. An empty folder (no files) hashes the empty byte string.

Record that digest in both the ``## Published to `<Storage>` `` and `## Syncs` lines for the same skill version.

## 13. Shared work patterns

Root `AGENTS.md` **MUST** put these ten patterns in force:

1. **Rescan every session** — live storage-root state is source of truth.
2. **Workspace boundary** — project files only under the folder named by `pac.manifest.yaml` `projects.root` (default `Projects/`).
3. **Archive-before-replace** — archive the live file into the unit’s `Archive/` as `<Basename>_<YYYY-MM-DD>_<note>.<ext>` before replacing. Nested files prefix the sub-path joined with `_`. `Archive/` exists only at a unit root (storage root, `Skills/`, each `Personas/<line>/`, each project root). Try a **move** into `Archive/` (or copy-then-update-in-place) first. If the connector refuses the move or in-place update: copy into `Archive/`, write the replacement as a **new** file at the original path, then trash the old original once the owner approves, or ask the owner to trash it by exact name and path. **Report the duplicate as open until it is trashed.** Never silently leave duplicates. An agent trashes a prior version only with the owner’s approval (approved-trash). Agents **MUST NOT** use a `_ToTrash` sidecar folder or filename convention.
4. **Source of truth** — common practices live in root `AGENTS.md`; platform-specific practice in `AGENTS.<Platform>.md`; project-specific practice in that project’s `AGENTS.md`. Platform UI instruction fields are short adapters only; they hold no standing rules.
5. **Edit scope: framework vs. project requests** — acting on a **project** request: propose framework edits; do not apply them without owner permission. Acting on a **framework** request from the owner: edit the framework files that request covers without further permission. Rule 3 still applies. Framework means everything outside `projects.root`, plus each project’s `AGENTS.md`.
6. **Precedence** — root `AGENTS.md` > `USER.md` directives > platform adapter > project `AGENTS.md` > persona.
7. **No assumed cross-project memory** — always read the current tree.
8. **Local / platform memory is disposable** — housekeeping only. If losing it would change how you work, it belongs in storage-root files.
9. **Platform neutrality** of `AGENTS.md` and project `AGENTS.md` (no tool, connector, app, or platform names or mechanics). Platform practice stays in `AGENTS.<Platform>.md`.
10. **Project sovereignty** — a project’s files describe only that project, as if no other project exists. Projects **MUST NOT** reference other projects by name or content.

### 13.1 File names and formats

Root `AGENTS.md` **MUST** also state:

- Forbidden in file names: `:`, `\`, `/`, `*`, `?`, `"`, `<`, `>`, `|`, leading or trailing space, trailing dot.
- Times as `HHMM`. Prefer hyphens or underscores.
- Durable text is Markdown or YAML.
- Native cloud office documents, if used, are live working files only. Export to open formats (`.docx` / `.xlsx` / `.pptx`) when the share travels. Do not keep a parallel live copy of the same working file.

## 14. Platform adapters

The core spec is platform-neutral.

A platform adapter (`AGENTS.<Platform>.md`) **MUST**:

1. Name `participant_id` and `participant_name` from this participant’s `roster.csv` row, so the agent can verify that row per §3.1.
2. Name the PAC root (`pac.manifest.yaml` `root.folderName`, mounted or shared via the storage provider).
3. Defer to root `AGENTS.md` for start order and precedence.
4. When this participant has a persona, name that persona and name the persona’s designated `MEMORY.md` writer as that persona’s **platform binding**, not the human PAC owner.

It **MUST NOT** store standing rules, file ids, or secrets.

The product pointer field (instructions, description, or join command) **MUST** state `participant_id` alongside `participant_name`. It **MUST** include `Persona:` only when that participant has a persona.

Each platform **MAY** provide:

- `AGENTS.<Platform>.md` at the storage root
- `Setup/SETUP.<Platform>.md` for humans

Setup-guide identities **MUST** be resolved from `roster.csv` by `participant_id` (`participant_name`, `share_identity`, `platform`, `role`). The share root **MUST** be read from `pac.manifest.yaml` (`root.folderName`). The projects folder **MUST** be read from `pac.manifest.yaml` `projects.root` (default `Projects/`). Setup guides **MUST NOT** hardcode accounts or identities.

Informative adapter text and vendor workarounds live under [`adapters/`](adapters/). They are not part of this core contract.

Cloud or hosted agents that cannot mount the shared storage root **MUST** receive project practice only through the launch brief. They **MUST NOT** be granted storage credentials for the shared root unless the owner explicitly provisions a work identity on the roster.

### 14.1 Setup guide shape

Each `Setup/SETUP.<Platform>.md` **SHOULD** be a quick reference with this shape:

1. Title plus a blockquote: purpose, `<share root>` defined as `pac.manifest.yaml` `root.folderName`.
2. **Prerequisites**: the platform, and that `<share root>/` is owned by the roster owner and shared with this participant’s `share_identity`. The platform works as that work identity only. Lookup tables **MUST** resolve this participant by `participant_id`.
3. **Steps**, four of them:
   1. **Share or mount the workspace root** so `<share root>` is visible to the work identity.
   2. **Register a participant row** in `roster.csv` (required, owner-edited). Columns: `participant_id,participant_name,type,platform,share_identity,owner,role`.
   3. **Configure the minimal platform adapter** (`AGENTS.<Platform>.md` and the platform’s pointer field). The pointer **MUST** state `participant_id` and `participant_name`, and `Persona:` only when that participant has a persona.
   4. **Verify** — in **one fresh session**, run three sequential checks in order and stop at the first failure:
      1. **Join and start chain.** Follow the start order in §6. Pass: start order is followed, including the `roster.csv` read after the `pac.manifest.yaml` rescan; precedence is root > `USER.md` > platform > project > persona; this `participant_id` is on `roster.csv`; the replace rule is archive-before-replace (§13 rule 3).
      2. **Persona and project context.** Confirm persona files (if any) and summarize `<projects.root>/<project>/` (including key facts from `project.yaml`) and the git repository named in `project.yaml` `repo`. If `repo` is `null`, say so; if the repository cannot be accessed, report the exact reason rather than guessing.
      3. **Reversible write and cleanup.** Create a dated smoke-test file in `<share root>/Archive`, then trash it. If trash is refused, the owner trashes it. Then, without editing any live file, copy `AGENTS.<Platform>.md` into `Archive/` with a dated name and trash the copy. State the rule 3 fallback for replacing a live file. Smoke-test files created for this check **MAY** be trashed by the agent; that is the test-only exception to approved-trash.
4. **Notes** for platform-specific limits (informative).

The copy-ready template is [`templates/Setup/SETUP.platform.template.md`](templates/Setup/SETUP.platform.template.md).

## 15. Relationship to PABS

| PABS concept | PASW |
| --- | --- |
| `{userDatastore}` | `<projects.root>/<project>/` (default `Projects/<project>/`) |
| `{agentWorkspace}` | Agent-local scratch; not on the shared storage root; deleted after the run |
| Pack instance `{packId}.pabs/` | Filed in `Skills/<packId>.pabs/` (pinned, read-only) |
| Execution closure | Name project `AGENTS.md`, skill + version, and input files before a run |

Platforms **MAY** materialize runtime-local `SOUL.md` / `AGENTS.md` / `USER.md` / `MEMORY.md` for a commissioned employee. That is **platform projection** of a forged agent, not the PASW tree. Do not conflate a runtime home directory with the PASW storage root.

PABS alignment on a PASW share is **lightweight**: inbound packs are filed in `Skills/` as `{packId}.pabs/` (pinned version, read-only). `pac.manifest.yaml` `behaviors.items` **MAY** index them with `kind: pabs-pack`.

Two homes for a pack:

| Home | Role |
| --- | --- |
| Distribution repo (`README.md` + `{packId}.pabs/`) | Published product. Authors ship here. |
| `Skills/<packId>.pabs/` on a PASW root | Read-only execution copy for that PAC. This copy is authoritative during a PASW run. |

Worked example: [`../examples/hello-world-in-pasw/README.md`](../examples/hello-world-in-pasw/README.md).

## 16. Version

PASW specification v0.1. Wire schema version for `pac.manifest.yaml` and `project.yaml` is `pacVersion` `"0.1"` as declared in [`schemas/`](schemas/).
