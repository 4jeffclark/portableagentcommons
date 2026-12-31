# Grok Bot adapter (example)

This file is a template/example of a user-authored adapter: a prompt or configuration entry point for connecting **Grok Bot** to a PASW workspace. Real adapters are written by users and combine PACs as needed. The PASW contract is [`../SPEC.md`](../SPEC.md). The session adapter is [`../../SPEC.md#session-adapter`](../../SPEC.md#session-adapter).

*Joining an existing workspace?* Follow **Connect this client** below (skip the workspace-authoring section). *Setting up a brand-new workspace?* Also see **Workspace files to create**.

## Connect this client

### Prerequisites and identity

**Standards repository:** Ensure the bot has either a GitHub connector or web-fetch access to read `https://github.com/4jeffclark/portableagentcommons/tree/v0.2.2` during orientation.

Grok Bot reaches the share as the `share_identity` on its `roster.csv` row. Confirm `<share root>` is shared or mounted for that work identity before setting the profile description.

Resolve this client from `roster.csv` by `participant_id`. Grok Bot uses `platform=grokbot` and `type=Agent-Team`. A singleton uses two segments (illustrative `owner-example.grokbot`). A named or additional Grok Bot participant uses three segments (illustrative `owner-example.grokbot.assistant`). Once assigned, that `participant_id` is never renamed. Segment 1 **MUST** equal the row’s `owner` column; segment 2 **MUST** equal `grokbot`. Never look up that row by `platform` alone. `roster.csv` is PASW Owner-edited, and every participant may use every project.

Any number of Grok Bot participants **MAY** share a persona line (`Personas/<line>/`) and use distinct `Personas/<line>/<participant_id>/` folders.

Share root: the folder that contains `pasw.manifest.json` (written `<share root>` below).
Projects folder: `pasw.manifest.json` `projects.root` (default `Projects/`).

### Install the pointer

The bot **profile description** is the only adapter. It is a pointer, not a rulebook: `participant_id`, `Persona: <line>` when this bot has a persona, PAC, and where to start. Do not add rules, file IDs, or secrets to the description.

Placeholders:

- `<participant_id>` is this bot’s `participant_id` in `roster.csv`.
- `<Name>` is this bot’s `participant_name` in `roster.csv`.
- `<line>` is the persona line id. Use the **with a persona** paste when this bot has a persona; use the **without a persona** paste when it does not.
- `<share root>` is the folder that contains `pasw.manifest.json`.

Paste **with a persona**:

```text
participant_id: <participant_id>. Participant: <Name>. Persona: <line>. PAC: <share root>/. Start: rescan <share root>/ on the shared storage root, read roster.csv, confirm this participant_id, read AGENTS.md at its root, and follow its start order and precedence. Instance state: Personas/<line>/<participant_id>/.
```

Paste **without a persona** (no `Persona:` sentence):

```text
participant_id: <participant_id>. Participant: <Name>. PAC: <share root>/. Start: rescan <share root>/ on the shared storage root, read roster.csv, confirm this participant_id, read AGENTS.md at its root, and follow its start order and precedence.
```

To keep a bot out of some projects, put them in another PAC and add only the bots that need it.

### Verify

In **one fresh chat** with this bot, run these three checks in order. Stop at the first failure. Substitute values from `pasw.manifest.json` and `roster.csv` before pasting.

- **Start chain.** Rescan from `pasw.manifest.json`, then `roster.csv` → root `AGENTS.md` → `USER.md` → `AGENTS.GrokBot.md` if it exists → persona files (if any) → project `AGENTS.md` → project `MEMORY.md` if present. Precedence is root > `USER.md` > platform > project > persona. This `participant_id` is on `roster.csv`. The replace rule is archive-before-replace (`<Basename>_<YYYY-MM-DD>_<note>.<ext>` in `Archive/`, move first, report duplicates as open until trashed, no `_ToTrash`).
- **Persona and project context.** Confirm persona files (if any) at `Personas/<line>/<participant_id>/` and summarize `<projects.root>/<project>/` including `project.json`. If `projects.root` has no project trees, say so. State the exact `repos` list (empty if unset). If a listed repository cannot be accessed, report the exact reason rather than guessing. Working focus is not an access wall. Missing repo access blocks only work that needs that repository.
- **Reversible write and cleanup.** Create `smoke-test_grokbot_<YYYY-MM-DD>.md` in `<share root>/Archive` with a one-line “safe to trash” message, then trash it (PASW Owner trashes if refused). Without editing the live file, copy a root file into `Archive/` with a dated name and trash the copy. State the rule 3 fallback: copy the original into `Archive/` with the dated name, write the replacement as a new file, trash the old original once the PASW Owner approves (or ask the PASW Owner to trash it by exact name and path), and report the duplicate as open until it is trashed.

### Platform-specific rules and gotchas

- **Roster workflow.** The PASW Owner edits `roster.csv`, then tells the lead agent to read it and pass each bot its description as needed. To set one bot, paste a set-description prompt in that bot’s chat, then quote the stored description back and compare it with the pattern and with the bot’s roster row (`participant_id`).
- **UI description.** Until the product UI shows the stored description, `roster.csv` is the membership record the PASW Owner can open. A quoted description is the bot’s own report of what it stored. Durable practice lives in the share files.
- If the storage connector is Google Drive, see [`google-drive.md`](google-drive.md).

## Workspace files to create

PASW Owners bootstrapping a **new** workspace create these files from [`../templates/`](../templates/). Operators joining an existing workspace skip this section.

| Workspace file | Create from |
| --- | --- |
| `AGENTS.GrokBot.md` | Create only if this platform has workspace-level tool or connector constraints. Copy [`../templates/AGENTS.platform.template.md`](../templates/AGENTS.platform.template.md). Do not put `participant_id` or standing rules in that file. |
| `Setup/SETUP.GrokBot.md` | Copy [`../templates/Setup/SETUP.platform.template.md`](../templates/Setup/SETUP.platform.template.md) and plug in the pointer and verification steps above. |
