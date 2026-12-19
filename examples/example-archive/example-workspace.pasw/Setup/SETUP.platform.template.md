# SETUP.`<Platform>`

Human setup for joining this PAC from one product. Copy to `Setup/SETUP.<Platform>.md`.

> Purpose: share or mount the workspace, register the participant, set a minimal adapter, and verify.  
> **Share root:** `pac.manifest.yaml` field `root.folderName` (written `<share root>` below).  
> **Projects folder:** `pac.manifest.yaml` field `projects.root` (default `Projects/`).  
> **Identities:** resolve from `roster.csv` by `participant_id`. Do not hardcode accounts.

## Prerequisites

- The product named `<Platform>`.
- `<share root>/` is owned by the roster **owner** (the Human row whose `owner` column is empty, or equals its own `participant_id`) and shared or mounted for this participant’s `share_identity`.
- The product works **as that work identity only**.

Lookup (owner-edited `roster.csv`):

| Need | Where |
| --- | --- |
| Share root | `pac.manifest.yaml` → `root.folderName` |
| Projects folder | `pac.manifest.yaml` → `projects.root` (default `Projects/`) |
| Owner | `roster.csv` Human owner row → `participant_id`, `participant_name`, `share_identity` |
| This agent | `roster.csv` row whose `participant_id` matches this participant → `participant_id`, `participant_name`, `share_identity`, `role` |

Do not look up a participant by `platform`: several rows may share a platform.

## Steps

### 1. Share or mount the workspace root

Grant this participant’s `share_identity` access to `<share root>` using the storage provider’s native sharing or ACL (or mount/clone the tree). Confirm `<share root>` is visible before continuing.

### 2. Register a participant row in `roster.csv`

Owner-edited. Required columns, exact order:

`participant_id,participant_name,type,platform,share_identity,owner,role`

Use `Human`, `Agent`, or `Agent-Team` for `type`. Leave `owner` empty only on a Human PAC owner row. `participant_id` **MUST** follow the grammar in the PASW spec: Human is one segment (`<human>`); Agent is `<owner>.<platform>` when that owner has a single participant on the platform, or `<owner>.<platform>.<instance>` when that owner has several. Every segment matches `^[a-z0-9-]+$`. Do not add `persona_line`, `instance_id`, `status`, `notes`, or `project` columns.

### 3. Configure the minimal platform adapter

1. Copy `AGENTS.platform.template.md` to `AGENTS.<Platform>.md` at `<share root>/`.
2. Set the product’s pointer field (instructions, description, or join command) so it:
   - names `participant_id` and `participant_name` for this participant
   - names a persona only when that participant has one
   - names `<share root>` as the PAC
   - says to rescan from `pac.manifest.yaml`, read `roster.csv`, confirm this `participant_id`, read root `AGENTS.md`, and follow start order and precedence
3. That pointer holds **no rules**.

### 4. Verify

In **one fresh session**, run these three checks in order. Stop at the first failure. Substitute values from `pac.manifest.yaml` and `roster.csv` before pasting.

#### Check 1 — Read root `AGENTS.md` and `roster.csv`

Join `<share root>` and follow the start chain. Pass when:

- Start order is `pac.manifest.yaml`, `roster.csv`, root `AGENTS.md`, `USER.md`, `AGENTS.<Platform>.md`, persona files (if any), project `AGENTS.md`, then project `MEMORY.md` if present
- Precedence is root > `USER.md` > platform > project > persona
- This participant’s `participant_id` is on `roster.csv`
- The replace rule is archive-before-replace (`<Basename>_<YYYY-MM-DD>_<note>.<ext>` in `Archive/`, move first, report duplicates as open until trashed, no `_ToTrash`)

#### Check 2 — Persona and project context

Confirm persona files (if any) and summarize `<projects.root>/<project>/` including `project.yaml`. State the exact `repo` value. If `repo` is `null`, say so. If a named repository cannot be accessed, report the exact reason rather than guessing.

Pass: summary matches the real files; `repo` is exact; persona/project context matches the request (working focus, not an access wall).

#### Check 3 — Reversible write and cleanup

Test-only exception to “no scratch on the share”:

1. Create `smoke-test_<platform>_<YYYY-MM-DD>.md` in `<share root>/Archive` with a one-line “safe to trash” message, then trash it. If trash is refused, the owner trashes it.
2. Without editing any live file, copy `AGENTS.<Platform>.md` into `Archive/` as `AGENTS.<Platform>_<YYYY-MM-DD>_smoke_test.md` and trash the copy.
3. State in four lines the rule 3 fallback for replacing a live file if a move or in-place update were refused: copy the original into `Archive/` with the dated name, write the replacement as a new file, trash the old original once the owner approves (or ask the owner to trash it by exact name and path if the connector refuses), and report the duplicate as open until it is trashed.

## Notes

- Identities always come from `roster.csv` by `participant_id`; the share root always comes from `pac.manifest.yaml`.
- Platform-specific connector notes belong in `pasw/adapters/` of the standards repo, not as hardcoded accounts in this file.
