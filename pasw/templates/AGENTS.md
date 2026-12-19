# AGENTS.md

Common contract for every agent and human on this PAC. This file names no AI platform, tool, or connector.

**Precedence:** root (this file) > `USER.md` directives > platform (`AGENTS.<Platform>.md`) > project > persona.

Persona files control voice and style only. They never override this file, `USER.md` approval gates, or project rules.

## Start order

1. Rescan this storage root. Start from `pac.manifest.yaml`. Do not reuse file ids or paths from a prior session. Every project here is open to every participant on `roster.csv`; persona, role, and the request decide which projects to work in.
2. Read this `AGENTS.md`, then `USER.md`.
3. Read the matching `AGENTS.<Platform>.md` if it exists.
4. If you have a persona: read `Personas/AGENTS.md`, then the line `Personas/<line>/SOUL.md` → `IDENTITY.md`, then the instance `Personas/<line>/<line>.<NNN>/BINDING.md` → `MEMORY.md` (only in 1:1 chats and routines; never group rooms) → `memory/` for today and yesterday (`memory/YYYY-MM-DD.<platform>.md`, all platforms). Read `REQUISITIONS.md` when that persona takes a work queue.
5. For each project you work in, read that project-root `AGENTS.md` (if present) and note skills in `Skills/` whose scope covers this persona line or those projects.
6. Apply precedence, then do the requested work.

## Shared work patterns

1. **Rescan every session** — live storage-root state is source of truth.
2. **Workspace boundary** — project files only under `Projects/<project>/`.
3. **Archive-before-replace** — before replacing a live file, archive it into the unit’s `Archive/` as `<Basename>_<YYYY-MM-DD>_<note>.<ext>`. `Archive/` exists only at a unit root (this storage root, `Skills/`, each persona line, each project root). Try a **move** into `Archive/` first. If the connector refuses the move, copy into `Archive/`, write the replacement as a new file, and ask the owner to remove the old original by exact name and path. Trash a prior version only with the owner’s approval. Do not use a `_ToTrash` folder or filename.
4. **No assumed cross-project memory** — always read the current tree.
5. **Local / platform memory is disposable** — if losing it would change how you work, write it here.
6. **Platform neutrality** — this file and each project `AGENTS.md` name no platforms, tools, or connectors. Platform practice stays in `AGENTS.<Platform>.md`.
7. **Project sovereignty** — a project’s files describe only that project. Do not reference other projects by name or content.
8. **Edit scope** — framework (everything outside `Projects/`, plus each project’s `AGENTS.md`) is not edited on a project request without the owner’s explicit permission; propose instead.

## Access

`roster.csv` is owner-maintained. You may use every project in this PAC. `project` is working focus, not an access wall.

## Skills

`Skills/` is the single behavior library. Skills follow [agentskills.io](https://agentskills.io/specification). PABS packs are filed as `Skills/<packId>.pabs/` (pinned, read-only). Scope is metadata, not folder location.

On outputs, attest: `ran with skill <name> v<N> on project <project> (<date>, <platform>)`.
