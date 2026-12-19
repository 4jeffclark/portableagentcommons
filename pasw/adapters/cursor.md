# Cursor adapter (informative)

Not part of the core PASW spec. Copy into `AGENTS.Cursor.md` and `Setup/SETUP.Cursor.md` on the workspace. Resolve `<share root>` from `pac.manifest.yaml` `root.folderName`, the projects folder from `projects.root` (default `Projects/`), and identities from `roster.csv` by `participant_id`.

## Pointer (`/join-pac`)

Cursor desktop joins a PASW workspace **only** when the user runs a user-level `/join-pac <pac-location> [project]` command, once per chat. A fresh chat starts clean with no PASW context.

Store the command at `~/.cursor/commands/join-pac.md` (Windows: `%USERPROFILE%\.cursor\commands\join-pac.md`). It is a command, not a Skill, so it is not eligible for “Sync Skills for Cloud Agents”. Drive or other storage files hold the rules; the command is a pointer.

Arguments:

- `<pac-location>`: where the PAC root lives, for example `gdrive:<folder-name>`, `local:<path>`, a folder URL, or a bare PAC folder name. If it is bare, check the active storage connector’s shared folders first, or ask if ambiguous. If it is omitted, ask which PAC location to join before reading any files.
- `[project]` (optional): the working project’s path under `projects.root`, or its id from `pac.manifest.yaml` `projects.items`. It sets the working project only and is not an access limit. If it is omitted, the request decides the project.

Command text (placeholders only):

```markdown
Join a PASW (Portable Agent Commons) workspace for this chat.

Arguments following this command: `<pac-location> [project]`
- `<pac-location>`: where the PAC root lives — e.g. `gdrive:<folder-name>`, `local:<path>`, a folder URL, or a bare PAC folder name (if bare, check the active storage connector's shared folders first, or ask if ambiguous). If omitted, ask which PAC location to join before reading any files.
- `[project]` (optional): the working project's path under `projects.root` or its id from `pac.manifest.yaml` `projects.items`. This sets the working project only; it is not an access limit. If omitted, the request decides the project.

Open `<pac-location>` using the matching connector or filesystem tool under the currently signed-in identity (do not assume a fixed account; verify against `roster.csv` once loaded). Rescan the PAC root starting from `pac.manifest.yaml`, then read `AGENTS.md` at its root and follow its start order and precedence. This command holds no rules; the PAC files are the source of truth.
```

Examples: `/join-pac gdrive:<share root> example-project`, `/join-pac local:<path>`.

Desktop reaches the share through the signed-in storage connector as the `share_identity` on the roster row whose `participant_id` is this Cursor surface (illustrative id `cursor.desktop`). `roster.csv` is owner-edited, and every participant may use every project. Do not look up that row by `platform` alone.

**Cursor cloud agents must not get shared-drive credentials** unless the owner explicitly provisions a roster work identity for that cloud agent. Project practice reaches cloud agents through the launch brief.

## `Setup/SETUP.Cursor.md`

Use [`../templates/Setup/SETUP.platform.template.md`](../templates/Setup/SETUP.platform.template.md):

1. Share or mount `<share root>` with the cursor row’s `share_identity`.
2. Owner adds a `roster.csv` row keyed by `participant_id` (illustrative id `cursor.desktop`; `type=Agent`, `platform=cursor`).
3. Install `~/.cursor/commands/join-pac.md` with the command text above. Platform file: `AGENTS.Cursor.md`.
4. Verify in one fresh chat: `/join-pac gdrive:<share root> <project>` (or `local:<path>`), then the three checks (start chain, persona/project context including `repo`, reversible write + cleanup).

If the storage connector is Google Drive, see [`google-drive.md`](google-drive.md) for owner-only trash and the `drive.file` scope troubleshooting note (signing in to Drive from Cursor desktop can overwrite a shared grant).
