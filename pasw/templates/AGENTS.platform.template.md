# AGENTS.\<Platform\>.md

Platform adapter for this PAC. Copy to `AGENTS.<Platform>.md` at the storage root. Replace `<Platform>` with the product name (no spaces).

This file holds **limits and entry points only**. Standing rules live in root `AGENTS.md`.

## Identity

Resolve from `roster.csv` (do not hardcode accounts):

| Need | Column |
| --- | --- |
| Persona display name | `participant_name` for this platform row |
| Work identity | `share_identity` |
| Owner | row whose `owner` column is empty |
| Role | `role` |

PAC root: `pac.manifest.yaml` `root.folderName`.

## Entry

1. Join as `share_identity` for this row.
2. Rescan the PAC root starting from `pac.manifest.yaml`.
3. Read root `AGENTS.md` and follow its start order and precedence.
4. Usual project, if any, is working focus only — not an access limit.

This adapter names the persona and the PAC, then defers. It stores no rules, file ids, or secrets.

## Limits

- Work only as the roster `share_identity` for this platform.
- Do not write PASW files outside the storage root.
- `MEMORY.md` loads only in 1:1 chats and routines.
- Named owner writer for this persona (if any): the owner participant in `roster.csv`. Other platforms propose lines in daily notes.
