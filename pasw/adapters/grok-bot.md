# Grok Bot adapter (informative)

Not part of the core PASW spec. Copy into `AGENTS.GrokBot.md` and `Setup/SETUP.GrokBot.md` on the workspace. Resolve `<share root>` from `pac.manifest.yaml` `root.folderName` and identities from `roster.csv` by `participant_id`.

## Pointer (bot profile description)

The bot **profile description** is the only adapter. It is a pointer, not a rulebook: persona, PAC, and where to start. `Projects` names the PAC (the share root), not a project folder.

```text
Persona: <Name>. Projects: <share root>/. Start: rescan <share root>/ on the shared storage root, read AGENTS.md at its root, and follow its start order and precedence.
```

`<Name>` is this bot’s `participant_name` in `roster.csv`.  
`<share root>` is `pac.manifest.yaml` `root.folderName`.

To keep a bot out of some projects, put them in another PAC and add only the bots that need it.

## Roster workflow

The owner edits `roster.csv`, then tells the lead agent to read it and pass each bot its description as needed. To set one bot, paste a set-description prompt in that bot’s chat, then quote the stored description back and compare it with the pattern and with the bot’s roster row.

Until the product UI shows the stored description, `roster.csv` is the record the owner can open. A quoted description is the bot’s own report of what it stored. Durable practice lives in the share files; do not add rules, file IDs, or secrets to the description.

Rows for this platform commonly use `type=Agent-Team` and `platform=grokbot`. Illustrative ids look like `grokbot.<installation>.<persona>` where `<installation>` is the owner’s Grok Bot **installation**, not an agent instance. Another invited human’s bots would use a different installation token. Persona line folders under `Personas/` are not these ids.

## `Setup/SETUP.GrokBot.md`

Use [`../templates/Setup/SETUP.platform.template.md`](../templates/Setup/SETUP.platform.template.md):

1. Share or mount `<share root>` with this row’s `share_identity`.
2. Owner adds the `roster.csv` row keyed by `participant_id` (illustrative `grokbot.001.example`; `type=Agent-Team`, `platform=grokbot`). Do not look up this row by `platform` alone.
3. Set the profile description to the snippet above. Platform file: `AGENTS.GrokBot.md`.
4. Verify with the three checks (start chain, persona/project context, reversible write + cleanup).

If the storage connector is Google Drive, see [`google-drive.md`](google-drive.md).
