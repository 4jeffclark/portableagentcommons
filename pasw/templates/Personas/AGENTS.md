# Personas

Line folders live here. Roster fields are not persona paths: `roster.csv` has no `persona_line` or `instance_id` columns.

## Start (when the agent has a persona)

1. This file.
2. Line: `Personas/<line>/SOUL.md` then `IDENTITY.md`.
3. Instance: `Personas/<line>/<line>.<NNN>/BINDING.md`.
4. `MEMORY.md` **only in 1:1 chats and routines**, never in group rooms.
5. `memory/` for today and yesterday, all platforms (`memory/YYYY-MM-DD.<platform>.md`).
6. `REQUISITIONS.md` when this persona takes a work queue.

## Loading `MEMORY.md`

- Append-only dated lessons; do not rewrite. Approximate budget ~150 lines; the owner prunes.
- Single writer: the persona’s designated owner writer (named in `AGENTS.<Platform>.md`). Other platforms propose lines in daily notes.
- Daily notes are append-only. Tag entries with the project when this persona serves several projects.

## Layout

See the `example-persona/` starter line. Skills for a persona live in share-root `Skills/` with `metadata.scope: persona:<line>`, not under this folder.

`BINDING.md` uses the whole-PAC model (`Projects: any in the PAC`). It is start notes, not an access-control list.

At most one agent per persona per deployment. All agents on this storage root form one deployment.
