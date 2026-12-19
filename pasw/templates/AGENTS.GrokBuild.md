# AGENTS.GrokBuild.md

Platform adapter for this PAC. Standing rules live in root `AGENTS.md`.

## Identity

Resolve from `roster.csv` by `participant_id` (do not look up by `platform`):

| Need | Column |
| --- | --- |
| This participant | `owner-example.grokbuild` |
| Display name | `participant_name` for that row |
| Persona | name a persona only when this participant has one |
| Work identity | `share_identity` |

PAC root: `pac.manifest.yaml` `root.folderName`.
Projects folder: `pac.manifest.yaml` `projects.root` (default `Projects/`).

## Entry

1. Join as `share_identity` for `owner-example.grokbuild`.
2. Rescan the PAC root starting from `pac.manifest.yaml`.
3. Read `roster.csv` and confirm this `participant_id` is a member.
4. Read root `AGENTS.md` and follow its start order and precedence.
5. Usual project, if any, is working focus only — not an access limit.

This adapter names `participant_id` `owner-example.grokbuild` and `participant_name` for that row, then defers. It names a persona only when this participant has one. It stores no rules, file ids, or secrets.

## Limits

- Work only as the roster `share_identity` for `owner-example.grokbuild`.
- Do not write PASW files outside the storage root.
- Persona instance `MEMORY.md` loads only in 1:1 chats and routines (not project `MEMORY.md`).
- When this participant has a persona: named persona instance `MEMORY.md` writer is that persona’s designated platform binding named in this file. Not the human PAC owner.
