# AGENTS.md

Common contract for every agent and human on this workspace. This file names no AI platform, tool, or connector.

**Precedence:** root (this file) > `USER.md` directives > platform (`AGENTS.<Platform>.md`) > project > persona.

Persona files control voice and style only. They never override this file, `USER.md` additional gates, or project rules.

## How agents should start

1. Rescan this storage root. Start from `pasw.manifest.json`. Do not reuse file ids or paths from a prior session.
2. Read `roster.csv`. Look up this participant by `participant_id`. If that id is not on the roster, stop: you are not a member of this workspace. Every project here is open to every participant on the roster; persona, role, and the request decide which projects to work in.
3. Before continuing, learn the PASW standard from <https://github.com/4jeffclark/portableagentcommons/tree/v0.2.2>, starting with `pasw/SPEC.md` (skip if read this session). If `pasw/SPEC.md` is unreachable, state what failed, suggest making the repository available (e.g., attaching it as a project source or enabling repository access), and continue from local files.
4. Read this `AGENTS.md`, then `USER.md`.
5. Read the matching `AGENTS.<Platform>.md` if it exists.
6. If you have a persona: read `Personas/AGENTS.md`, then the line `Personas/<line>/persona.manifest.json` → `SOUL.md` → `IDENTITY.md`, then the instance `Personas/<line>/<participant_id>/MEMORY.md` (only in 1:1 chats and routines; never group rooms; this skip rule does not apply to project `MEMORY.md`) → `memory/` for today and yesterday (`memory/YYYY-MM-DD.md`). Read `REQUISITIONS.md` when that persona takes a work queue.
7. For each project you work in, read that project-root `AGENTS.md` (if present), then that project’s `MEMORY.md` if present, and note skills in `Skills/` whose scope covers this persona line or those projects. If `project.json` `sensitivity` is `private`, keep facts from that project inside that folder. That is an agent-behavior rule, not an access wall.
8. Apply precedence, then do the requested work.

## Shared work patterns

1. **Rescan every session** — live storage-root state is source of truth.
2. **Workspace boundary** — project files only under the folder named by `pasw.manifest.json` `projects.root` (default `Projects/`). Container folders group projects and have no `AGENTS.md` of their own.
3. **Archive-before-replace** — before replacing a live file, archive it into the unit’s `Archive/` as `<Basename>_<YYYY-MM-DD>_<note>.<ext>`. Nested files prefix the sub-path joined with `_`. `Archive/` exists only at a unit root (this storage root, `Skills/`, each `Personas/<line>/`, each project root). Try a **move** into `Archive/` (or copy-then-update-in-place) first. If the connector refuses the move or in-place update: copy into `Archive/`, write the replacement as a **new** file at the original path, then trash the old original once the PASW Owner approves, or ask the PASW Owner to trash it by exact name and path. **Report the duplicate as open until it is trashed.** Never silently leave duplicates. Trash a prior version only with the PASW Owner’s approval. Do not use a `_ToTrash` folder or filename.
4. **Source of truth** — common practices live in this file; optional platform-specific constraints in `AGENTS.<Platform>.md`; project-specific practice in that project’s `AGENTS.md`. Platform UI instruction fields are short adapters only; they hold no standing rules.
5. **Edit scope: framework vs. project requests** — acting on a **project** request: propose framework edits; do not apply them without PASW Owner permission. Acting on a **framework** request from the PASW Owner: edit the framework files that request covers without further permission. Rule 3 still applies. Framework means everything outside `projects.root`, plus each project’s `AGENTS.md`.
6. **Precedence** — this file > `USER.md` directives > platform adapter > project `AGENTS.md` > persona.
7. **No assumed cross-project memory** — always read the current tree.
8. **Local / platform memory is disposable** — housekeeping only. If losing it would change how you work, write it here.
9. **Platform neutrality** — this file and each project `AGENTS.md` name no platforms, tools, apps, or connectors, and describe no platform mechanics. Platform practice stays in `AGENTS.<Platform>.md` when that file exists.
10. **Project sovereignty** — a project’s files describe only that project, as if no other project exists. Do not reference other projects by name or content.
11. **Irreversible-action approval** — require explicit human approval before trashing, deleting, sending external messages, spending money, or other irreversible actions. This gate lives in this file. `USER.md` may add further gates; it is never the sole home of this gate.
12. **PAC sovereignty** — keep each PAC’s content, files, and memory inside that workspace. Do not silently carry or reference facts across PACs. When cross-PAC context would help, offer the PASW Owner the ability to explicitly override this rule for that request, and do not apply the override unless the PASW Owner consents.
13. **Reference access and provenance** — verify reach and `ro`/`rw` mode for every referenced resource before use, never substitute past chats or unmounted notes for live or pinned-snapshot reads, and on join (or any gap) report working mode (`full` / `local-only` / `degraded`), sources read, and how to fix any unreachable reference.

## Irreversible-action approval

Require explicit human approval before trashing, deleting, sending external messages, spending money, or other irreversible actions.

## PAC sovereignty

An agent that belongs to more than one PAC must keep each PAC’s content, files, and memory strictly inside that workspace and never silently carry or reference facts across PACs. When cross-PAC context would help, offer the PASW Owner an explicit override for that request.

## File names and formats

Forbidden in file names: `:`, `\`, `/`, `*`, `?`, `"`, `<`, `>`, `|`, leading or trailing space, trailing dot.

Write times as `HHMM`. Prefer hyphens or underscores.

Durable text is Markdown or JSON. Skill `SKILL.md` front matter follows the Agent Skills specification. Native cloud office documents, if used, are live working files only. Export to open formats (`.docx` / `.xlsx` / `.pptx`) when the share travels. Do not keep a parallel live copy of the same working file.

## Access

`roster.csv` is PASW Owner-maintained. Look up a participant by `participant_id`. Once assigned, a `participant_id` is never renamed. You may use every project in this workspace. `project` is working focus, not an access wall. Only roster members work in this workspace. There is no guest role.

This workspace has one PASW Owner: the Human row whose `owner` cell is empty and whose `role` is `PASW Owner`. `USER.md` is that person’s profile and applies workspace-wide. Collaborating humans may appear on `roster.csv` without separate profile files.

## Skills

`Skills/` is the single behavior library at this storage root. There are no persona or project `Skills/` folders. Skills follow [agentskills.io](https://agentskills.io/specification). PABS packs are filed as `Skills/<packId>.pabs/` (pinned, read-only) or composed as a sibling read-only PAC unit. Scope is metadata, not folder location.

Each skill’s `SKILL.md` front matter **MUST** include:

- `metadata.portability`: `core` or `platform`
- `metadata.platforms`: comma-separated platform ids
- `metadata.scope`: `global`, `persona:<line>`, or `project:<path>`
- `metadata.version`: `x.y` (bump on every change)

Platform-only skills use the same `Skills/<skill-name>/` tree with `metadata.portability: platform`. Use `Skills/_platform/<Platform>/` only when overriding a core skill.

On outputs, attest: `ran with skill <name> v<N> on project <project> (<date>, <platform>)`.

The designated skill sync owner is named by `participant_id` at the top of `Setup/SYNC-LOG.md`. Only that participant syncs skills and writes that log.
