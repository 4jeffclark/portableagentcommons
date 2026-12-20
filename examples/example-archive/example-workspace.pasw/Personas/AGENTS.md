# Personas

Line folders live here. Roster fields are not persona paths: `roster.csv` has no `persona_line` or `instance_id` columns.

**Forbidden in any persona line folder or instance folder:** `AGENTS.md` (the context chain owns that name), `USER.md` (one shared file at the storage root), `TOOLS` / `HEARTBEAT` / `BOOT` / `BOOTSTRAP` (platform matters go in `AGENTS.<Platform>.md` or are omitted).

## Start (when the agent has a persona)

1. This file.
2. Line: `Personas/<line>/SOUL.md` then `IDENTITY.md`.
3. Instance state: `Personas/<line>/<line>.<NNN>/MEMORY.md` **only in 1:1 chats and routines**, never in group rooms (not project `MEMORY.md`).
4. `memory/` for today and yesterday, all platforms (`memory/YYYY-MM-DD.<platform>.md`).
5. `REQUISITIONS.md` when this persona takes a work queue.

## Loading persona instance `MEMORY.md`

- Append-only dated lessons; do not rewrite. Approximate budget ~150 lines; the owner prunes.
- Single writer: the persona’s designated **platform binding** (named in `AGENTS.<Platform>.md`). Not the human PAC owner. Other platforms propose durable lessons in daily notes.
- Daily notes are append-only. Tag entries with the project when this persona serves several projects.

## Layout

See the `example-persona/` starter line (`SOUL.md`, `IDENTITY.md`, `Archive/`, and an instance folder for `MEMORY.md` and `memory/`). Do not add `AGENTS.md` under a line or instance. Skills for a persona live in share-root `Skills/` with `metadata.scope: persona:<line>`, not under this folder.

An instance folder (`Personas/<line>/<line>.<NNN>/`) holds instance state only: `MEMORY.md`, `memory/`, and optional `REQUISITIONS.md`. Access is whole-PAC (`Projects: any under projects.root`). An instance folder is not an access-control list.

Any number of agent instances may use the same persona line. They share `Personas/<line>/` for the line definition and use distinct `Personas/<line>/<line>.<NNN>/` folders for individual instance state.
