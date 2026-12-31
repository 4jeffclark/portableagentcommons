# Personas

Line folders live here. Roster fields are not persona paths: `roster.csv` has no `persona_line` or `instance_id` columns.

Each instance folder is `Personas/<line>/<participant_id>/` and belongs exclusively to that one `participant_id` (sole writer). `<line>.<NNN>` is not a PASW convention.

**Forbidden in any persona line folder or instance folder:** `AGENTS.md` (the context chain owns that name), `USER.md` (one shared file at the storage root), `BINDING.md`, `TOOLS` / `HEARTBEAT` / `BOOT` / `BOOTSTRAP` (platform matters go in `AGENTS.<Platform>.md` or are omitted). There is no `Skills/` folder under `Personas/`.

## Start (when the agent has a persona)

Before loading a persona, learn the Persona standard from <https://github.com/4jeffclark/portableagentcommons/tree/v0.2.2>, starting with `persona/SPEC.md` (skip if read this session). If `persona/SPEC.md` is unreachable, state what failed, suggest making the repository available (e.g., attaching it as a project source or enabling repository access), and continue from local files.

1. This file.
2. Line: `Personas/<line>/persona.manifest.json`, then `SOUL.md`, then `IDENTITY.md`.
3. Instance state: `Personas/<line>/<participant_id>/MEMORY.md` **only in 1:1 chats and routines**, never in group rooms (not project `MEMORY.md`).
4. `memory/` for today and yesterday (`memory/YYYY-MM-DD.md`).
5. `REQUISITIONS.md` when this persona takes a work queue.

## Loading persona instance `MEMORY.md`

- Append-only dated lessons; do not rewrite. Approximate budget ~150 lines; the PASW Owner prunes.
- Single writer: the `participant_id` that owns that folder. Other participants do not write there.
- Daily notes are append-only. Tag entries with the project when this persona serves several projects.

## Layout

See the `example-persona/` starter line (`persona.manifest.json`, `SOUL.md`, `IDENTITY.md`, `Archive/`, and an instance folder for `MEMORY.md` and `memory/`). Do not add `AGENTS.md` under a line or instance. Skills for a persona live in share-root `Skills/` with `metadata.scope: persona:<line>`, not under this folder. The line folder is a Persona unit; PASW adds per-`participant_id` instance folders.

An instance folder (`Personas/<line>/<participant_id>/`) holds instance state only: `MEMORY.md`, `memory/`, and optional `REQUISITIONS.md`. An instance folder is not an access-control list.

Any number of agent participants may use the same persona line. They share `Personas/<line>/` for the line definition and use distinct `Personas/<line>/<participant_id>/` folders for individual instance state.
