# Grok Bot adapter (informative)

This file is an informative platform reference for connecting **Grok Bot** to a PASW workspace. It is not part of the core PASW spec ([`../SPEC.md`](../SPEC.md)).

*Joining an existing workspace?* Follow **Connect this client** below (skip the workspace-authoring section). *Setting up a brand-new workspace?* Also see **Workspace files to create**.

## Connect this client

### Prerequisites and identity

Grok Bot reaches the share as the `share_identity` on its `roster.csv` row. Confirm `<share root>` is shared or mounted for that work identity before setting the profile description.

Resolve this client from `roster.csv` by `participant_id`. Grok Bot uses `platform=grokbot` and `type=Agent-Team`. When an owner has a **single** Grok Bot participant, the id is two segments (illustrative `owner-example.grokbot`). When that owner has **multiple** distinct Grok Bot participants, each id is three segments (illustrative `owner-example.grokbot.assistant`). Segment 1 **MUST** equal the row’s `owner` column; segment 2 **MUST** equal `grokbot`. Never look up that row by `platform` alone. `roster.csv` is owner-edited, and every participant may use every project.

Any number of Grok Bot instances **MAY** share a persona line (`Personas/<line>/`) and use distinct `Personas/<line>/<line>.<NNN>/` folders.

Share root: `pac.manifest.yaml` `root.folderName` (written `<share root>` below).
Projects folder: `pac.manifest.yaml` `projects.root` (default `Projects/`).

### Install the pointer

The bot **profile description** is the only adapter. It is a pointer, not a rulebook: `participant_id`, `participant_name`, persona when this bot has one, PAC, and where to start. Do not add rules, file IDs, or secrets to the description.

Placeholders:

- `<participant_id>` is this bot’s `participant_id` in `roster.csv`.
- `<Name>` is this bot’s `participant_name` in `roster.csv`.
- `<PersonaName>` is the persona display name. Use the **with a persona** paste when this bot has a persona; use the **without a persona** paste when it does not.
- `<share root>` is `pac.manifest.yaml` `root.folderName`.

Paste **with a persona**:

```text
participant_id: <participant_id>. Participant: <Name>. Persona: <PersonaName>. PAC: <share root>/. Start: rescan <share root>/ on the shared storage root, read roster.csv, confirm this participant_id, read AGENTS.md at its root, and follow its start order and precedence.
```

Paste **without a persona** (no `Persona:` sentence):

```text
participant_id: <participant_id>. Participant: <Name>. PAC: <share root>/. Start: rescan <share root>/ on the shared storage root, read roster.csv, confirm this participant_id, read AGENTS.md at its root, and follow its start order and precedence.
```

To keep a bot out of some projects, put them in another PAC and add only the bots that need it.

### Verify

In **one fresh chat** with this bot, run these three checks in order. Stop at the first failure. Substitute values from `pac.manifest.yaml` and `roster.csv` before pasting.

- **Start chain.** Rescan from `pac.manifest.yaml`, then `roster.csv` → root `AGENTS.md` → `USER.md` → `AGENTS.GrokBot.md` → persona files (if any) → project `AGENTS.md` → project `MEMORY.md` if present. Precedence is root > `USER.md` > platform > project > persona. This `participant_id` is on `roster.csv`. The replace rule is archive-before-replace (`<Basename>_<YYYY-MM-DD>_<note>.<ext>` in `Archive/`, move first, report duplicates as open until trashed, no `_ToTrash`).
- **Persona and project context.** Confirm persona files (if any) and summarize `<projects.root>/<project>/` including `project.yaml`. State the exact `repo` value (`null` if unset). If a named repository cannot be accessed, report the exact reason rather than guessing. Working focus is not an access wall.
- **Reversible write and cleanup.** Create `smoke-test_grokbot_<YYYY-MM-DD>.md` in `<share root>/Archive` with a one-line “safe to trash” message, then trash it (owner trashes if refused). Without editing the live file, copy `AGENTS.GrokBot.md` into `Archive/` as `AGENTS.GrokBot_<YYYY-MM-DD>_smoke_test.md` and trash the copy. State the rule 3 fallback: copy the original into `Archive/` with the dated name, write the replacement as a new file, trash the old original once the owner approves (or ask the owner to trash it by exact name and path), and report the duplicate as open until it is trashed.

### Platform-specific rules and gotchas

- **Roster workflow.** The owner edits `roster.csv`, then tells the lead agent to read it and pass each bot its description as needed. To set one bot, paste a set-description prompt in that bot’s chat, then quote the stored description back and compare it with the pattern and with the bot’s roster row (`participant_id` and `participant_name`).
- **UI description.** Until the product UI shows the stored description, `roster.csv` is the record the owner can open. A quoted description is the bot’s own report of what it stored. Durable practice lives in the share files.
- If the storage connector is Google Drive, see [`google-drive.md`](google-drive.md).

## Workspace files to create

Owners bootstrapping a **new** workspace create these two files from [`../templates/`](../templates/). Operators joining an existing workspace skip this section.

| Workspace file | Create from |
| --- | --- |
| `AGENTS.GrokBot.md` | Copy [`../templates/AGENTS.platform.template.md`](../templates/AGENTS.platform.template.md) and fold in the platform rules above. |
| `Setup/SETUP.GrokBot.md` | Copy [`../templates/Setup/SETUP.platform.template.md`](../templates/Setup/SETUP.platform.template.md) and plug in the pointer and verification steps above. |
