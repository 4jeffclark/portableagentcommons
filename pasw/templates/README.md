# PASW starter kit

Copy this directory to a new shared storage root, then replace placeholders. After copy, this kit **is** the PAC workspace: agents start from `pac.manifest.yaml` and follow root `AGENTS.md`.

## Copy

1. Copy every file in this folder onto the shared storage root (cloud drive, synced folder, local path, or git tree).
2. Rename the storage-root display name to the value you will put in `pac.manifest.yaml` `root.folderName` (for example `acme-projects.pac`). That display name is a **folder**, not a `.pac` archive file.
3. Do not commit live emails, account ids, or secrets back to a public repository.

Suggested root after copy:

```text
<share root>/
├── pac.manifest.yaml
├── roster.csv
├── AGENTS.md
├── USER.md
├── AGENTS.<Platform>.md      ← from AGENTS.platform.template.md
├── Setup/SETUP.<Platform>.md ← from Setup/SETUP.platform.template.md
├── Archive/
├── Personas/
├── Skills/
├── Templates/
└── Projects/                 ← or another name declared as projects.root
```

## Fill identity files

1. **`pac.manifest.yaml`** — set `root.folderName` to the storage-root display name. Set `projects.root` if the projects folder is not `Projects/`. Update `projects.items` and `personas.lines` if you rename the starter project or persona.
2. **`roster.csv`** — keep the exact seven-column header. Replace the placeholder rows with the owner and each agent participant. Look up rows by `participant_id`. The Human owner row has an empty `owner` column. Do not add `persona_line`, `instance_id`, `status`, `notes`, or `project` columns.
3. **`USER.md`** — owner name, timezone, preferences. Keep private facts in project folders.
4. **`Personas/example-persona/`** — rename the line folder and instance id if you use a different persona. Edit `SOUL.md` and `IDENTITY.md`. Do not add `AGENTS.md` under a line or instance folder.
5. **`Projects/example-project/`** — rename for a real project; set `project.yaml` `id`, `title`, `path`, `repo` (`owner/repo` slug, `https://` URL, or `null`). Keep `GUEST.md` and `Archive/`.

## Onboard a platform

For each product that will join this PAC:

1. Copy `AGENTS.platform.template.md` to `AGENTS.<Platform>.md` at the storage root.
2. Copy `Setup/SETUP.platform.template.md` to `Setup/SETUP.<Platform>.md`.
3. Resolve `<share root>` from `pac.manifest.yaml` `root.folderName`.
4. Resolve owner and agent identities from `roster.csv` by `participant_id`. **Do not hardcode accounts.**
5. Walk the four steps and three verification checks in that setup guide.

Informative platform notes: [`../adapters/`](../adapters/).

## Validate (from this repository)

```bash
pip install -r pabs/standard/requirements.txt
python pasw/scripts/validate-pasw.py
python pasw/scripts/validate-pasw.py /path/to/workspace
```
