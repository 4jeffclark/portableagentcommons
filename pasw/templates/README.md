# PASW starter kit

Copy this directory to a new shared storage root, then replace placeholders. After copy, this kit **is** the PASW workspace: agents start from `pasw.manifest.json` and follow root `AGENTS.md`.

## Copy

1. Copy every file in this folder onto the shared storage root (cloud drive, synced folder, local path, or git tree).
2. Rename the storage-root display name to end in `.pasw` (for example `acme-projects.pasw`). That display name is a **folder**, not a PAC archive file. Set `pasw.manifest.json` `name` to the workspace title.
3. Do not commit live emails, account ids, or secrets back to a public repository.

Suggested root after copy:

```text
<share root>/
├── pasw.manifest.json
├── roster.csv
├── AGENTS.md
├── USER.md
├── AGENTS.example-bot.md
├── AGENTS.GrokBuild.md
├── AGENTS.GrokWeb.md
├── AGENTS.GeminiWeb.md
├── AGENTS.GeminiConsumerAgent.md
├── AGENTS.<Platform>.md      ← only if that product has workspace-level constraints
├── Setup/SETUP.example-bot.md
├── Setup/SETUP.GrokBuild.md
├── Setup/SETUP.<Platform>.md ← from Setup/SETUP.platform.template.md
├── Setup/SYNC-LOG.md
├── Archive/
├── Personas/AGENTS.md
├── Personas/example-persona/persona.manifest.json
├── Personas/example-persona/SOUL.md
├── Personas/example-persona/IDENTITY.md
├── Personas/example-persona/Archive/
├── Personas/example-persona/owner-example.example-bot/
├── Skills/README.md
├── Skills/Archive/
├── Skills/project-startup-rescan/
├── Templates/
└── Projects/example-project/ ← project.json, AGENTS.md, MEMORY.md, Archive/
```

## Fill identity files

1. **`pasw.manifest.json`** — set `name`. Set `projects.root` if the projects folder is not `Projects/`. Optional `platforms` lists platform ids used on this workspace; keep it aligned with roster agent platforms.
2. **`roster.csv`** — keep the exact seven-column header. Replace the placeholder rows with the PASW Owner, collaborating humans, and each human's agents. Look up rows by `participant_id`. Human ids are one segment (`owner-example`). Agent ids are `<owner>.<platform>` or `<owner>.<platform>.<instance>` (the human who brought that agent is `<owner>`). Once assigned, an id is never renamed. The PASW Owner row has empty `owner` and `role` `PASW Owner`. Collaborating Human rows set `owner` to the PASW Owner’s `participant_id`. Do not add `persona_line`, `instance_id`, `status`, `notes`, or `project` columns.
3. **`USER.md`** — PASW Owner name, timezone, preferences, and additional gates only. Keep private facts in project folders.
4. **`Personas/example-persona/`** — rename the line folder if you use a different persona. Instance folders are `Personas/<line>/<participant_id>/`. Edit `SOUL.md` and `IDENTITY.md`. Keep `Archive/` and the instance folder (`MEMORY.md`, `memory/`). Do not add `AGENTS.md` under a line or instance folder.
5. **`Projects/example-project/`** — rename for a real project; set `project.json` `title`, `sensitivity`, `repos` (list of `https://` git URLs, or `[]` when none). Keep `Archive/`. Read project `MEMORY.md` after that project’s `AGENTS.md` when it is present. A live workspace may leave `Projects/` empty: a PASW that hosts only persona lines and instance state is valid.
6. **`Setup/SYNC-LOG.md`** — name the designated skill sync owner by `participant_id`. Only that participant syncs skills and writes the log.

## Onboard a platform

The starter kit already includes `AGENTS.example-bot.md`, `AGENTS.GrokBuild.md`, `AGENTS.GrokWeb.md`, `AGENTS.GeminiWeb.md`, `AGENTS.GeminiConsumerAgent.md`, and the matching `Setup/SETUP.*.md` files. `AGENTS.<Platform>.md` is optional: create it only for workspace-level tool or connector constraints, never for participant ids or duplicated standing rules. For each additional product that will join this workspace:

1. Copy `Setup/SETUP.platform.template.md` to `Setup/SETUP.<Platform>.md`.
2. Copy `AGENTS.platform.template.md` to `AGENTS.<Platform>.md` only if that product has workspace-level constraints.
3. Add the platform id to `pasw.manifest.json` `platforms` when that list is used.
4. Resolve `<share root>` as the folder that contains `pasw.manifest.json`.
5. Resolve PASW Owner and agent identities from `roster.csv` by `participant_id`. **Do not hardcode accounts.**
6. Walk the four steps and three verification checks in that setup guide.

Adapter templates and examples (user-authored prompt and configuration entry points): [`../adapters/`](../adapters/). Real adapters are written by users and combine PACs as needed.

## Validate (from this repository)

```bash
pip install -r pabs/standard/requirements.txt
python pasw/scripts/validate-pasw.py
python pasw/scripts/validate-pasw.py /path/to/workspace
```

A filled copy of this kit lives at [`../../examples/example-workspace/`](../../examples/example-workspace/).
