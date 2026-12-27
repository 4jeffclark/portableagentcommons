# Skills

Single behavior library for this workspace. Scope is metadata, not folder location. There are no persona or project `Skills/` folders.

| Kind | Location |
| --- | --- |
| Skill | `Skills/<skill-name>/` ([agentskills.io](https://agentskills.io/specification)) |
| PABS pack | `Skills/<packId>.pabs/` (pinned version, read-only) |

`SKILL.md` is the portable core. Platform mechanics go in `references/platform-<platform>.md`.

Front matter:

- `metadata.portability`: `core` or `platform`
- `metadata.platforms`: comma-separated platform ids
- `metadata.scope`: `global`, `persona:<line>`, or `project:<path>`
- `metadata.version`: `x.y` (bump on every change)

Platform-only skills use the same `Skills/<skill-name>/` tree with `metadata.portability: platform`. Use `Skills/_platform/<Platform>/` only when overriding a core skill.

Inbound PABS packs: record source, version, and hash in `Setup/SYNC-LOG.md`. Only the designated skill sync owner writes that log.

Two homes for a pack: the distribution repo (`README.md` plus `{packId}.pabs/`) is the published product. `Skills/<packId>.pabs/` on this workspace is the read-only execution copy and is authoritative during a PASW run.
