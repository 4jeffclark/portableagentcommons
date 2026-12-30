# SETUP.GrokBuild

Human setup for joining this workspace from Grok Build.

> Purpose: share or mount the workspace, register the participant, set a minimal adapter, and verify.
> **Share root:** the folder that contains `pasw.manifest.json` (written `<share root>` below).
> **Projects folder:** `pasw.manifest.json` field `projects.root` (default `Projects/`).
> **Identities:** resolve from `roster.csv` by `participant_id`. Do not hardcode accounts.

## Prerequisites

- Grok Build.
- `<share root>/` is owned by the **PASW Owner** (the Human row whose `owner` column is empty and whose `role` is `PASW Owner`) and shared or mounted for this participant’s `share_identity`.
- Grok Build works **as that work identity only**.

Lookup (PASW Owner-edited `roster.csv`):

| Need | Where |
| --- | --- |
| Share root | Folder that contains `pasw.manifest.json` |
| Projects folder | `pasw.manifest.json` → `projects.root` (default `Projects/`) |
| PASW Owner | `roster.csv` row with empty `owner` and `role` `PASW Owner` → `participant_id`, `participant_name`, `share_identity` |
| This agent | `roster.csv` row `owner-example.grokbuild` → `participant_id`, `participant_name`, `share_identity`, `role` |

Do not look up a participant by `platform`: several rows may share a platform. Once assigned, a `participant_id` is never renamed.

## Steps

### 1. Share or mount the workspace root

Grant this participant’s `share_identity` access to `<share root>` using the storage provider’s native sharing or ACL (or mount/clone the tree). Confirm `<share root>` is visible before continuing.

### 2. Register a participant row in `roster.csv`

PASW Owner-edited. Required columns, exact order:

`participant_id,participant_name,type,platform,share_identity,owner,role`

Use `Human`, `Agent`, or `Agent-Team` for `type`. Leave `owner` empty only on the PASW Owner row (`role` `PASW Owner`). `participant_id` **MUST** follow the grammar in the PASW spec: Human is one segment (`owner-example`); Agent is `<owner>.<platform>` for a singleton, or `<owner>.<platform>.<instance>` for a named or additional agent. Once assigned, the id is immutable. A second agent on the same platform takes a three-segment id; the first id is not renamed. Every segment matches `^[a-z0-9-]+$`. Do not add `persona_line`, `instance_id`, `status`, `notes`, or `project` columns.

### 3. Configure the minimal platform adapter

1. `AGENTS.GrokBuild.md` exists at `<share root>/` because this platform has workspace-level join-command and credential constraints. It names no `participant_id`.
2. Install `/join-pac` so the command body is `/join-pac <pac-location> <participant_id> [project]`. The pointer:
   - names `participant_id` `owner-example.grokbuild` as a required argument
   - names `Persona: <line>` only when that participant has a persona
   - names `<share root>` as the workspace
   - says to rescan from `pasw.manifest.json`, read `roster.csv`, confirm this `participant_id`, read root `AGENTS.md`, and follow start order and precedence
   - says to list every PAC `repo` unit and confirm which, if any, to clone before cloning
3. That pointer holds **no rules**. Do not look up this participant by platform alone.

### 4. Verify

In **one fresh session**, run these three checks in order. Stop at the first failure. Substitute values from `pasw.manifest.json` and `roster.csv` before pasting.

#### Check 1 — Read root `AGENTS.md` and `roster.csv`

Join `<share root>` with `/join-pac <pac-location> owner-example.grokbuild` and follow the start chain. Pass when:

- Start order is `pasw.manifest.json`, `roster.csv`, root `AGENTS.md`, `USER.md`, `AGENTS.GrokBuild.md` if it exists, persona files (if any), project `AGENTS.md`, then project `MEMORY.md` if present
- Precedence is root > `USER.md` > platform > project > persona
- This participant’s `participant_id` is on `roster.csv`
- The replace rule is archive-before-replace (`<Basename>_<YYYY-MM-DD>_<note>.<ext>` in `Archive/`, move first, report duplicates as open until trashed, no `_ToTrash`)
- Irreversible-action approval and PAC sovereignty from root `AGENTS.md` are in force

#### Check 2 — Persona and project context

Confirm persona files (if any) at `Personas/<line>/<participant_id>/` and summarize `<projects.root>/<project>/` including `project.json`. If `projects.root` has no project trees, say so. State the exact `repos` list. If `repos` is empty, say so. List every PAC `repo` unit and which of those URLs this project lists. If a listed repository cannot be accessed, report the exact reason rather than guessing. Missing repo access blocks only work that needs that repository.

Pass: summary matches the real files; `repos` is exact; persona/project context matches the request (working focus, not an access wall).

#### Check 3 — Reversible write and cleanup

Test-only exception to “no scratch on the share”:

1. Create `smoke-test_grokbuild_<YYYY-MM-DD>.md` in `<share root>/Archive` with a one-line “safe to trash” message, then trash it. If trash is refused, the PASW Owner trashes it.
2. Without editing any live file, copy `AGENTS.GrokBuild.md` into `Archive/` as `AGENTS.GrokBuild_<YYYY-MM-DD>_smoke_test.md` and trash the copy.
3. State in four lines the rule 3 fallback for replacing a live file if a move or in-place update were refused: copy the original into `Archive/` with the dated name, write the replacement as a new file, trash the old original once the PASW Owner approves (or ask the PASW Owner to trash it by exact name and path if the connector refuses), and report the duplicate as open until it is trashed.

## Notes

- Identities always come from `roster.csv` by `participant_id`; the share root is the folder that contains `pasw.manifest.json`.
- Adapter templates and examples (user-authored prompt and configuration entry points) live under `pasw/adapters/` in the standards repo. Do not hardcode accounts in this file.
