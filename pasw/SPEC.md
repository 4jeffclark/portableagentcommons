# PASW specification (as observed)

Portable Agent Shared Workspace. Describes the Drive-based PAC workspace used for initial testing. Prefer the live exemplar and the access decisions below over older wording. Keep this spec simple until that setup is running again.

Sources: the live Google Drive folder `myfirstprojects.pac` (observed 2026-12-17; Cursor desktop, setup-guide layout, `project.yaml` `repo`, and Drive connector notes updated 2026-12-18) and owner decisions of the same period for roster and access. The older share name `AgentsProjectsShare/` is historical. Personal identifiers from the live share are omitted.

## 1. What PASW is

PASW is the shared workspace for **hosted agents, private agents, and humans**. It is a PAC subspec with extension `.pasw`.

Today the instance is **not** a `{id}.pasw/` directory in git. It is a Google Drive folder whose display name is `myfirstprojects.pac` (the share root: the folder that holds `AGENTS.md`, `pac.manifest.yaml`, and `roster.csv`). That display name is not a PAC archive file; PAC archives remain `.pac.zip` / `.pac.gz` / `.pacx` (see [`../SPEC.md`](../SPEC.md)).

On-disk packaging as `*.pasw` / `{id}.pasw/` for PAC archives is **TBD - confirm against live workspace**.

## 2. Access

Access is **sharing the Drive folder with the agent’s work account**. Agents work **as that work account**. The share is the only work tree; agents must **not** write to the work account’s own Drive root.

Formal per-project binding is **not** necessary inside one PAC. Access is compartmentalized by making additional PAC workspaces and adding agents to them.

Everyone on a PAC’s roster is entitled to access **all** projects in that PAC. Agent-side controls (persona, role, and the request) decide which projects an agent actually works in.

Project files remain sovereign and must not be rewritten to name other projects.

Exact Google permission roles (viewer / commenter / editor / manager), group vs individual ACLs, and account identifiers are **TBD - confirm against live workspace** (intentionally not copied into this public spec).

## 3. Roster (`roster.csv`)

The share root holds `roster.csv`. That file is the access record. Columns:

| Column | Meaning |
| --- | --- |
| `participant_id` | Stable id for the human or agent on this PAC |
| `participant_name` | Display name |
| `type` | Includes `Human`, `Agent`, and `Agent-Team` |
| `platform` | How this participant reaches the share |
| `share_identity` | Work identity used on the share |
| `owner` | Owning participant id (empty for the PAC owner) |
| `role` | What this participant is for on the PAC |

`persona_line` and `instance_id` are **not** roster fields. The owner edits `roster.csv`; agents read it.

### Operating workflow

The owner edits the roster, then tells the lead agent to read `roster.csv` and pass each bot its description as needed (persona = `participant_name`, PAC = the folder that holds `roster.csv`). See §8 for the Grok Bot description pattern.

### Interim baseline (not a settled product fix)

Until a platform’s interface shows the stored description, `roster.csv` on Drive is the record the owner can open of each participant’s persona and PAC. A quoted description is that bot’s own report of what it stored; there is still no place in the Grok Bot interface where the owner can read the description by eye.

### Platform examples (Grok / Grok Bot / Cursor)

These platforms already appear in the live adapters. Keep the id examples accurate; they are not PAC-wide field names.

- Each Grok Bot bot is typed `Agent-Team`.
- In ids like `grokbot.001.alfred`, `001` is the owner’s Grok Bot **installation**, not an agent instance. Another invited human’s Grok Bot bots would be `grokbot.002.*`.
- The second token of `grok.*` ids is the native Grok web **project name** (for example `grok.Health`). The live roster has **eight** `grok-web` rows (`grok.openagentworkbench` plus one row per other Grok web project in §9).
- Cursor desktop is typed `Agent` with platform `cursor`. An illustrative id is `cursor.desktop` (not a live roster value). Setup-guide step 2 adds this row before the Cursor smoke test (§8).

Illustrative rows (accounts omitted; not the live roster):

```text
participant_id,participant_name,type,platform,share_identity,owner,role
owner.example,Owner,Human,human,<omitted>,,PAC Owner
grokbot.001.alfred,Alfred,Agent-Team,grokbot,<omitted>,owner.example,Lead
grok.SampleProject,Grok,Agent,grok-web,<omitted>,owner.example,Assistant
cursor.desktop,Cursor,Agent,cursor,<omitted>,owner.example,Cursor desktop on the owner's workstation
```

Do not copy live emails or the full live roster into this public repository.

## 4. Root layout (live `myfirstprojects.pac`)

Observed at the share root:

```text
myfirstprojects.pac/          ← Drive display name of the share root
├── pac.manifest.yaml         ← workspace index (identity, projects, behaviors)
├── roster.csv                ← PAC roster (access)
├── AGENTS.md                 ← common contract (all agents, all projects)
├── USER.md                   ← one shared human profile (owner approves changes)
├── AGENTS.<Platform>.md      ← platform adapters (not a platform/ folder)
├── Setup/                    ← SETUP.<Platform>.md, SYNC-LOG.md, CHANGELOG.md
├── Archive/                  ← history of replaced global files
├── Personas/                 ← Personas/AGENTS.md + line/instance folders
├── Skills/                   ← single behavior library (skills and PABS packs)
├── Templates/                ← GUEST-ORIENTATION.md, project.yaml
└── ProjectsDataStores/       ← durable per-project user data
```

There is **no** directory named `platform/` or `project/` at the share root. Platform practice is files `AGENTS.<Platform>.md` beside the common `AGENTS.md`. Human setup notes live under `Setup/`, not at the share root. Project trees live under `ProjectsDataStores/`. Persona trees live under `Personas/`.

### Workspace index (`pac.manifest.yaml`)

`pac.manifest.yaml` is the workspace descriptor/index at the share root (kind `pasw-workspace` on the live file). Agents start by rescanning from it. Paths in it are relative to the share root. The field set is provisional.

Observed roles on the live file:

- `root.folderName` — the share-root folder name (`<share root>` in setup guides)
- `projects:` — index of projects (name/id and path under `ProjectsDataStores/`). The optional `[project]` argument to `/join-pac` may be a project name or id from this index
- `personas:` — index of persona lines and instance folders (path, role, binding file). It is not a per-project binding
- `access:` — not the roster; see below

It is **not** the access roster and it does **not** list per-project bindings. Access is declared on the live file as:

```yaml
access:
  method: share-with-agent-work-account
  accounts: USER.md                    # owner and work accounts are named there, not here
  roster: roster.csv
  scope: whole-pac                     # every roster participant may use every project here
```

The roster is `roster.csv` (`access.roster`).

## 5. Start order (root `AGENTS.md`)

Live start order, abbreviated (platform-neutral):

1. Rescan the share root (start from `pac.manifest.yaml`). Do not reuse file ids or paths from a prior session. Every project in this share root is open to every participant; persona, role, and the request decide which projects to work in.
2. Read the common `AGENTS.md`, then `USER.md`.
3. Read the matching `AGENTS.<Platform>.md` if it exists.
4. If the agent has a persona: read `Personas/AGENTS.md`, then the line `Personas/<line>/SOUL.md` → `IDENTITY.md`, then the instance `Personas/<line>/<line>.<NNN>/BINDING.md` → `MEMORY.md` (**only** in 1:1 chats and routines; never group rooms) → `memory/` for today and yesterday (`memory/YYYY-MM-DD.<platform>.md`, all platforms). Optional `REQUISITIONS.md` for personas that take a work queue.
5. For each project the agent works in, read that project-root `AGENTS.md` (if present) and note skills in `Skills/` whose scope covers this persona line or those projects.
6. Apply precedence (§6), then do the requested work (archive-before-replace, workspace boundary, edit-scope).

## 6. Precedence

From the live root `AGENTS.md`, order is:

**root (this common `AGENTS.md`) > `USER.md` directives > platform (platform limits) > project > persona**

| Layer | Wins on |
| --- | --- |
| Root `AGENTS.md` | Shared work patterns: rescan, archive-before-replace, workspace boundary, identity of the share |
| `USER.md` | Standing human directives (including approval before irreversible, external, or spending work). Binds every agent; outranks project and persona files |
| `AGENTS.<Platform>.md` | Platform limits and entry points |
| Project-root `AGENTS.md` | What to do for that project (may add or specialize; may state a deliberate exception to common practice) |
| Persona (`SOUL.md` and related) | How (voice, style) only. A persona never overrides project rules, approval gates, or safety |

A platform adapter names the persona and which PAC to start in, then says to read the root `AGENTS.md` and follow its start order and precedence. It does **not** bind the agent to one project path. A Grok web project Instructions field may name that chat’s **usual** project; that is not an access limit. It must not become the long-term store of rules.

## 7. `USER.md`

One shared profile of the human owner at the share root. Live file describes:

- Dated **active** / **superseded** directives
- Stable preferences and communication style
- Budget on the order of ~4,000 characters
- The owner approves changes
- The Drive share root is the record; disposable bot memory is not
- Health-sensitive or other private facts stay in the relevant **project** folder, not in `USER.md`

Do not copy live `USER.md` contents into this public repository.

## 8. Platform files (not a `platform/` folder)

After the common file and `USER.md`, agents read the adapter that matches the product they run on. Observed:

| File | Platform |
| --- | --- |
| `AGENTS.Grok.md` | Grok (web/chat) |
| `AGENTS.GrokBot.md` | Grok Bot |
| `AGENTS.Cursor.md` | Cursor IDE and Cursor cloud agents |
| `Setup/SETUP.<Platform>.md` | Human setup for Grok, Grok Bot, and Cursor |

Other platforms follow the common rules only unless a matching `AGENTS.<Platform>.md` exists.

Cursor cloud agents must **not** get Drive access; project practice reaches them only through the launch brief. Desktop Cursor reaches the share through the Cursor Google Drive plugin, with join mechanics in §8.3 (`/join-pac`). Shared OAuth grant notes are in §8.4.

Live Grok and Grok Bot setup guides and adapters use the **whole-PAC** model: `Projects: any in the PAC`. Grok Bot descriptions name only Persona + PAC (no project path). Grok web project Instructions name the chat’s usual project, not an access limit. Instance `BINDING.md` files match that model. The clone-era leftover that named one bound project path is gone from those files.

Templated adapter snippets below use placeholders only (`<share root>`, `<project>`, `<work-account-email>`, `<Name>`, `<owner-account>`, `<owner-participant-id>`). Do not paste live emails.

### Setup guides (`Setup/SETUP.<Platform>.md`)

Each live setup guide is a **quick reference** with this shape (Cursor desktop verified 2026-12-18; Grok and Grok Bot use the same layout):

1. Title plus a blockquote: purpose, `<share root>` defined as `pac.manifest.yaml` `root.folderName`, and verification status.
2. **Prerequisites**: the platform, and that `<share root>/` is owned by `<owner-account>` and shared with `<work-account-email>`. The platform works as the work account only.
3. **Steps**, four of them:
   1. **Connect Drive** — sign in as `<work-account-email>`, not `<owner-account>`. `<share root>` appears under Shared with me. Grok and Grok Bot connectors are separate from Cursor’s.
   2. **Add the row to `roster.csv`** (required, owner-edited). Columns: `participant_id,participant_name,type,platform,share_identity,owner,role`. Templates use placeholders only (see §3).
   3. **Platform adapter** — Cursor: add the `/join-pac` command (§8.3). Grok web: set the project Instructions (§8.1). Grok Bot: set the bot description (§8.2).
   4. **Verify** — in **one fresh chat**, run three sequential checks in order and stop at the first failure. Replace placeholders before pasting.
      1. **Join and start chain.** Cursor runs `/join-pac gdrive:<share root> <project>`. Grok and Grok Bot use a start-chain prompt (files read in order, precedence, a line from the project `AGENTS.md`, whether this participant is on `roster.csv`, and the rule for replacing a file). Pass: start order is followed (root `AGENTS.md`, `USER.md`, `AGENTS.<Platform>.md`, persona files, project `AGENTS.md`; Cursor also starts from `pac.manifest.yaml` and reads `roster.csv`); precedence is root > `USER.md` > platform > project > persona; the participant is on `roster.csv`; and the replace rule is rule 3 (archive before replace).
      2. **Project and repo** (required). Summarize `ProjectsDataStores/<project>/` (including key facts from `project.yaml`) and the top-level contents of the git repository named in `project.yaml` `repo`. If `repo` is `null`, say so; if the repository cannot be accessed, report the exact reason rather than guessing. Pass: the summary matches the real files, states the exact `repo` value, and summarizes the repo (or confirms `repo: null`).
      3. **Write and archive fallback.** This is a test-only exception to “no scratch on Drive”. Create `smoke-test_<platform>_<date>.md` in `<share root>/Archive` with a one-line “safe to trash” message, then trash it. If the trash is refused, the owner trashes it. Then, without editing any live file, copy `AGENTS.<Platform>.md` into `Archive/` as `AGENTS.<Platform>_<date>_smoke_test.md` and trash the copy. Finally, state in four lines the rule 3 fallback for replacing a live file if a move or in-place update were refused. Expected fallback: copy the original into `Archive/` with the dated name, write the replacement as a new file, trash the old original once the owner approves (or ask the owner to trash it by exact name and path if the connector refuses), and report the duplicate as open until it is trashed.
4. **Notes**, then a last-updated line (`*Last updated: 2026-12-18.*` on the live Cursor, Grok, and Grok Bot guides).

Full smoke-test prompt text from `Setup/SETUP.<Platform>.md` is not copied here.

### 8.1 Grok web (`Setup/SETUP.Grok.md`, `AGENTS.Grok.md`)

The project **Instructions** field is a short adapter only. Agents cannot edit it; they propose text and the owner pastes it.

```text
Project: <share root>/ProjectsDataStores/<project>. Before anything else, use the Google Drive connector (signed in as <work-account-email>) to rescan the shared folder <share root>, read AGENTS.md at its root, and follow its start order and precedence. This field holds no rules.
```

The path is the project’s folder under `ProjectsDataStores/`. It names this chat’s usual project, not an access limit: every agent on `roster.csv` may use every project in the share.

**Verified 2026-12-17:** the owner’s read-only startup verification test passed in all eight Grok web projects (`openagentworkbench`, `Investing`, `Health`, `MS365`, `NagsHeader`, `homelab`, `SysML`, `teamfoundry`). That test covered setup-guide step 4 check 1 (join and start chain) in read-only form. Checks 2 (project and repo) and 3 (write and archive fallback) of step 4 were not covered.

Still unverified (not covered by that read-only test):

- In-app steps to enable or re-authenticate the Drive connector in Grok web
- Share-scan summary (framework + every project folder with a one-line purpose)
- That the Instructions adapter triggers the full start chain, including `REQUISITIONS.md`
- Create, trash, and copy in the share, and edit of files owned by the owner’s personal account (step 4 checks 2 and 3)

### 8.2 Grok Bot (`Setup/SETUP.GrokBot.md`, `AGENTS.GrokBot.md`)

The bot **profile description** is the only adapter. It is a pointer, not a rulebook: persona, PAC, and where to start. `Projects` names the PAC (the share root), not a project folder.

```text
Persona: <Name>. Projects: <share root>/. Start: rescan <share root>/ on the shared Drive, read AGENTS.md at its root, and follow its start order and precedence.
```

`<Name>` is the bot’s `participant_name` in `roster.csv`. To keep a bot out of some projects, put them in another PAC and add only the bots that need it.

**Roster workflow.** The owner edits `roster.csv`, then tells the lead agent to read it and pass each bot its description as needed. To set one bot, paste a set-description prompt in that bot’s chat, then quote the stored description back and compare it with the pattern and with the bot’s roster row.

**Interim baseline.** Until the interface shows the description, `roster.csv` on Drive is the record the owner can open. A quoted description is the bot’s own report of what it stored.

Grok Bot smoke-test items (description quote/set, lead-agent fan-out, share-scan, write/copy/trash, and setup-guide step 4 checks 1–3) remain **unverified** until the owner’s smoke test. Durable practice lives in the Drive files; do not add rules, file IDs, or secrets to the description.

### 8.3 Cursor (`Setup/SETUP.Cursor.md`, `AGENTS.Cursor.md`)

Cursor desktop joins the framework **only** when the user runs a user-level `/join-pac <pac-location> [project]` command, once per chat. A fresh chat starts clean with no PASW context. The command is stored at `~/.cursor/commands/join-pac.md` (on Windows `%USERPROFILE%\.cursor\commands\join-pac.md`). It is a command, not a Skill, so it is not eligible for “Sync Skills for Cloud Agents”. Drive files hold the rules; the command is a pointer.

Arguments:

- `<pac-location>`: where the PAC root lives, for example `gdrive:<folder-name>`, `local:<path>`, a folder URL, or a bare PAC folder name. If it is bare, check the active storage connector’s shared folders first, or ask if ambiguous. If it is omitted, ask which PAC location to join before reading any files.
- `[project]` (optional): the working project’s path under `ProjectsDataStores/`, or its name/id from `pac.manifest.yaml`. It sets the working project only and is not an access limit. If it is omitted, the request decides the project.

Examples: `/join-pac gdrive:<share root> Dev/homelab`, `/join-pac gdrive:<share root> homelab`, `/join-pac local:<path>`.

Command text (from the live `SETUP.Cursor.md`; placeholders only):

```markdown
Join a PASW (Portable Agent Commons) workspace for this chat.

Arguments following this command: `<pac-location> [project]`
- `<pac-location>`: where the PAC root lives — e.g. `gdrive:<folder-name>`, `local:<path>`, a folder URL, or a bare PAC folder name (if bare, check the active storage connector's shared folders first, or ask if ambiguous). If omitted, ask which PAC location to join before reading any files.
- `[project]` (optional): the working project's path under `ProjectsDataStores/` or its name/id from `pac.manifest.yaml`. This sets the working project only; it is not an access limit. If omitted, the request decides the project.

Open `<pac-location>` using the matching connector or filesystem tool under the currently signed-in identity (do not assume a fixed account; verify against `roster.csv` once loaded). Rescan the PAC root starting from `pac.manifest.yaml`, then read `AGENTS.md` at its root and follow its start order and precedence. This command holds no rules; the PAC files are the source of truth.
```

Desktop reaches the share through the Cursor Google Drive plugin signed in as the agent work account named in `USER.md`. Start by rescanning from `pac.manifest.yaml`, then follow root order and precedence. `roster.csv` is owner-edited, and every participant may use every project.

**Cursor cloud agents must not get Drive access.** Project practice reaches them only through the launch brief.

**Verified 2026-12-18** on the Drive exemplar (project `Investing`): Drive sign-in, `/join-pac`, the start chain, the project datastore summary, create, copy, and the rule 3 fallback all passed. Reading a git repo on a project with a non-null `repo` is **not yet tested**, because `Investing` has `repo: null`.

### 8.4 Shared Google Drive OAuth (`drive.file` downgrade)

Cursor desktop, Grok Bot (`user-Google-drive`), and Grok web share **one** Cursor Google OAuth grant.

Signing in to Google Drive from **Cursor desktop** can overwrite that shared grant with the narrower `drive.file` (+ `drive.readonly`) scope.

**Symptoms:** in-place edits, moves, or renames of preexisting owner files return `403 appNotAuthorizedToFile` on all three platforms. On Grok Bot, `user-Google-drive` drops from about **102** tools to about **22**, and the `docs_`, `sheets_`, and `slides_` tools disappear. Under `drive.file`, writes may cover only files this app created.

**Recovery:** reconnect Google Drive **from Grok Bot** (`AuthenticateMcpServer` with `force_reauth: true`). This restores full Drive access (about 102 tools) on the shared grant. Afterwards, avoid re-authorizing Drive from Cursor desktop.

Do not treat the downgrade as a permanent limit. Until it is recovered, use the root rule 3 fallback: try the move first; if it fails, copy to `Archive/`, write the new version, and ask the owner to trash the old file by name.

Related Cursor plugin behavior, verified 2026-12-18: the Cursor Google Drive plugin creates and copies files in the shared folder, but refuses to trash shared files because it cannot ask the user to approve the trash. When that happens, report the exact error and ask the owner to trash the file by exact name and path, per rule 3.

Trashing a file owned by `<owner-account>` is refused for the work account regardless of scope. That is Google Drive’s owner-only rule, not a scope limit.

Documented on the live share in `AGENTS.GrokBot.md` (Editing Drive files), `SETUP.GrokBot.md` (Notes), `AGENTS.Grok.md` (Connector Notes), `SETUP.Grok.md` (Notes), `AGENTS.Cursor.md` (“Drive scope warning”), and `SETUP.Cursor.md` (Notes).

Whether further platforms have adapter files is **TBD - confirm against live workspace**.

## 9. Projects (`ProjectsDataStores/`)

`ProjectsDataStores/` is the durable **user datastore** analogue used with PABS principles:

- One folder per project. A folder may be a **container** of projects (a grouping folder with no `AGENTS.md` of its own) or a **project** (a folder with the project skeleton).
- Live skeleton: `project.yaml`, `AGENTS.md`, `GUEST.md` (from `Templates/GUEST-ORIENTATION.md`), `Archive/`, optional `Reference/` for third-party read-only material.
- Each project’s `project.yaml` has a top-level `repo` field naming its git repository, or `null` when the project has none. Setup-guide step 4 check 2 (Project and repo) relies on it.
- `Templates/project.yaml` records `personas: []` as **persona instances that usually work here (not an access limit)**.
- Only **final** outputs are written there. Scratch belongs in the agent’s own environment, never on Drive, and is deleted after the run (same split as PABS `{userDatastore}` vs `{agentWorkspace}`).
- A project’s files describe only that project. Do not rewrite them to name other projects.

Observed project ids on the live exemplar (paths only; file contents omitted):

| Id | Path |
| --- | --- |
| `health` | `ProjectsDataStores/Health` |
| `investing` | `ProjectsDataStores/Investing` |
| `ms365` | `ProjectsDataStores/MS365` |
| `nagsheader` | `ProjectsDataStores/NagsHeader` |
| `dev-homelab` | `ProjectsDataStores/Dev/homelab` |
| `dev-sysml` | `ProjectsDataStores/Dev/SysML` |
| `dev-teamfoundry` | `ProjectsDataStores/Dev/teamfoundry` |
| `dev-openagentworkbench` | `ProjectsDataStores/Dev/openagentworkbench` |

`ProjectsDataStores/Dev/` is a container. `teamfoundry` is associated with the public repo [4jeffclark/teamfoundry.ai](https://github.com/4jeffclark/teamfoundry.ai). OAW guides live under `ProjectsDataStores/Dev/openagentworkbench/`. The eight Grok web projects in §8.1 map onto these folders (top-level names, or the leaf name under `Dev/`).

PABS alignment on the live share is **lightweight**: inbound packs are filed in `Skills/` as `{packId}.pabs/` (pinned version, read-only). `pac.manifest.yaml` indexes them.

## 10. Personas

`Personas/AGENTS.md` plus one **line** folder per persona. Observed:

| Path | Role |
| --- | --- |
| `Personas/<line>/SOUL.md` | Persona, tone, values, boundaries (owner writes; agent may propose) |
| `Personas/<line>/IDENTITY.md` | Name, vibe, emoji; role title only when no project `AGENTS.md` lists the role |
| `Personas/<line>/Archive/` | Replaced line and instance files |
| `Personas/<line>/<line>.<NNN>/BINDING.md` | Instance start notes; points at the line `IDENTITY.md`; does not duplicate it |
| `Personas/<line>/<line>.<NNN>/MEMORY.md` | Curated durable lessons (see §11) |
| `Personas/<line>/<line>.<NNN>/memory/YYYY-MM-DD.<platform>.md` | Daily working notes, one file per platform per day |
| `Personas/<line>/<line>.<NNN>/REQUISITIONS.md` | Optional request queue (append-only) for personas that take work requests |

Not in a persona folder: `AGENTS.md` (the context chain owns that name), `USER.md` (one file at share root), `TOOLS` / `HEARTBEAT` / `BOOT` / `BOOTSTRAP` (platform matters → `AGENTS.<Platform>.md` or omitted). Persona-scoped skills live in the share library `Skills/` with scope metadata, not under the persona folder.

`BINDING.md` on the live share uses the whole-PAC model (`Projects: any in the PAC`). It is start notes, not an access-control list. Formal per-project binding is not required. Persona line folders (`alfred.001`) are also not roster fields; do not conflate them with `grokbot.001.*` installation ids (§3).

At most one agent per persona per deployment. All agents joined through the shared Drive form one deployment. A persona may serve several projects.

Persona instance names from the live share are omitted here. OAW’s public reference employee persona is Alfred (`{givenName}.{nnn}` instance ids on the platform). Mapping of live Drive persona folders to OAW forged instances is **TBD - confirm against live workspace**.

## 11. `MEMORY.md` loading

From `Personas/AGENTS.md` and the root start order:

- Load `MEMORY.md` **only in 1:1 chats and routines**, never in group rooms.
- Append-only dated lessons; do not rewrite. Approximate budget ~150 lines; the owner prunes.
- Single writer: the persona’s designated owner writer (named in the platform file). Other platforms propose lines in daily notes.
- At start, also read `memory/` **today + yesterday** for all platforms.
- Daily notes are append-only. For a persona serving several projects, entries are tagged with the project so concurrent chats do not collide.

## 12. Skills

Live rules (root `AGENTS.md` + `Skills/README.md`): `Skills/` at the share root is the **single** behavior library.

| Kind | Location |
| --- | --- |
| Skill | `Skills/<skill-name>/` ([agentskills.io](https://agentskills.io/specification)) |
| PABS pack | `Skills/<packId>.pabs/` |

- One home per entry. Scope is metadata (`global`, `persona:<line>`, or `project:<path>`), not folder location. There are no persona or project `Skills/` folders.
- Drive is canonical. `SKILL.md` is the portable core (capability language, not one platform’s tool names). Platform mechanics go in `references/platform-<platform>.md`.
- Inbound PABS packs are filed as `Skills/<packId>.pabs/` (pinned version), **read-only**. Record source, version, and hash in `Setup/SYNC-LOG.md`.
- Closure: name the skill version and sources treated as authoritative. Attestation line on outputs: `ran with skill <name> v<N> on project <project> (<date>, <platform>)`.

The global startup skill on the live share is `Skills/project-startup-rescan` **v1.6** (`metadata.scope: global`). It tells the agent to load `references/platform-<platform>.md` if present, rescan from `pac.manifest.yaml`, and follow the root `AGENTS.md` start order (the skill does not restate that order). Platform notes: Grok web’s usual project is in the project Instructions (not an access limit); Grok Bot persona and PAC are in the bot description; Cursor cloud’s working project is in the brief.

Other published skills are operational state and are not copied here.

## 13. Shared work patterns (root contract)

These are in force on the live share:

1. **Rescan every session** — live Drive state is source of truth.
2. **Workspace boundary** — project files only under `ProjectsDataStores/<project>/`.
3. **Archive-before-replace** — archive the live file into the unit’s `Archive/` as `<Basename>_<YYYY-MM-DD>_<note>.<ext>` before replacing. `Archive/` exists only at a unit root (share root, `Skills/`, each persona line, each project root). An agent trashes a prior version only with the owner’s approval; if the connector refuses, ask the owner.
4. **No assumed cross-project memory** — always read the current tree.
5. **Local / platform memory is disposable** — if losing it would change how you work, it belongs in Drive files.
6. **Platform neutrality** of `AGENTS.md` and project `AGENTS.md` (no tool/connector names). Platform practice stays in `AGENTS.<Platform>.md`.
7. **Project sovereignty** — a project’s files describe only that project.
8. **Edit scope** — framework (everything outside `ProjectsDataStores/`, plus each project’s `AGENTS.md`) is not edited on a project request without the owner’s explicit permission; propose instead.

## 14. Relationship to PABS

| PABS concept | PASW today |
| --- | --- |
| `{userDatastore}` | `ProjectsDataStores/<project>/` |
| `{agentWorkspace}` | Agent-local scratch; not on Drive; deleted after the run |
| Pack instance `{packId}.pabs/` | Filed in `Skills/<packId>.pabs/` (pinned, read-only) |
| Execution closure | Name project `AGENTS.md`, skill + version, and input files before a run |

OAW adapters still materialize runtime-local `SOUL.md` / `AGENTS.md` / `USER.md` / `MEMORY.md` for commissioned employees (Hermes, OpenClaw, issued Cursor kits). That is **platform projection** of a forged agent, not the Drive PASW tree. Do not conflate `~/.hermes` / `~/.openclaw/workspace/` with the share root `myfirstprojects.pac`.

## 15. TBD - confirm against live workspace

| Item | Why TBD |
| --- | --- |
| `{id}.pasw/` or other on-disk PASW instance layout for PAC archives | Live instance is a Drive folder named `myfirstprojects.pac`, not a `.pasw` directory in git |
| `pac.manifest.yaml` field schema | Live file is a provisional workspace index; not a validator contract |
| Exact Drive ACL roles and work-account identifiers | Public spec omits account ids |
| Grok web write, copy, trash, share-scan, full start-chain (including `REQUISITIONS.md`), and setup-guide step 4 checks 2–3 | 2026-12-17 verification was read-only startup only |
| Grok Bot smoke test (description quote/set, lead-agent fan-out, share-scan, write/copy/trash; setup-guide step 4) | Setup guide still marks these unverified |
| Cursor git-repo read on a project with non-null `project.yaml` `repo` | 2026-12-18 smoke test used `Investing` (`repo: null`); other Cursor checks passed |
| Complete live persona inventory and project file contents | Personal/operational; omitted |
| Whether `TOOLS.md` / `HEARTBEAT.md` / `BOOTSTRAP.md` appear on any platform | Explicitly *not* in persona folders; may still exist on a runtime home |
| Formal PASW JSON Schema / validator | Documentation-only subspec today |
| Settled product store for bot descriptions | Interim baseline is `roster.csv` plus the bot’s own quoted description |

`Templates/GUEST-ORIENTATION.md` is present on the live share (canonical source of each project’s `GUEST.md`). Full smoke-test prompt text from `Setup/SETUP.<Platform>.md` is not copied here; the four-step guide shape and the three step-4 checks are in §8.
