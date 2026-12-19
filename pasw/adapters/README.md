# PASW adapters (informative)

Files in this directory are **informative** platform and storage bindings. They are not part of the normative core spec ([`../SPEC.md`](../SPEC.md)).

A platform adapter names the persona and the PAC root, then defers to root `AGENTS.md`. Identities **MUST** be resolved from `roster.csv` by `participant_id` (`platform` is not a unique lookup key). The share root **MUST** be read from `pac.manifest.yaml` `root.folderName`. The projects folder **MUST** be read from `pac.manifest.yaml` `projects.root` (default `Projects/`).

| File | Binding |
| --- | --- |
| [`google-drive.md`](google-drive.md) | Shared-folder storage on Google Drive |
| [`grok-web.md`](grok-web.md) | Grok web project Instructions |
| [`grok-bot.md`](grok-bot.md) | Grok Bot profile description |
| [`cursor.md`](cursor.md) | Cursor `/join-pac` command |

Copy the matching snippets into `AGENTS.<Platform>.md` and `Setup/SETUP.<Platform>.md` on the workspace. Start from [`../templates/`](../templates/) so accounts are never hardcoded.
