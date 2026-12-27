# PASW starter kit

Copy this directory to a new shared storage root, then replace placeholders. After copy, this kit **is** the PAC workspace: agents start from `pac.manifest.yaml` and follow root `AGENTS.md`.

## Copy

1. Copy every file in this folder onto the shared storage root (cloud drive, synced folder, local path, or git tree).
2. Rename the storage-root display name if you want a name ending in `.pac` (for example `acme-projects.pac`). That display name is a **folder**, not a `.pac` archive file. Set `pac.manifest.yaml` `name` to the workspace title.
3. Do not commit live emails, account ids, or secrets back to a public repository.

Suggested root after copy:

```text
<share root>/
├── pac.manifest.yaml
├── roster.csv
├── AGENTS.md
├── USER.md
├── AGENTS.example-bot.md
├── AGENTS.GrokBuild.md
├── AGENTS.GrokWeb.md
├── AGENTS.<Platform>.md      ← only if that product has PAC-level constraints
├── Setup/SETUP.example-bot.md
├── Setup/SETUP.GrokBuild.md
├── Setup/SETUP.<Platform>.md ← from Setup/SETUP.platform.template.md
├── Setup/SYNC-LOG.md
├── Archive/
├── Personas/AGENTS.md
├── Personas/example-persona/SOUL.md
├── Personas/example-persona/IDENTITY.md
├── Personas/example-persona/Archive/
├── Personas/example-persona/owner-example.example-bot/
├── Skills/README.md
├── Skills/Archive/
├── Skills/project-startup-rescan/
├── Templates/
└── Projects/example-project/ ← project.yaml, AGENTS.md, MEMORY.md, Archive/
```

## Fill identity files

1. **`pac.manifest.yaml`** — set `name`. Set `projects.root` if the projects folder is not `Projects/`. Optional `platforms` lists platform ids used on this PAC; keep it aligned with roster agent platforms.
2. **`roster.csv`** — keep the exact seven-column header. Replace the placeholder rows with the PAC Owner, collaborating humans, and each human's agents. Look up rows by `participant_id`. Human ids are one segment (`owner-example`). Agent ids are `<owner>.<platform>` or `<owner>.<platform>.<instance>` (the human who brought that agent is `<owner>`). Once assigned, an id is never renamed. The PAC Owner row has empty `owner` and `role` `PAC Owner`. Collaborating Human rows set `owner` to the PAC Owner’s `participant_id`. Do not add `persona_line`, `instance_id`, `status`, `notes`, or `project` columns.
3. **`USER.md`** — PAC Owner name, timezone, preferences, and additional gates only. Keep private facts in project folders.
4. **`Personas/example-persona/`** — rename the line folder if you use a different persona. Instance folders are `Personas/<line>/<participant_id>/`. Edit `SOUL.md` and `IDENTITY.md`. Keep `Archive/` and the instance folder (`MEMORY.md`, `memory/`). Do not add `AGENTS.md` under a line or instance folder.
5. **`Projects/example-project/`** — rename for a real project; set `project.yaml` `title`, `sensitivity`, `repo` (`owner/repo` slug, `https://` URL, or `null`). Keep `Archive/`. Read project `MEMORY.md` after that project’s `AGENTS.md` when it is present.
6. **`Setup/SYNC-LOG.md`** — name the designated skill sync owner by `participant_id`. Only that participant syncs skills and writes the log.

## Onboard a platform

The starter kit already includes `AGENTS.example-bot.md`, `AGENTS.GrokBuild.md`, `AGENTS.GrokWeb.md`, and the matching `Setup/SETUP.*.md` files. `AGENTS.<Platform>.md` is optional: create it only for PAC-level tool or connector constraints, never for participant ids or duplicated standing rules. For each additional product that will join this PAC:

1. Copy `Setup/SETUP.platform.template.md` to `Setup/SETUP.<Platform>.md`.
2. Copy `AGENTS.platform.template.md` to `AGENTS.<Platform>.md` only if that product has PAC-level constraints.
3. Add the platform id to `pac.manifest.yaml` `platforms` when that list is used.
4. Resolve `<share root>` as the folder that contains `pac.manifest.yaml`.
5. Resolve PAC Owner and agent identities from `roster.csv` by `participant_id`. **Do not hardcode accounts.**
6. Walk the four steps and three verification checks in that setup guide.

Adapter templates and examples (user-authored prompt and configuration entry points): [`../adapters/`](../adapters/). Real adapters are written by users and combine PACs as needed.

## Validate (from this repository)

```bash
pip install -r pabs/standard/requirements.txt
python pasw/scripts/validate-pasw.py
python pasw/scripts/validate-pasw.py /path/to/workspace
```

A filled copy of this kit lives at [`../../examples/example-workspace/`](../../examples/example-workspace/).
