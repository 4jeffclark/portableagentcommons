# PASW specification v0.2

Portable Agent Shared Workspace (PASW) is the Portable Agent Commons member standard for a **shared workspace** used by hosted agents, private agents, and humans. Extension: `.pasw`. A workspace **MAY** be one person's workspace or a project/team workspace that several humans share, each bringing agents from the platforms they already use.

After this document, the agent **MUST** read the **Reference access and provenance** and **Specification orientation** sections of the PAC specification at <https://github.com/4jeffclark/portableagentcommons/tree/v0.2.2> (`SPEC.md`), unless this session has already read them. Those sections are the single source of the shared access, provenance, and orientation rules.

This document is the **normative** PASW contract. A copy-ready starter kit lives under [`templates/`](templates/). Adapter templates and examples (user-authored prompt and configuration entry points) live under [`adapters/`](adapters/). Machine contracts: [`schemas/pasw.manifest.schema.json`](schemas/pasw.manifest.schema.json), [`schemas/project.schema.json`](schemas/project.schema.json), and [`schemas/roster.schema.json`](schemas/roster.schema.json).

## Conventions

The key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** in this document are to be interpreted as described in [RFC 2119](https://datatracker.ietf.org/doc/html/rfc2119).

Illustrative names in this document (`example-workspace.pasw`, `example-project`, `owner-example.example-bot`) are placeholders. They are not live instances.

## 1. What PASW is

PASW is a **shared storage root** that agents and humans treat as the durable work tree for one workspace.

**PAC** is the namespace, discovery, and composition layer (member standards, Multi-PAC, and optional archive packaging; see [`../SPEC.md`](../SPEC.md)). **PASW** is this workspace contract. A live storage root **MUST** use a folder display name ending in `.pasw` (for example `example-workspace.pasw`). Archive files are `.pac.zip`, `.pac.gz`, or `.pacx`.

A PASW instance:

- **MUST** be addressable as a single storage root (cloud drive folder, synced folder, local filesystem directory, or a tree in a git or object store).
- **MUST** hold the canonical root files in §4 at that storage root.
- **MAY** travel alone (copied or published as its own tree) or as a PAC unit (see §1.1).
- **MUST** use a storage-root display name ending in `.pasw` (for example `example-workspace.pasw`). That name is a folder, not a PAC archive file.

The workspace display name in `pasw.manifest.json` is `name`. The storage root is the folder that contains `pasw.manifest.json`. When declared as an inline PAC unit, that folder **MUST** be the path in `units[].path`.

PASW is the shared storage root where hosted Persona lines, skills, optionally installed PABS packs, and project trees live when several humans and their agents work together. A workspace **MAY** host live persona lines and their participants' instance state with an empty `projects.root`. A sibling PABS unit **MAY** also be composed in the same PAC (see §12).

### 1.1 Transmission and joining via a PAC

A PASW unit in a PAC (`pac.manifest.json` `units[]` with `standard: "pasw"`) has two orthogonal axes:

1. **Delivery form** (`source`): `"inline"` (literal bundled copy) or `"uri"` (pointer to an already-live workspace).
2. **Access mode** (`access`): `"ro"` or `"rw"`. Effective access follows [`../SPEC.md#mount-modes`](../SPEC.md#mount-modes).

| Delivery form | Access | Behavior |
| --- | --- | --- |
| Literal (`source: "inline"`) | `ro` | Inspect or review the bundled workspace snapshot. The agent **MUST NOT** write that snapshot. |
| Literal (`source: "inline"`) | `rw` | Unpack (materialize) an independent writable copy into this participant's own storage root. Edits **MUST NOT** affect the sender's original. Typical uses: migration, backup restore, template handoff. |
| Pointer / Join (`source: "uri"`) | `ro` | Join the already-live shared PASW as a read-only observer or auditor. The agent **MUST** verify `participant_id` on `roster.csv` (§3.2). |
| Pointer / Join (`source: "uri"`) | `rw` | Join the already-live shared PASW as an active collaborator. The agent **MUST** verify `participant_id` on `roster.csv` (§3.2). |

A PASW whose content is bundled in a PAC **MUST** use `source: "inline"`. A `source: "uri"` PASW unit **MUST** refer to an already-live workspace.

On mount, a PAC **MUST NOT** mutate a co-packaged PASW. Sibling PAC units (for example a `pabs` or `persona` unit declared beside a `pasw` unit in the same `pac.manifest.json`) **MUST** compose at session level by default. Permanently installing or importing a sibling unit into this workspace's `Skills/` or `Personas/` **MUST** happen only when the user explicitly requests it, and **MUST** record a `Setup/SYNC-LOG.md` entry (§12).

## 2. Storage

PASW is defined over **any shared storage root**. Access **MUST** be granted with the storage provider’s native sharing or ACL mechanism (share a folder, grant a role, mount a volume, or clone a repository). Agents **MUST** work as the work identity named for them in `roster.csv` (`share_identity`).

The shared storage root is the **only** work tree for PASW files. Agents **MUST NOT** write PASW artifacts to a private home directory, a personal drive root, or any other tree and treat that copy as canonical.

Google Drive is one storage-binding example ([`adapters/google-drive.md`](adapters/google-drive.md)). Other providers **MAY** publish bindings under [`adapters/`](adapters/).

Exact permission roles (viewer, commenter, editor, manager), group versus individual ACLs, and account identifiers are storage-provider concerns.

## 3. Access and roster

Formal per-project binding is **not** required inside one workspace. Access is compartmentalized by making additional PASW workspaces and adding participants to them.

A participant is either on `roster.csv` or not a member of this workspace. There is **no** guest role, project-only briefing, or partial-share contract. Sharing one project folder with a non-member does **not** make that person or agent a PASW participant.

Everyone on the workspace roster **MUST** be entitled to access **all** projects in that workspace. Agent-side controls (persona, role, and the request) decide which projects an agent actually works in.

`project` is a **working focus**, not an access wall. A platform adapter or join command **MAY** name a usual project; that **MUST NOT** be treated as an access limit.

Project files remain sovereign: they **MUST NOT** be rewritten to name other projects.

`sensitivity: private` on a project under `access.scope: whole-workspace` is an **agent-behavior rule**, not an access-control boundary. Every roster participant may open that project folder. Agents **MUST NOT** copy facts from a `private` project into `USER.md`, another project, or persona files that serve other work.

### 3.1 PASW Owner

Every workspace **MUST** have exactly one **PASW Owner**: the storage-root owner who governs `roster.csv`, sharing, trashing, and framework edits. A mounted workspace **MAY** be owned by another person or team than the agents working in the current session.

`USER.md` at the storage root is that PASW Owner’s profile and applies workspace-wide. A workspace **MAY** include multiple Human rows. Each collaborating human **MAY** bring agents on the platforms they already use; those agent rows **MUST** set `owner` to that human’s `participant_id`.

The PASW Owner row on `roster.csv` **MUST** be encoded as:

- `type` is `Human`
- `owner` is empty
- `role` is exactly `PASW Owner`

The roster **MUST** contain exactly one such row. Empty `owner` is allowed only on that row. Collaborating Human rows **MUST** set `owner` to the PASW Owner’s `participant_id`.

### 3.2 `roster.csv`

The storage root **MUST** hold `roster.csv`. That file is the access record. The PASW Owner **MUST** maintain it; agents **MUST** read it in the start order (§6) and **MUST NOT** edit it unless the PASW Owner explicitly asks. If this participant’s `participant_id` is not on `roster.csv`, the agent **MUST** stop: it is not a member of this workspace.

The header **MUST** be exactly these seven columns, in this order:

```text
participant_id,participant_name,type,platform,share_identity,owner,role
```

| Column | Meaning |
| --- | --- |
| `participant_id` | Deterministic lookup key for this participant on this workspace (§3.2.3). Immutable once assigned. |
| `participant_name` | Display name |
| `type` | Participant kind (§3.2.1) |
| `platform` | How this participant reaches the share (§3.2.2) |
| `share_identity` | Work identity used on the share |
| `owner` | Owning `participant_id` (empty only on the PASW Owner row; see §3.1) |
| `role` | What this participant is for on the workspace (`PASW Owner` only on the PASW Owner row) |

`persona_line`, `instance_id`, `status`, `notes`, and `project` **MUST NOT** appear as roster columns. Persona line folders under `Personas/` are not roster fields; do not conflate them with platform installation ids.

Every required cell other than `owner` **MUST** be non-empty. `participant_id` values **MUST** be unique. Every non-empty `owner` value **MUST** equal a `participant_id` present in the same file.

Participant lookup in setup guides and platform adapters **MUST** key on `participant_id`. `platform` **MUST NOT** be used as the lookup key: several rows **MAY** share a platform.

#### 3.2.1 `type` values

Normative vocabulary:

| Value | Meaning |
| --- | --- |
| `Human` | A person |
| `Agent-Team` | A multi-agent bot installation |
| `Agent` | A single agent surface (project chat, IDE, desktop client) |

Additional `type` tokens **MAY** be used when a participant does not fit those three; they **SHOULD** be stable ids.

#### 3.2.2 `platform` vocabulary

Recommended vocabulary (extensible). Each value is a single `participant_id` segment (`^[a-z0-9-]+$`):

| Value | Typical surface |
| --- | --- |
| `human` | The PASW Owner or invited person |
| `grokbot` | Multi-agent bot platform |
| `grokbuild` | IDE / desktop client |
| `grokweb` | Project-scoped chat platform. One row per owner by default |
| `geminiweb` | Project-scoped chat platform. One row per owner by default |
| `geminiconsumeragent` | Consumer Gemini Agent tab. One row per owner by default. Distinct from Workspace / business Gemini products |
| `teamfoundry` | TeamFoundry platform agents. Instance segment is `<line>-<NNN>` |

Other platform ids **MAY** be used. They **SHOULD** match the ids listed under `platforms` in `pasw.manifest.json` when that list is present. When `platforms` is present, every non-Human roster `platform` **MUST** appear in that list. Platform ids **MUST** match `^[a-z0-9-]+$`.

#### 3.2.3 `participant_id` grammar

`.` is reserved as the **segment delimiter**. Every segment **MUST** match `^[a-z0-9-]+$` (lowercase ASCII letters, digits, hyphens). `participant_id` **MUST NOT** contain uppercase letters, underscores, empty segments, or any character other than `a-z`, `0-9`, `-`, and `.` as the delimiter.

| Kind | Segments | Form | When |
| --- | --- | --- | --- |
| Human | 1 | `<human>` | Every Human row |
| Agent | 2 | `<owner>.<platform>` | A singleton agent on that platform |
| Agent | 3 | `<owner>.<platform>.<instance>` | A named agent, or an additional agent on a platform that already has a participant |

**Human (1 segment).** Examples: `owner-example`, `jane-doe`.

**Agent (2 or 3 segments).** This form applies to `Agent`, `Agent-Team`, and any additional non-Human `type` token.

- Segment 1 (`<owner>`) **MUST** equal that row’s `owner` column.
- Segment 2 (`<platform>`) **MUST** equal that row’s `platform` column.
- A singleton **MAY** use two segments (`<owner>.<platform>`).
- A named agent, or a second (or later) agent on the same platform, **MUST** use three segments (`<owner>.<platform>.<instance>`). Instance tokens **MUST** be unique among three-segment ids for that owner and platform.
- A two-segment id and a three-segment id **MAY** coexist for the same owner and platform. The two-segment id is **not** renamed when another agent joins.

**Once assigned, a `participant_id` is immutable and is never renamed.** Adding a second agent on the same platform **MUST NOT** require changing the first agent’s id. The new agent takes a three-segment id.

Examples:

| Form | Example |
| --- | --- |
| Singleton on the platform | `owner-example.grokbuild`, `owner-example.grokweb`, `owner-example.geminiweb`, `owner-example.geminiconsumeragent`, `jane-doe.grokweb` |
| Named or additional agents | `owner-example.grokbot.assistant`, `owner-example.teamfoundry.morgan-001`, `owner-example.teamfoundry.morgan-002` |

Persona instance folders are `Personas/<line>/<participant_id>/`. They are not roster fields. Do not put a persona line id in `participant_id`.

Illustrative rows (not a live roster):

```text
participant_id,participant_name,type,platform,share_identity,owner,role
owner-example,Owner,Human,human,owner@example.com,,PASW Owner
jane-doe,Jane Doe,Human,human,jane@example.com,owner-example,Collaborator
owner-example.grokbuild,Grok Build,Agent,grokbuild,owner@example.com,owner-example,Desktop agent on the owner's workstation
owner-example.grokweb,Grok Web,Agent,grokweb,assistant@example.com,owner-example,Project chat
owner-example.geminiweb,Gemini Web,Agent,geminiweb,owner@example.com,owner-example,Project chat
owner-example.geminiconsumeragent,Gemini Consumer Agent,Agent,geminiconsumeragent,owner@example.com,owner-example,Consumer agent tab
owner-example.grokbot.assistant,Assistant,Agent-Team,grokbot,assistant@example.com,owner-example,Lead
owner-example.teamfoundry.morgan-001,Morgan 001,Agent,teamfoundry,morgan-001@example.com,owner-example,Line Morgan instance 001
owner-example.teamfoundry.morgan-002,Morgan 002,Agent,teamfoundry,morgan-002@example.com,owner-example,Line Morgan instance 002
jane-doe.grokweb,Jane Grok Web,Agent,grokweb,jane@example.com,jane-doe,Project chat on Jane's subscription
```

### 3.3 Operating workflow

The PASW Owner edits the roster. Each human collaborator’s agents then read `roster.csv` and receive an adapter pointer for their own row. The pointer **MUST** state `participant_id` for that row, and the workspace root as the folder that holds `roster.csv`. If that participant uses a persona, the pointer **MUST** also state `Persona: <line>`. The instance state path is then deterministic: `Personas/<line>/<participant_id>/`. Agents **MUST** verify their own row on `roster.csv` by `participant_id`.

workspace-wide access is the default: `pasw.manifest.json` **MUST** declare `access.scope: whole-workspace` and `access.roster: roster.csv`.

### 3.4 PAC sovereignty

An agent that belongs to more than one PAC **MUST** keep each PAC’s content, files, and memory strictly inside that PAC. The agent **MUST NOT** silently carry or reference facts learned in one PAC while working in another. A collaborator **MAY** mount this PAC while leaving private persona and project PACs unmounted.

When cross-PAC context would help the current request, the agent **MUST** offer the PASW Owner the ability to explicitly override this rule for that request, and **MUST NOT** apply the override unless the PASW Owner consents.

Multi-PAC session rules (mount modes, symbol union, precedence, and sovereignty) are defined in [`../SPEC.md#multi-pac-session-rules`](../SPEC.md#multi-pac-session-rules). The session adapter is [`../SPEC.md#session-adapter`](../SPEC.md#session-adapter).

## 4. Root layout

The storage root **MUST** contain:

```text
<storage root>/                 ← folder that holds pasw.manifest.json
├── pasw.manifest.json           ← workspace index
├── roster.csv                  ← workspace roster (access)
├── AGENTS.md                   ← common contract (all agents, all projects)
├── USER.md                     ← PASW Owner profile (applies workspace-wide)
├── AGENTS.<Platform>.md        ← optional; only when a platform has PAC-level tool or connector constraints
├── Setup/                      ← SETUP.<Platform>.md, SYNC-LOG.md
├── Archive/                    ← history of replaced global files
├── Personas/                   ← Personas/AGENTS.md + line folders and per-participant instance state
├── Skills/                     ← single behavior library (skills and PABS packs)
├── Templates/                  ← project.json
└── <projects.root>/            ← durable per-project user data (default Projects/; MAY be empty)
```

Required at the storage root: `AGENTS.md`, `USER.md`, `Archive/`, `Skills/`, `pasw.manifest.json`, and `roster.csv`.

There **MUST NOT** be a directory named `platform/` or `project/` at the storage root. There **MUST NOT** be a `_ToTrash` folder or filename anywhere in the tree. Platform practice **MUST** live in files `AGENTS.<Platform>.md` beside the common `AGENTS.md`, and only when that platform has PAC-level tool or connector constraints. Human setup notes **MUST** live under `Setup/`, not at the storage root. Project trees **MUST** live under the folder named by `pasw.manifest.json` `projects.root` (default `Projects/`; a trailing slash is optional) when any exist. Persona trees **MUST** live under `Personas/`.

That projects folder **MAY** be empty (zero project trees). A workspace **MAY** exist only to host live persona lines and their participants' instance state. Implementations **MUST** accept an empty `projects.root` folder and a missing `projects.root` folder as the same case. When present, that folder **MAY** contain **container** folders (grouping folders with no `AGENTS.md` of their own) and **project** folders (folders with the project skeleton in §9). Custom names such as `ProjectsDataStores/` are conformant when declared as `projects.root`.

Forbidden in file names: `:`, `\`, `/`, `*`, `?`, `"`, `<`, `>`, `|`, leading or trailing space, trailing dot.

## 5. Workspace index (`pasw.manifest.json`)

`pasw.manifest.json` is the workspace descriptor at the storage root. For a PASW workspace it **MUST** have `kind: pasw-workspace` and validate against [`schemas/pasw.manifest.schema.json`](schemas/pasw.manifest.schema.json).

Agents **MUST** start by rescanning from it. Paths in it **MUST** be relative to the storage root.

Required fields for `kind: pasw-workspace`:

| Field | Role |
| --- | --- |
| `paswVersion` | Wire schema version for this file (`"0.2"` for this specification) |
| `kind` | `pasw-workspace` |
| `name` | Workspace display name |
| `projects.root` | Folder at the storage root that holds project trees when any exist (default `Projects/` when a live tree uses that name). The folder **MAY** be empty |
| `access.scope` | `whole-workspace` |
| `access.roster` | `roster.csv` |

Optional:

| Field | Role |
| --- | --- |
| `platforms` | List of platform ids used on this workspace. When present, every non-Human roster `platform` **MUST** appear in this list |

`pasw.manifest.json` **MUST NOT** be the access roster and **MUST NOT** list per-project bindings, persona instances, folder inventories, or restatements of `AGENTS.md`. Access **MUST** be declared as:

```json
"access": {
  "roster": "roster.csv",
  "scope": "whole-workspace"
}
```

`projects.root` **MUST** be treated as `Projects` when the field is omitted from the manifest. Implementations **MUST** accept both the default `Projects/` and a custom folder name declared in that field. An empty or missing folder at that path is valid.

A copy-ready file is [`templates/pasw.manifest.json`](templates/pasw.manifest.json).

## 6. Start order

Root `AGENTS.md` **MUST** state this start order (platform-neutral), except for step 3, which is **SHOULD** for 0.2. A workspace without step 3 remains valid.

1. Rescan the storage root (start from `pasw.manifest.json`). Do not reuse file ids or paths from a prior session.
2. Read `roster.csv`. Look up this participant by `participant_id`. If that id is not on the roster, stop: this agent is not a member of this workspace. Every project in this storage root is open to every participant on the roster; persona, role, and the request decide which projects to work in.
3. Learn the PASW standard from the repository tree linked in this step, starting with `pasw/SPEC.md` (skip if read this session), and interpret this workspace according to that specification ([Reference access and provenance](../SPEC.md#reference-access-and-provenance), [Specification orientation](../SPEC.md#specification-orientation)).
4. Read the common `AGENTS.md`, then `USER.md`.
5. Read the matching `AGENTS.<Platform>.md` if it exists.
6. If the agent has a persona: read `Personas/AGENTS.md`, then the line `Personas/<line>/persona.manifest.json` → `SOUL.md` → `IDENTITY.md`, then the instance `Personas/<line>/<participant_id>/MEMORY.md` (**only** in 1:1 chats and routines; never group rooms; this skip rule does **not** apply to project `MEMORY.md`) → `memory/` for today and yesterday (`memory/YYYY-MM-DD.md`). Optional `REQUISITIONS.md` for personas that take a work queue.
7. For each project the agent works in, read that project-root `AGENTS.md` (if present), then that project’s `MEMORY.md` if present, and note skills in `Skills/` whose scope covers this persona line or those projects. If `project.json` `sensitivity` is `private`, keep facts from that project inside that folder (agent-behavior rule, not an access wall). When `projects.root` contains no project trees, this step has no project folders to read.
8. Apply precedence (§7), then do the requested work (archive-before-replace, workspace boundary, edit-scope).

## 7. Precedence

Root `AGENTS.md` **MUST** state this order:

**root (this common `AGENTS.md`) > `USER.md` directives > platform (platform limits) > project > persona**

| Layer | Wins on |
| --- | --- |
| Root `AGENTS.md` | Shared work patterns: rescan, archive-before-replace, workspace boundary, irreversible-action approval, PAC sovereignty, identity of the share |
| `USER.md` | PASW Owner preferences and **additional** approval gates only. Never the sole home of the core irreversible-action gate |
| `AGENTS.<Platform>.md` | Optional PAC-level tool or connector constraints for that platform |
| Project-root `AGENTS.md` | What to do for that project (may add or specialize; may state a deliberate exception to common practice) |
| Persona (`SOUL.md` and related) | How (voice, style) only. A persona never overrides project rules, approval gates, or safety |
| A cloned git repository's `AGENTS.md` / host rule files | Code conventions inside that repository. This context chain **MUST** win on any conflict with those files |

A product pointer field **MUST** name `participant_id` for this participant and which PAC to start in, then **MUST** say to read the root `AGENTS.md` and follow its start order and precedence. If that participant uses a persona, it **MUST** name `Persona: <line>`. It **MUST NOT** bind the agent to one project path as an access limit. A chat’s **usual** project **MAY** be named as working focus; that **MUST NOT** become the long-term store of rules.

Root `AGENTS.md` and each project `AGENTS.md` **MUST NOT** name specific AI platforms, tool names, or connector names. Platform practice **MUST** stay in `AGENTS.<Platform>.md` when that file exists.

Projects **MUST NOT** reference other projects by name or content.

## 8. `USER.md`

The storage root **MUST** hold one shared profile: the PASW Owner’s `USER.md`. That file applies workspace-wide. Collaborating humans on `roster.csv` do not get separate profile files.

`USER.md` **SHOULD**:

- Record dated **active** / **superseded** directives
- Record stable preferences and communication style
- Record **additional** approval gates the PASW Owner wants on top of root `AGENTS.md`
- Stay near a budget of about 4,000 characters
- Be changed only with the PASW Owner’s approval

`USER.md` **MUST NOT** be the sole home of the core irreversible-action approval gate. That gate lives in root `AGENTS.md` (§13).

The shared storage root is the record; disposable bot memory is not. Health-sensitive or other private facts **MUST** stay in the relevant **project** folder, not in `USER.md`.

Do not copy a live `USER.md` into a public repository.

## 9. Projects

`pasw.manifest.json` `projects.root` names the durable **user datastore** analogue used with PABS principles (default `Projects/`). A workspace **MAY** have zero project trees under that folder; that case is valid. Hosted persona lines and instance state do not require a project folder.

When project trees exist:

- One folder per project. A folder **MAY** be a **container** of projects (a grouping folder with no `AGENTS.md` of its own) or a **project** (a folder with the project skeleton).
- A project folder **MUST** include `project.json`, `AGENTS.md`, and `Archive/`. It **MAY** include `Reference/` for third-party read-only material. `MEMORY.md` **MAY** record project-scoped durable notes. When present, agents **SHOULD** read project `MEMORY.md` after that project’s `AGENTS.md`. Project memory is append-only, stays inside that project, and is distinct from persona `MEMORY.md`.
- `sensitivity: private` means facts from that project **MUST** stay in that project folder. This is an agent-behavior rule under whole-workspace access, not an access-control boundary. Agents **MUST NOT** copy private project facts into `USER.md`, another project, or persona files that serve other work.
- Each project’s `project.json` **MUST** validate against [`schemas/project.schema.json`](schemas/project.schema.json). Required fields: `title`, `sensitivity` (`standard` or `private`), and `repos` (an array of `https://` URLs; empty when the project has none).
- `repos` is a **cross-reference**. Each entry **MUST** be a full `https://` URL. That URL is the identity of the git repository; it **MUST** match a `standard: "repo"` unit in the containing PAC when a PAC manifest is available (see [`../SPEC.md#git-repository-units`](../SPEC.md#git-repository-units)). Setup-guide verification check 2 (Project and repos) relies on it.
- For compatibility, a descriptor **MAY** use the singular `repo` field instead of `repos`: `null` is equivalent to `repos: []`, and an `https://` URL is equivalent to a one-element `repos` list. An `owner/repo` slug **MUST** be migrated to an `https://` URL in `repos`. A descriptor **MUST NOT** declare both `repo` and `repos`.
- Git versions the code. This project folder holds the collaboration around it. Agents **MUST NOT** copy repository contents into this workspace, and **MUST NOT** commit PASW content into a repository unless the user explicitly exports it.
- A repository's own `AGENTS.md` and host rule files govern code conventions inside that clone. This specification's context chain (§7) governs agent behaviour and **MUST** win on any conflict.
- Only **final** outputs **MUST** be written there. Scratch belongs in the agent’s own environment, never on the shared storage root, and **MUST** be deleted after the run (same split as PABS `{userDatastore}` vs `{agentWorkspace}`).
- A project’s files **MUST** describe only that project. Do not rewrite them to name other projects.
- Project work **MUST** follow root `AGENTS.md` and that project’s `AGENTS.md`. Only roster members work in the workspace (§3).
- There **MUST NOT** be a `Skills/` folder inside a project tree.

## 10. Personas

PASW composes the Persona member standard ([`../persona/SPEC.md`](../persona/SPEC.md)) for multi-participant workspaces.

Each `Personas/<line>/` folder **MUST** be a valid Persona unit: `persona.manifest.json`, `SOUL.md`, and `IDENTITY.md`. Optional line-level bundled memory files follow that specification. `Personas/AGENTS.md` holds PASW start-order and memory-loading rules for this workspace. It **SHOULD** open its persona start list with the Persona specification orientation instruction ([`../persona/SPEC.md`](../persona/SPEC.md) §10). A hosted `Personas/<line>/` folder **MUST NOT** contain `AGENTS.md`.

PASW adds a per-participant **instance-state overlay**. Each `Personas/<line>/<participant_id>/` folder holds instance state for that one `participant_id`. That participant is the **sole writer** of that folder.

`<line>.<NNN>` is **not** a PASW instance-folder convention.

Binding an agent to a workspace and persona is done on the client or agent side. The adapter pointer **MUST** name `participant_id`, the workspace root, and `Persona: <line>` only when that participant has a persona. Membership, platform, owner, and role live in `roster.csv`. Access scope is `pasw.manifest.json` `access.scope: whole-workspace`. The instance state path is deterministic: `Personas/<line>/<participant_id>/`.

| Path | Role |
| --- | --- |
| `Personas/<line>/persona.manifest.json` | Persona unit index ([`../persona/SPEC.md`](../persona/SPEC.md)) |
| `Personas/<line>/SOUL.md` | Persona, tone, values, boundaries (PASW Owner writes; agent may propose) |
| `Personas/<line>/IDENTITY.md` | Name, vibe, emoji; role title only when no project `AGENTS.md` lists the role |
| `Personas/<line>/Archive/` | Replaced line and instance files |
| `Personas/<line>/<participant_id>/MEMORY.md` | Curated durable lessons (see §11) |
| `Personas/<line>/<participant_id>/memory/YYYY-MM-DD.md` | Daily working notes for that sole writer |
| `Personas/<line>/<participant_id>/REQUISITIONS.md` | Optional request queue (append-only) for personas that take work requests |

Under `Personas/<line>/`, every subdirectory other than `Archive/` and `memory/` **MUST** be named with an exact `participant_id` from `roster.csv`.

**Forbidden** in a persona line folder or instance folder: `AGENTS.md` (the context chain owns that name), `USER.md` (one shared file at the storage root), `BINDING.md`, `TOOLS` / `HEARTBEAT` / `BOOT` / `BOOTSTRAP` (platform matters → `AGENTS.<Platform>.md` or omitted). There **MUST NOT** be a `Skills/` folder under `Personas/`. Persona-scoped skills live in the share library `Skills/` with scope metadata.

A persona instance folder **MUST** contain instance state only: `MEMORY.md`, `memory/`, and optional `REQUISITIONS.md`. Line definition is the Persona unit at `Personas/<line>/`. An instance folder is not an access-control list. Formal per-project binding is not required. The projects folder name comes from `pasw.manifest.json` `projects.root` (default `Projects/`).

Any number of agent participants **MAY** use the same persona line. They share `Personas/<line>/` for the line definition and use distinct `Personas/<line>/<participant_id>/` folders for individual instance state. A persona **MAY** serve several projects.

A standalone `{id}.persona/` unit **MAY** also be composed as a sibling PAC unit (see [`../SPEC.md`](../SPEC.md)). Hosted `Personas/<line>/` folders remain the workspace copy used during PASW runs. Importing a sibling Persona unit into `Personas/` **MUST** follow §1.1 (explicit user request and a `Setup/SYNC-LOG.md` entry).

The owner **MAY** export a hosted line as a snapshot `{id}.persona/` unit for read-only transmission. Export copies the required line files, **MAY** fold in memory the owner chooses, **MUST** set `derivedFrom` on the snapshot manifest, and **MUST** omit every `<participant_id>/` instance folder. Snapshot contract: [`../persona/SPEC.md`](../persona/SPEC.md) §7.

When a PAC persona unit with `source: "uri"` points at this `Personas/<line>/` folder, the session **MUST** load the line files only (`persona.manifest.json`, `SOUL.md`, `IDENTITY.md`, and any line-root `MEMORY.md` / `memory/`). The session **MUST NOT** load or write any `<participant_id>/` instance folder through that persona unit. Instance-folder writes happen only through this PASW unit for the calling `participant_id`. PAC mount composition: [`../SPEC.md#mount-modes`](../SPEC.md#mount-modes). Persona URI rule: [`../persona/SPEC.md`](../persona/SPEC.md) §8.

## 11. Persona instance `MEMORY.md` loading

This section is the 1:1-only / skip-in-group-rooms rule for **persona instance** `MEMORY.md` (`Personas/<line>/<participant_id>/MEMORY.md`). It does **not** apply to project `MEMORY.md`.

From `Personas/AGENTS.md` and the root start order:

- Load persona instance `MEMORY.md` **only in 1:1 chats and routines**, never in group rooms.
- Append-only dated lessons; do not rewrite. Approximate budget ~150 lines; the PASW Owner prunes.
- Single writer: the `participant_id` that owns that folder. Other participants **MUST NOT** write in that folder.
- At start, also read `memory/` **today + yesterday** (`memory/YYYY-MM-DD.md`).
- Daily notes are append-only. For a persona serving several projects, entries **MUST** be tagged with the project so concurrent chats do not collide.

## 12. Skills

`Skills/` at the storage root is the **single** behavior library.

| Kind | Location |
| --- | --- |
| Skill | `Skills/<skill-name>/` ([agentskills.io](https://agentskills.io/specification)) |
| PABS pack (installed) | `Skills/<packId>.pabs/` |
| PABS pack (sibling PAC unit) | Declared in the containing PAC `pac.manifest.json` as a read-only `pabs` unit beside this workspace |

- One home per entry. Scope is metadata (`global`, `persona:<line>`, or `project:<path>`), not folder location. There **MUST NOT** be persona or project `Skills/` folders.
- The shared storage root is canonical. `SKILL.md` is the portable core (capability language, not one platform’s tool names). Platform mechanics **MUST** go in `references/platform-<platform>.md`.
- Each skill **MUST** declare `metadata.version` as `x.y` and **MUST** bump that version on every change. `metadata.portability` **MUST** be `core` or `platform`. `metadata.platforms` **SHOULD** be a comma-separated list of platform ids. `metadata.scope` **MUST** be `global`, `persona:<line>`, or `project:<path>`.
- Platform-only skills **SHOULD** live in the same `Skills/<skill-name>/` tree with `metadata.portability: platform`. `Skills/_platform/<Platform>/` **MUST** be used only when overriding a core skill.
- Inbound PABS packs **MUST** be either (a) filed as `Skills/<packId>.pabs/` (pinned version, **read-only**) on this workspace, or (b) composed as a sibling read-only PABS unit in the same PAC (`pac.manifest.json` `units` entry with `standard: "pabs"` and `access: "ro"`). Both forms are valid. A workspace **MUST NOT** require a pack to exist in both places. Installing a sibling PAC pack into `Skills/` **MUST** follow §1.1 (explicit user request). When a pack is installed under `Skills/`, record source, version, and hash in `Setup/SYNC-LOG.md`. When a pack is only a sibling PAC unit, PASW runs **MAY** bind that unit as the execution copy.
- Closure: name the skill version and sources treated as authoritative. Attestation line on outputs: `ran with skill <name> v<N> on project <project> (<date>, <platform>)`.

A global startup skill, if present, **MUST** tell the agent to load `references/platform-<platform>.md` if present, rescan from `pasw.manifest.json`, and follow the root `AGENTS.md` start order (the skill **MUST NOT** restate that order).

One agent **MUST** be the designated skill sync owner. Name that owner at the top of `Setup/SYNC-LOG.md` by `participant_id`. That id **MUST** be a `participant_id` on `roster.csv`. Only that agent syncs skills and writes `Setup/SYNC-LOG.md`. Other agents **MUST** propose skill changes, not apply them. Lines in `Setup/SYNC-LOG.md` **MUST** use:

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

Root `AGENTS.md` **MUST** put these patterns in force:

1. **Rescan every session** — live storage-root state is source of truth.
2. **Workspace boundary** — project files only under the folder named by `pasw.manifest.json` `projects.root` (default `Projects/`).
3. **Archive-before-replace** — archive the live file into the unit’s `Archive/` as `<Basename>_<YYYY-MM-DD>_<note>.<ext>` before replacing. Nested files prefix the sub-path joined with `_`. `Archive/` exists only at a unit root (storage root, `Skills/`, each `Personas/<line>/`, each project root). Try a **move** into `Archive/` (or copy-then-update-in-place) first. If the connector refuses the move or in-place update: copy into `Archive/`, write the replacement as a **new** file at the original path, then trash the old original once the PASW Owner approves, or ask the PASW Owner to trash it by exact name and path. **Report the duplicate as open until it is trashed.** Never silently leave duplicates. An agent trashes a prior version only with the PASW Owner’s approval (approved-trash). Agents **MUST NOT** use a `_ToTrash` sidecar folder or filename convention.
4. **Source of truth** — common practices live in root `AGENTS.md`; optional platform-specific constraints in `AGENTS.<Platform>.md`; project-specific practice in that project’s `AGENTS.md`. Platform UI instruction fields are short adapters only; they hold no standing rules.
5. **Edit scope: framework vs. project requests** — acting on a **project** request: propose framework edits; do not apply them without PASW Owner permission. Acting on a **framework** request from the PASW Owner: edit the framework files that request covers without further permission. Rule 3 still applies. Framework means everything outside `projects.root`, plus each project’s `AGENTS.md`.
6. **Precedence** — root `AGENTS.md` > `USER.md` directives > platform adapter > project `AGENTS.md` > persona.
7. **No assumed cross-project memory** — always read the current tree.
8. **Local / platform memory is disposable** — housekeeping only. If losing it would change how you work, it belongs in storage-root files.
9. **Platform neutrality** of `AGENTS.md` and project `AGENTS.md` (no tool, connector, app, or platform names or mechanics). Platform practice stays in `AGENTS.<Platform>.md` when that file exists.
10. **Project sovereignty** — a project’s files describe only that project, as if no other project exists. Projects **MUST NOT** reference other projects by name or content.
11. **Irreversible-action approval** — require explicit human approval before trashing, deleting, sending external messages, spending money, or other irreversible actions. This gate lives in root `AGENTS.md`. `USER.md` **MAY** add further gates; it **MUST NOT** be the sole home of this gate.
12. **PAC sovereignty** — keep each PAC’s content, files, and memory inside that PAC. Do not silently carry or reference facts across PACs. When cross-PAC context would help, offer the PASW Owner an explicit override (§3.4).
13. **Reference access and provenance** (**SHOULD** for `0.2`) — verify reach and `ro`/`rw` mode for every referenced resource before use, never substitute past chats or unmounted notes for live or pinned-snapshot reads, and on join (or any gap) report working mode (`full` / `local-only` / `degraded`), sources read, and how to fix any unreachable reference ([Reference access and provenance](../SPEC.md#reference-access-and-provenance)).

### 13.1 File names and formats

Root `AGENTS.md` **MUST** also state:

- Forbidden in file names: `:`, `\`, `/`, `*`, `?`, `"`, `<`, `>`, `|`, leading or trailing space, trailing dot.
- Times as `HHMM`. Prefer hyphens or underscores.
- Durable text is Markdown or JSON. Skill `SKILL.md` front matter follows the Agent Skills specification.
- Native cloud office documents, if used, are live working files only. Export to open formats (`.docx` / `.xlsx` / `.pptx`) when the share travels. Do not keep a parallel live copy of the same working file.

## 14. Platform adapters

The core spec is platform-neutral.

`AGENTS.<Platform>.md` is **strictly optional**. Create it only when a platform has PAC-level tool or connector constraints. It **MUST NOT** contain `participant_id`, `participant_name`, or duplicated standing rules from root `AGENTS.md`.

When present, a platform adapter (`AGENTS.<Platform>.md`) **MUST**:

1. State PAC-level tool or connector constraints for that platform.
2. Defer to root `AGENTS.md` for start order, precedence, irreversible-action approval, and PAC sovereignty.

The product pointer field (instructions, description, or join command) **MUST** state `participant_id`. It **MUST** include `Persona: <line>` only when that participant has a persona. The instance state path is then `Personas/<line>/<participant_id>/`.

Each platform **MAY** provide:

- `AGENTS.<Platform>.md` at the storage root (only for genuine PAC-level constraints)
- `Setup/SETUP.<Platform>.md` for humans

Setup-guide identities **MUST** be resolved from `roster.csv` by `participant_id` (`participant_name`, `share_identity`, `platform`, `role`). The share root **MUST** be the folder that contains `pasw.manifest.json`. The projects folder **MUST** be read from `pasw.manifest.json` `projects.root` (default `Projects/`). Setup guides **MUST NOT** hardcode accounts or identities. Setup guides **MUST NOT** look up a participant by `platform` alone.

Adapter templates and examples live under [`adapters/`](adapters/). The session adapter is [`../SPEC.md#session-adapter`](../SPEC.md#session-adapter).

Cloud or hosted agents that cannot mount the shared storage root **MUST** receive project practice only through the launch brief. They **MUST NOT** be granted storage credentials for the shared root unless the PASW Owner explicitly provisions a work identity on the roster.

### 14.1 Setup guide shape

Each `Setup/SETUP.<Platform>.md` **SHOULD** be a quick reference with this shape:

1. Title plus a blockquote: purpose, `<share root>` defined as the folder that contains `pasw.manifest.json`.
2. **Prerequisites**: the platform, and that `<share root>/` is owned by the PASW Owner and shared with this participant’s `share_identity`. The platform works as that work identity only. Lookup tables **MUST** resolve this participant by `participant_id`.
3. **Steps**, four of them:
   1. **Share or mount the workspace root** so `<share root>` is visible to the work identity.
   2. **Register a participant row** in `roster.csv` (required, PASW Owner-edited). Columns: `participant_id,participant_name,type,platform,share_identity,owner,role`. Once assigned, `participant_id` is never renamed.
   3. **Configure the minimal platform adapter.** Create `AGENTS.<Platform>.md` only when this platform has PAC-level tool or connector constraints. Set the platform’s pointer field. The pointer **MUST** state `participant_id`, and `Persona: <line>` only when that participant has a persona.
   4. **Verify** — in **one fresh session**, run three sequential checks in order and stop at the first failure:
      1. **Join and start chain.** Follow the start order in §6. Pass: start order is followed, including the `roster.csv` read after the `pasw.manifest.json` rescan; precedence is root > `USER.md` > platform > project > persona; this `participant_id` is on `roster.csv`; the replace rule is archive-before-replace (§13 rule 3); the irreversible-action gate and PAC sovereignty rules are in force.
      2. **Persona and project context.** Confirm persona files (if any) at `Personas/<line>/<participant_id>/`. If `projects.root` has no project trees, say so. Otherwise summarize `<projects.root>/<project>/` (including key facts from `project.json`) and the git repositories listed in `project.json` `repos`. If `repos` is empty, say so; if a listed repository cannot be accessed, report the exact reason rather than guessing. Missing repo access blocks only work that needs that repository.
      3. **Reversible write and cleanup.** Create a dated smoke-test file in `<share root>/Archive`, then trash it. If trash is refused, the PASW Owner trashes it. Then, without editing any live file, copy a root file into `Archive/` with a dated name and trash the copy. State the rule 3 fallback for replacing a live file. Smoke-test files created for this check **MAY** be trashed by the agent; that is the test-only exception to approved-trash.
4. **Notes** for platform-specific limits (informative).

The copy-ready template is [`templates/Setup/SETUP.platform.template.md`](templates/Setup/SETUP.platform.template.md).

## 15. Relationship to PABS

| PABS concept | PASW |
| --- | --- |
| `{userDatastore}` | `<projects.root>/<project>/` (default `Projects/<project>/`) |
| `{agentWorkspace}` | Agent-local scratch; not on the shared storage root; deleted after the run |
| Pack instance `{packId}.pabs/` | Filed in `Skills/<packId>.pabs/` (pinned, read-only) **or** composed as a sibling PAC `pabs` unit |
| Execution closure | Name project `AGENTS.md`, skill + version, and input files before a run |

Do not conflate a runtime home directory with the PASW storage root.

PABS alignment on a PASW share is **lightweight**. A pack used from a PASW session has one of these execution copies:

| Home | Role |
| --- | --- |
| Distribution repo (`README.md` + `{packId}.pabs/`) | Published product. Authors ship here. |
| `Skills/<packId>.pabs/` on a PASW root | Installed read-only execution copy for that workspace. Authoritative during a PASW run when present. |
| Sibling PAC `pabs` unit | Read-only pack declared beside this workspace in `pac.manifest.json`. Authoritative during a PASW run when the pack is not installed under `Skills/`. |

Worked example: [`../examples/hello-world-in-pasw/README.md`](../examples/hello-world-in-pasw/README.md).

## 16. Version

PASW specification v0.2. Wire schema version for `pasw.manifest.json` is `paswVersion` `"0.2"` as declared in [`schemas/pasw.manifest.schema.json`](schemas/pasw.manifest.schema.json). `project.json` validates against [`schemas/project.schema.json`](schemas/project.schema.json) and has no `paswVersion` field.
