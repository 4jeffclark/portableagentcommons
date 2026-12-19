# Grok web adapter (informative)

Not part of the core PASW spec. Copy into `AGENTS.Grok.md` and `Setup/SETUP.Grok.md` on the workspace. Resolve `<share root>` from `pac.manifest.yaml` `root.folderName`, the projects folder from `projects.root` (default `Projects/`), and identities from `roster.csv` by `participant_id`.

## Pointer (project Instructions)

The project **Instructions** field is a short adapter only. Agents cannot edit it; they propose text and the owner pastes it.

```text
Project: <share root>/<projects.root>/<project>. Before anything else, use the signed-in storage connector as roster share_identity for this participant_id to rescan the shared folder <share root>, read AGENTS.md at its root, and follow its start order and precedence. This field holds no rules.
```

`<share root>` = `pac.manifest.yaml` `root.folderName`.  
`<projects.root>` = `pac.manifest.yaml` `projects.root` (default `Projects/`).  
`<project>` = working focus (path under `projects.root` or a `projects.items[]` id). It is **not** an access limit: every agent on `roster.csv` may use every project in the share. Look up this grok-web row by `participant_id`, not by `platform`.

The path names this chat’s usual project. It must not become the long-term store of rules.

## `Setup/SETUP.Grok.md`

Use [`../templates/Setup/SETUP.platform.template.md`](../templates/Setup/SETUP.platform.template.md):

1. Share or mount `<share root>` with this row’s `share_identity` (Drive binding: [`google-drive.md`](google-drive.md)).
2. Owner adds a `roster.csv` row keyed by `participant_id` (illustrative `grok.ExampleProject`; `type=Agent`, `platform=grok-web`, `share_identity` = work identity, `owner` = PAC owner `participant_id`).
3. Paste the Instructions snippet above. Platform file: `AGENTS.Grok.md` from [`../templates/AGENTS.platform.template.md`](../templates/AGENTS.platform.template.md).
4. Verify with the three checks (start chain, persona/project context including `project.yaml` `repo`, reversible write + cleanup).

`participant_id` values for this platform commonly look like `grok.<ProjectFolder>` where the second token is the native Grok web **project name**. That token is not a PAC-wide field name and is not an access wall.

If the storage connector is Google Drive, see [`google-drive.md`](google-drive.md) for owner-only trash and the `drive.file` scope troubleshooting note.
