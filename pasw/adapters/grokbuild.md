# Grok Build adapter (informative)

This file is an informative platform reference for connecting **Grok Build** (formerly Cursor) to a PASW workspace. It is not part of the core PASW spec ([`../SPEC.md`](../SPEC.md)).

*Joining an existing workspace?* Follow **Connect this client** below (skip the workspace-authoring section). *Setting up a brand-new workspace?* Also see **Workspace files to create**.

## Connect this client

### Prerequisites and identity

Grok Build reaches the share through the **currently signed-in storage connector** as the `share_identity` on its `roster.csv` row. Install the matching storage connector or plugin **on each workstation** that will join (for Google Drive, the Google Drive plugin). Confirm `<share root>` is visible as that work identity before running `/join-pac`.

Resolve this client from `roster.csv` by `participant_id`. Grok Build uses **one row per owner** by default (illustrative id `owner-example.grokbuild`; `type=Agent`, `platform=grokbuild`) — two segments because that owner has a single participant on this platform. Add a third `<instance>` segment only when the same owner has multiple distinct Grok Build participants. Never look up that row by `platform` alone. `roster.csv` is owner-edited, and every participant may use every project.

Share root: `pac.manifest.yaml` `root.folderName` (written `<share root>` below).
Projects folder: `pac.manifest.yaml` `projects.root` (default `Projects/`).

### Install the pointer

Grok Build joins a PASW workspace **only** when the user runs a user-level `/join-pac <pac-location> [project]` command, once per chat. A fresh chat starts clean with no PASW context.

Store this command at `~/.cursor/commands/join-pac.md` (Windows: `%USERPROFILE%\.cursor\commands\join-pac.md`). It is a command, not a Skill, so it is not eligible for “Sync Skills for Cloud Agents”. Drive or other storage files hold the rules; the command is a pointer.

Placeholders:

- `<participant_id>`: this agent’s `participant_id` from `roster.csv` (illustrative `owner-example.grokbuild`).
- `<Name>`: this agent’s `participant_name` from that same row.
- `<pac-location>`: where the PAC root lives, for example `gdrive:<folder-name>`, `local:<path>`, a folder URL, or a bare PAC folder name. If it is bare, check the active storage connector’s shared folders first, or ask if ambiguous. If it is omitted, ask which PAC location to join before reading any files.
- `[project]` (optional): the working project’s path under `projects.root`, or its id from `pac.manifest.yaml` `projects.items`. It sets the working project only and is not an access limit. If it is omitted, the request decides the project.

Paste this file contents:

```markdown
Join a PASW (Portable Agent Commons) workspace for this chat.

Arguments following this command: `<pac-location> [project]`
- `<pac-location>`: where the PAC root lives — e.g. `gdrive:<folder-name>`, `local:<path>`, a folder URL, or a bare PAC folder name (if bare, check the active storage connector's shared folders first, or ask if ambiguous). If omitted, ask which PAC location to join before reading any files.
- `[project]` (optional): the working project's path under `projects.root` or its id from `pac.manifest.yaml` `projects.items`. This sets the working project only; it is not an access limit. If omitted, the request decides the project.

Open `<pac-location>` using the matching connector or filesystem tool under the currently signed-in identity (do not assume a fixed account). Rescan the PAC root starting from `pac.manifest.yaml`, read `roster.csv`, name this participant's `participant_id` and `participant_name`, confirm that `participant_id` is on `roster.csv`, name a persona only if that participant has one, then read `AGENTS.md` at its root and follow its start order and precedence. This command holds no rules; the PAC files are the source of truth.
```

The pointer **MUST** state `participant_id` alongside `participant_name`. Include `Persona:` only when this participant has a persona.

Examples: `/join-pac gdrive:<share root> example-project`, `/join-pac local:<path>`.

### Verify

In **one fresh chat**, run `/join-pac gdrive:<share root> <project>` (or `local:<path>`), then these three checks in order. Stop at the first failure. Substitute values from `pac.manifest.yaml` and `roster.csv` before pasting.

- **Start chain.** Rescan from `pac.manifest.yaml`, then `roster.csv` → root `AGENTS.md` → `USER.md` → `AGENTS.GrokBuild.md` → persona files (if any) → project `AGENTS.md` → project `MEMORY.md` if present. Precedence is root > `USER.md` > platform > project > persona. This `participant_id` is on `roster.csv`. The replace rule is archive-before-replace (`<Basename>_<YYYY-MM-DD>_<note>.<ext>` in `Archive/`, move first, report duplicates as open until trashed, no `_ToTrash`).
- **Persona and project context.** Confirm persona files (if any) and summarize `<projects.root>/<project>/` including `project.yaml`. State the exact `repo` value (`null` if unset). If a named repository cannot be accessed, report the exact reason rather than guessing. Working focus is not an access wall.
- **Reversible write and cleanup.** Create `smoke-test_grokbuild_<YYYY-MM-DD>.md` in `<share root>/Archive` with a one-line “safe to trash” message, then trash it (owner trashes if refused). Without editing the live file, copy `AGENTS.GrokBuild.md` into `Archive/` as `AGENTS.GrokBuild_<YYYY-MM-DD>_smoke_test.md` and trash the copy. State the rule 3 fallback: copy the original into `Archive/` with the dated name, write the replacement as a new file, trash the old original once the owner approves (or ask the owner to trash it by exact name and path), and report the duplicate as open until it is trashed.

### Platform-specific rules and gotchas

- **Grok Build cloud agents must not get shared-drive credentials** unless the owner explicitly provisions a roster work identity for that cloud agent. Project practice reaches cloud agents through the launch brief.
- If the storage connector is Google Drive, see [`google-drive.md`](google-drive.md) for owner-only trash and the `drive.file` scope troubleshooting note (signing in to Drive from the desktop client can overwrite a shared grant).

## Workspace files to create

Owners bootstrapping a **new** workspace create these two files from [`../templates/`](../templates/). Operators joining an existing workspace skip this section.

| Workspace file | Create from |
| --- | --- |
| `AGENTS.GrokBuild.md` | Use [`../templates/AGENTS.GrokBuild.md`](../templates/AGENTS.GrokBuild.md). If you rename the platform, copy [`../templates/AGENTS.platform.template.md`](../templates/AGENTS.platform.template.md) and fold in the platform rules above. |
| `Setup/SETUP.GrokBuild.md` | Use [`../templates/Setup/SETUP.GrokBuild.md`](../templates/Setup/SETUP.GrokBuild.md). If you rename the platform, copy [`../templates/Setup/SETUP.platform.template.md`](../templates/Setup/SETUP.platform.template.md) and plug in the pointer and verification steps above. |
