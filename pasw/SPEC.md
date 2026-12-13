# PASW specification (as observed)

Portable Agent Shared Workspace. Describes **what exists today**. Not a redesign.

Sources: Open Agent Workbench (`docs/decisions/0001-naming-and-topology.md`, `docs/refactor/inventory-and-term-map.md`, product documentation), PABS execution bindings (`userDatastore` vs ephemeral workspace), and the live Google Drive root folder `AgentsProjectsShare/` (observed 2026-12-13). Personal identifiers from the live share are omitted.

## 1. What PASW is

PASW is the shared workspace for **hosted agents, private agents, and humans**. OAW records it as a PAC subspec with extension `.pasw`.

Today the instance is **not** a `{id}.pasw/` directory in git. It is a Google Drive folder named `AgentsProjectsShare/` at the Drive root of the share.

On-disk packaging as `*.pasw` / `{id}.pasw/` for PAC archives is **TBD - confirm against live workspace**.

## 2. Access method

Access is **sharing the Drive folder with the agent’s work account**. Agents work **as that work account**.

Confirmed from the live root `AGENTS.md` and the OAW naming decision:

- The share is the only work tree. Agents must **not** write to the work account’s own Drive root.
- How a given platform *reaches* the share is described in a platform adapter file at the share root (see §5). It is not a separate `platform/` folder.

Exact Google permission roles (viewer / commenter / editor / manager), group vs individual ACLs, and account identifiers are **TBD - confirm against live workspace** (intentionally not copied into this public spec).

## 3. Root layout (live `AgentsProjectsShare/`)

Observed at the share root:

```text
AgentsProjectsShare/
├── AGENTS.md                 ← common contract (all agents, all projects)
├── USER.md                   ← one shared human profile (owner approves changes)
├── AGENTS.<Platform>.md      ← platform adapters (not a platform/ folder)
├── SETUP.<Platform>.md       ← human setup notes for that platform
├── SYNC-LOG.md               ← skill publish/sync log
├── Archive/                  ← history of replaced global files
├── Personas/                 ← persona folders + Personas/AGENTS.md
├── Skills/                   ← global skills (agentskills.io)
├── Templates/                ← framework templates (GUEST-ORIENTATION.md)
└── ProjectsDataStores/       ← durable per-project user data (PABS userDatastore analogue)
```

There is **no** directory named `platform/` or `project/` at the share root. Platform practice is files `AGENTS.<Platform>.md` beside the common `AGENTS.md`. Project trees live under `ProjectsDataStores/`. Persona trees live under `Personas/`.

## 4. Start order (root `AGENTS.md`)

Live start order, abbreviated (platform-neutral):

1. Rescan `AgentsProjectsShare/` and locate the current project under `ProjectsDataStores/`. Do not reuse file ids or paths from a prior session.
2. Read the common `AGENTS.md`, then `USER.md`.
3. Read the matching `AGENTS.<Platform>.md` if it exists.
4. If the agent has a persona: read `Personas/AGENTS.md`, then `Personas/<Name>/SOUL.md` → `IDENTITY.md` → `BINDING.md` → `MEMORY.md` (**only** in 1:1 chats and routines; never group rooms) → `memory/` for today and yesterday (`memory/YYYY-MM-DD.<platform>.md`, all platforms). Optional `REQUISITIONS.md` for personas that take a work queue.
5. Read each current project-root `AGENTS.md` (if present) and note skills in `Skills/`, `Personas/<Name>/Skills/`, and that project’s `Skills/`.
6. Apply precedence (§5), then do the requested work (archive-before-replace, workspace boundary, edit-scope).

## 5. Precedence

From the live root `AGENTS.md`, order is:

**root (this common `AGENTS.md`) > `USER.md` directives > platform (platform limits) > project > persona**

Meaning:

| Layer | Wins on |
| --- | --- |
| Root `AGENTS.md` | Shared work patterns: rescan, archive-before-replace, workspace boundary, identity of the share |
| `USER.md` | Standing human directives (including approval before irreversible, external, or spending work). Binds every agent; outranks project and persona files |
| `AGENTS.<Platform>.md` | Platform limits and entry points |
| Project-root `AGENTS.md` | What to do for that project (may add or specialize; may state a deliberate exception to common practice) |
| Persona (`SOUL.md` and related) | How (voice, style) only. A persona never overrides project rules, approval gates, or safety |

Platform UI instruction fields are short adapters. They must not become the long-term store of rules.

## 6. `USER.md`

One shared profile of the human owner at the share root. Live file describes:

- Dated **active** / **superseded** directives
- Stable preferences and communication style
- Budget on the order of ~4,000 characters
- The owner approves changes
- Drive `AgentsProjectsShare/` is the record; disposable bot memory is not
- Health-sensitive or other private facts stay in the relevant **project** folder, not in `USER.md`

Do not copy live `USER.md` contents into this public repository.

## 7. Platform files (not a `platform/` folder)

After the common file and `USER.md`, agents read the adapter that matches the product they run on. Observed at the share root:

| File | Platform |
| --- | --- |
| `AGENTS.Grok.md` | Grok (web/chat) |
| `AGENTS.GrokBot.md` | Grok Bot |
| `AGENTS.Cursor.md` | Cursor IDE and Cursor cloud agents |
| `SETUP.<Platform>.md` | Human setup for Grok, Grok Bot, and Cursor |

Other platforms follow the common rules only unless a matching `AGENTS.<Platform>.md` exists.

Cursor cloud agents typically have **no Drive access**; project practice reaches them through the launch brief. Desktop Cursor reaches the share through a Drive integration, with join mechanics described in the Cursor adapter. Those mechanics are platform-only and are not restated here.

Whether further platforms have adapter files is **TBD - confirm against live workspace**.

## 8. Projects (`ProjectsDataStores/`)

`ProjectsDataStores/` is the durable **user datastore** analogue used with PABS principles:

- One folder per project. A folder may be a **container** of projects (example from the live tree: a `Dev/` container with no `AGENTS.md` of its own) or a **project** (any folder with its own `AGENTS.md` and `Archive/`).
- Optional `Skills/` under a project for project-scoped skills.
- Only **final** outputs are written there. Scratch belongs in the agent’s own environment, never on Drive, and is deleted after the run (same split as PABS `{userDatastore}` vs `{agentWorkspace}`).
- Project `AGENTS.md` files carry a Guest Orientation section from `Templates/GUEST-ORIENTATION.md`, with the project path filled in.

Live project names and contents are omitted from this public spec.

PABS alignment on the live share is **lightweight and not fully compliant**: no pack manifests or YAML yet. Inbound PABS packs are filed as version-pinned skills (see §10).

## 9. Personas

`Personas/AGENTS.md` plus one folder per persona. Observed persona folder file set:

| Path | Role |
| --- | --- |
| `SOUL.md` | Persona, tone, values, boundaries (owner writes; agent may propose) |
| `IDENTITY.md` | Name, vibe, emoji; role title only when no project `AGENTS.md` lists the role |
| `BINDING.md` | Persona, platform, bound projects, how the agent starts; points at `IDENTITY.md`; does not duplicate it |
| `MEMORY.md` | Curated durable cross-project lessons (see §10) |
| `memory/YYYY-MM-DD.<platform>.md` | Daily working notes, one file per platform per day |
| `Skills/` | Persona-scoped skills |
| `Archive/` | Replaced persona files |
| `REQUISITIONS.md` | Optional request queue (append-only) for personas that take work requests |

Not in a persona folder: `AGENTS.md` (the context chain owns that name), `USER.md` (one file at share root), `TOOLS` / `HEARTBEAT` / `BOOT` / `BOOTSTRAP` (platform matters → `AGENTS.<Platform>.md` or omitted).

An agent is **platform + 0..1 persona + 1..n projects**. At most one agent per persona per deployment. All agents joined through the shared Drive form one deployment. A persona may serve several projects.

Persona instance names from the live share are omitted here. OAW’s public reference employee persona is Alfred (`{givenName}.{nnn}` instance ids on the platform). Mapping of live Drive persona folders to OAW forged instances is **TBD - confirm against live workspace**.

## 10. `MEMORY.md` loading

From `Personas/AGENTS.md` and the root start order:

- Load `MEMORY.md` **only in 1:1 chats and routines**, never in group rooms.
- Append-only dated lessons; do not rewrite. Approximate budget ~150 lines; the owner prunes.
- Single writer: the persona’s designated owner binding (named in the platform file). Other platforms propose lines in daily notes.
- At start, also read `memory/` **today + yesterday** for all platforms.
- Daily notes are append-only. For a persona serving several projects, entries are tagged with the project so concurrent chats do not collide.

## 11. Skills

Live rules (root `AGENTS.md` + `Skills/README.md`):

| Scope | Location |
| --- | --- |
| Global | `AgentsProjectsShare/Skills/<skill-name>/` |
| Persona | `Personas/<Name>/Skills/<skill-name>/` |
| Project | `ProjectsDataStores/<project>/Skills/<skill-name>/` |

- One home per skill. Name clash: **project > persona > global**.
- Format: [agentskills.io](https://agentskills.io/specification). Drive is canonical.
- `SKILL.md` is the portable core (capability language, not one platform’s tool names). Platform mechanics go in `references/platform-<platform>.md`.
- Inbound PABS packs are filed at the using scope as `<name>-v<N>/` (pinned version), **read-only**. Record source, version, and hash in `SYNC-LOG.md`.
- Closure: name the skill version and sources treated as authoritative. Attestation line on outputs: `ran with skill <name> v<N> on project <project> (<date>, <platform>)`.

Which skills are currently published is operational state and is **TBD - confirm against live workspace** (not copied here).

## 12. Shared work patterns (root contract)

These are in force on the live share:

1. **Rescan every session** — live Drive state is source of truth.
2. **Workspace boundary** — project files only under `ProjectsDataStores/<project>/`.
3. **Archive-before-replace** — archive the live file into the folder’s `Archive/` (share-root `Archive/` for global files) as `<Basename>_<YYYY-MM-DD>_<note>.<ext>` before replacing. Agents do not trash prior versions; the human owner does.
4. **No assumed cross-project memory** — always read the current tree.
5. **Local / platform memory is disposable** — if losing it would change how you work, it belongs in Drive files.
6. **Platform neutrality** of `AGENTS.md` and project `AGENTS.md` (no tool/connector names). Platform practice stays in `AGENTS.<Platform>.md`.
7. **Project sovereignty** — a project’s files describe only that project.
8. **Edit scope** — framework (everything outside `ProjectsDataStores/`, plus each project’s `AGENTS.md` and `Skills/`) is not edited on a project request without the owner’s explicit permission; propose instead.

## 13. Relationship to PABS

| PABS concept | PASW today |
| --- | --- |
| `{userDatastore}` | `ProjectsDataStores/<project>/` |
| `{agentWorkspace}` | Agent-local scratch; not on Drive; deleted after the run |
| Pack instance `{packId}.pabs/` | Filed as a version-pinned skill when inbound; not expanded as a pack tree on Drive yet |
| Execution closure | Name project `AGENTS.md`, skill + version, and input files before a run |

OAW adapters still materialize runtime-local `SOUL.md` / `AGENTS.md` / `USER.md` / `MEMORY.md` for commissioned employees (Hermes, OpenClaw, issued Cursor kits). That is **platform projection** of a forged agent, not the Drive PASW tree. Do not conflate `~/.hermes` / `~/.openclaw/workspace/` with `AgentsProjectsShare/`.

## 14. TBD - confirm against live workspace

| Item | Why TBD |
| --- | --- |
| `{id}.pasw/` or other on-disk PASW instance layout for PAC archives | Live instance is a Drive folder named `AgentsProjectsShare/`, not a `.pasw` directory in git |
| `pac.manifest.yaml` fields that point at a PASW instance | No published PAC archive in source repos |
| Exact Drive ACL roles and work-account identifiers | Public spec omits account ids; live root names a work identity without copying it here |
| Full text of `SETUP.<Platform>.md` and platform adapters | Platform mechanics; Cursor adapter also contains operator-specific join steps |
| Complete live project and persona inventory | Personal/operational; omitted |
| Whether `TOOLS.md` / `HEARTBEAT.md` / `BOOTSTRAP.md` appear on any platform | Explicitly *not* in persona folders; may still exist on a runtime home |
| Formal PASW JSON Schema / validator | Documentation-only subspec today |
| Guest orientation template body | Confirm `Templates/GUEST-ORIENTATION.md` before treating wording as normative |
