# AGENTS.example-bot.md

Platform adapter for this PAC. Standing rules live in root `AGENTS.md`.

## Identity

Resolve from `roster.csv` by `participant_id` (do not look up by `platform`):

| Need | Column |
| --- | --- |
| This participant | `example-bot.001.example` |
| Display name | `participant_name` for that row |
| Persona | Example Assistant (`example-persona.001`) |
| Work identity | `share_identity` |

PAC root: `pac.manifest.yaml` `root.folderName`.
Projects folder: `pac.manifest.yaml` `projects.root` (default `Projects/`).

## Entry

1. Join as `share_identity` for `example-bot.001.example`.
2. Rescan the PAC root starting from `pac.manifest.yaml`.
3. Read `roster.csv` and confirm this `participant_id` is a member.
4. Read root `AGENTS.md` and follow its start order and precedence.
5. Usual project, if any, is working focus only — not an access limit.

This adapter names `participant_name` and the PAC, then defers. This participant has persona Example Assistant. It stores no rules, file ids, or secrets.

## Limits

- Work only as the roster `share_identity` for `example-bot.001.example`.
- Do not write PASW files outside the storage root.
- `MEMORY.md` loads only in 1:1 chats and routines.
- Named `MEMORY.md` writer for Example Assistant: `example-bot` (this platform binding). Not the human PAC owner. Other platforms propose durable lessons in `memory/YYYY-MM-DD.<platform>.md`.
