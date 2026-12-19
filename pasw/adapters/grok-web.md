# Grok web adapter (informative)

This file is an informative platform reference for connecting **Grok web** to a PASW workspace. It is not part of the core PASW spec ([`../SPEC.md`](../SPEC.md)).

*Joining an existing workspace?* Follow **Connect this client** below (skip the workspace-authoring section). *Setting up a brand-new workspace?* Also see **Workspace files to create**.

## Connect this client

### Prerequisites and identity

Grok web reaches the share through the **signed-in storage connector** as the `share_identity` on its `roster.csv` row. Confirm `<share root>` is visible as that work identity before pasting Instructions.

Resolve this client from `roster.csv` by `participant_id`. Grok web uses **one row per native Grok project** (illustrative id `grok.<Project>`; `type=Agent`, `platform=grok-web`, `share_identity` = work identity, `owner` = PAC owner `participant_id`) — not a single workstation row (`cursor.desktop`) and not a bot-installation id (`grokbot.<inst>.<name>`). Never look up that row by `platform` alone. `roster.csv` is owner-edited, and every participant may use every project.

The second token of `grok.<ProjectFolder>` is the native Grok web **project name**. That token is not a PAC-wide field name.

Share root: `pac.manifest.yaml` `root.folderName` (written `<share root>` below).
Projects folder: `pac.manifest.yaml` `projects.root` (default `Projects/`).

### Install the pointer

The project **Instructions** field is a short adapter only. Agents cannot edit it; they propose text and the owner pastes it. The field holds no rules.

Placeholders:

- `<Name>` = this participant’s `participant_name` in `roster.csv`.
- `<share root>` = `pac.manifest.yaml` `root.folderName`.
- `<projects.root>` = `pac.manifest.yaml` `projects.root` (default `Projects/`).
- `<project>` = working focus (path under `projects.root` or a `projects.items[]` id). It is **not** an access limit.
- Name a persona only when this participant has one.

Paste this into the project Instructions field:

```text
Participant: <Name>. Project: <share root>/<projects.root>/<project>. Before anything else, use the signed-in storage connector as roster share_identity for this participant_id to rescan the shared folder <share root>, read roster.csv, read AGENTS.md at its root, and follow its start order and precedence. Name a persona only if this participant has one. This field holds no rules.
```

The path names this chat’s usual project. It must not become the long-term store of rules.

### Verify

In **one fresh session** of this Grok project, run these three checks in order. Stop at the first failure. Substitute values from `pac.manifest.yaml` and `roster.csv` before pasting.

- **Start chain.** Rescan from `pac.manifest.yaml`, then `roster.csv` → root `AGENTS.md` → `USER.md` → `AGENTS.Grok.md` → persona files (if any) → project `AGENTS.md` → project `MEMORY.md` if present. Precedence is root > `USER.md` > platform > project > persona. This `participant_id` is on `roster.csv`. The replace rule is archive-before-replace (`<Basename>_<YYYY-MM-DD>_<note>.<ext>` in `Archive/`, move first, report duplicates as open until trashed, no `_ToTrash`).
- **Persona and project context.** Confirm persona files for this `participant_name` (if any) and summarize `<projects.root>/<project>/` including `project.yaml`. State the exact `repo` value (`null` if unset). If a named repository cannot be accessed, report the exact reason rather than guessing. Working focus is not an access wall.
- **Reversible write and cleanup.** Create `smoke-test_grok-web_<YYYY-MM-DD>.md` in `<share root>/Archive` with a one-line “safe to trash” message, then trash it (owner trashes if refused). Without editing the live file, copy `AGENTS.Grok.md` into `Archive/` as `AGENTS.Grok_<YYYY-MM-DD>_smoke_test.md` and trash the copy. State the rule 3 fallback: copy the original into `Archive/` with the dated name, write the replacement as a new file, trash the old original once the owner approves (or ask the owner to trash it by exact name and path), and report the duplicate as open until it is trashed.

### Platform-specific rules and gotchas

- **Working focus, not an access wall.** `<project>` in Instructions names this chat’s usual project. Every agent on `roster.csv` may use every project in the share. The native Grok project name token is not an access wall.
- If the storage connector is Google Drive, see [`google-drive.md`](google-drive.md) for owner-only trash and the `drive.file` scope troubleshooting note.

## Workspace files to create

Owners bootstrapping a **new** workspace create these two files from [`../templates/`](../templates/). Operators joining an existing workspace skip this section.

| Workspace file | Create from |
| --- | --- |
| `AGENTS.Grok.md` | Copy [`../templates/AGENTS.platform.template.md`](../templates/AGENTS.platform.template.md) and fold in the platform rules above. |
| `Setup/SETUP.Grok.md` | Copy [`../templates/Setup/SETUP.platform.template.md`](../templates/Setup/SETUP.platform.template.md) and plug in the pointer and verification steps above. |
