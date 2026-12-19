# `AGENTS.<Platform>.md`

Platform adapter for this PAC. Copy to `AGENTS.<Platform>.md` at the storage root. Replace `<Platform>` with the product name (no spaces).

This file holds **limits and entry points only**. Standing rules live in root `AGENTS.md`.

## Identity

Resolve from `roster.csv` by `participant_id` (do not hardcode accounts; do not look up by `platform`, which may match several rows):

| Need | Column |
| --- | --- |
| This participant | row whose `participant_id` matches this agent |
| Display name | `participant_name` for that row |
| Persona | name a persona only when this participant has one |
| Work identity | `share_identity` |
| Owner | Human row whose `owner` column is empty (or equals its own `participant_id`) |
| Role | `role` |

PAC root: `pac.manifest.yaml` `root.folderName`.  
Projects folder: `pac.manifest.yaml` `projects.root` (default `Projects/`).

## Entry

1. Join as `share_identity` for this `participant_id`.
2. Rescan the PAC root starting from `pac.manifest.yaml`.
3. Read `roster.csv` and confirm this `participant_id` is a member.
4. Read root `AGENTS.md` and follow its start order and precedence.
5. Usual project, if any, is working focus only — not an access limit.

This adapter names `participant_id` and `participant_name` and the PAC, then defers. It names a persona only when this participant has one. It stores no rules, file ids, or secrets.

The product pointer field **MUST** state `participant_id` alongside `participant_name`. Include `Persona:` only when this participant has a persona.

## Limits

- Work only as the roster `share_identity` for this `participant_id`.
- Do not write PASW files outside the storage root.
- Persona instance `MEMORY.md` loads only in 1:1 chats and routines (not project `MEMORY.md`).
- When this participant has a persona: named persona instance `MEMORY.md` writer is that persona’s **designated platform binding** named in this file (the binding that owns this persona on this PAC). Not the human PAC owner. Other platforms propose durable lessons in `memory/YYYY-MM-DD.<platform>.md`.
