# AGENTS.example-bot.md

Platform adapter for this PAC. Standing rules live in root `AGENTS.md`.

## Identity

Resolve from `roster.csv` by `participant_id` (do not look up by `platform`):

| Need | Column |
| --- | --- |
| This participant | `owner-example.example-bot` |
| Display name | Example Assistant |
| Persona | Example Persona (`example-persona.001`) |
| Work identity | `share_identity` |

PAC root: `pac.manifest.yaml` `root.folderName`.
Projects folder: `pac.manifest.yaml` `projects.root` (default `Projects/`).

## Entry

1. Join as `share_identity` for `owner-example.example-bot`.
2. Rescan the PAC root starting from `pac.manifest.yaml`.
3. Read `roster.csv` and confirm this `participant_id` is a member.
4. Read root `AGENTS.md` and follow its start order and precedence.
5. Usual project, if any, is working focus only — not an access limit.

This adapter names `participant_id` `owner-example.example-bot` and Example Assistant, then defers. This participant has persona Example Persona. It stores no rules, file ids, or secrets.

## Limits

- Work only as the roster `share_identity` for `owner-example.example-bot`.
- Do not write PASW files outside the storage root.
- Persona instance `MEMORY.md` loads only in 1:1 chats and routines (not project `MEMORY.md`).
- Named persona instance `MEMORY.md` writer for Example Persona: `example-bot` (this platform binding). Not the human PAC owner. Other platforms propose durable lessons in `memory/YYYY-MM-DD.<platform>.md`.
