# Grok web adapter (example)

This file is a template/example of a user-authored adapter: a prompt or configuration entry point for connecting **Grok web** to a PASW workspace. Real adapters are written by users and combine PACs as needed. The PASW contract is [`../SPEC.md`](../SPEC.md). The session adapter is [`../../SPEC.md#session-adapter`](../../SPEC.md#session-adapter).

*Joining an existing workspace?* Follow **Connect this client** below (skip the workspace-authoring section). *Setting up a brand-new workspace?* Also see **Workspace files to create**.

## Connect this client

### Prerequisites and identity

**Standards repository (provisional):** *(Untested with the GitHub connector disabled.)* Enable the GitHub connector for the project, or attach `https://github.com/4jeffclark/portableagentcommons` as a project source, if the agent reports it cannot read the pinned specification at `v0.2.2`.

Grok web reaches the share through the **signed-in storage connector** as the `share_identity` on its `roster.csv` row. Confirm `<share root>` is visible as that work identity before pasting Instructions.

Resolve this client from `roster.csv` by `participant_id`. Grok web uses **one row per owner** by default (illustrative id `owner-example.grokweb`; `type=Agent`, `platform=grokweb`) — two segments for a singleton. Do not mint a per-project id. A named or additional Grok web participant uses a third `<instance>` segment. Once assigned, that `participant_id` is never renamed. Never look up that row by `platform` alone. `roster.csv` is PASW Owner-edited, and every participant may use every project.

Share root: the folder that contains `pasw.manifest.json` (written `<share root>` below).
Projects folder: `pasw.manifest.json` `projects.root` (default `Projects/`).

### Install the pointer

The project **Instructions** field is a short adapter only. Agents cannot edit it; they propose text and the PASW Owner pastes it. The field holds no rules. It **MUST** state `participant_id`. Include `Persona: <line>` only when this participant has a persona.

Placeholders:

- `<participant_id>` = this participant’s `participant_id` in `roster.csv`.
- `<Name>` = this participant’s `participant_name` in `roster.csv`.
- `<share root>` = the folder that contains `pasw.manifest.json`.
- `<projects.root>` = `pasw.manifest.json` `projects.root` (default `Projects/`).
- `<project>` = working focus (path under `projects.root`). It is **not** an access limit.
- Name `Persona: <line>` only when this participant has a persona.

Paste **with a persona**:

```text
participant_id: <participant_id>. Participant: <Name>. Persona: <line>. Project: <share root>/<projects.root>/<project>. Before anything else, use the signed-in storage connector as roster share_identity for this participant_id to rescan the shared folder <share root>, read roster.csv, confirm this participant_id, read AGENTS.md at its root, and follow its start order and precedence. Instance state: Personas/<line>/<participant_id>/. This field holds no rules.
```

Paste **without a persona** (no `Persona:` sentence):

```text
participant_id: <participant_id>. Participant: <Name>. Project: <share root>/<projects.root>/<project>. Before anything else, use the signed-in storage connector as roster share_identity for this participant_id to rescan the shared folder <share root>, read roster.csv, confirm this participant_id, read AGENTS.md at its root, and follow its start order and precedence. This field holds no rules.
```

The path names this chat’s usual project. It must not become the long-term store of rules.

### Verify

In **one fresh session** of this Grok project, run these three checks in order. Stop at the first failure. Substitute values from `pasw.manifest.json` and `roster.csv` before pasting.

- **Start chain.** Rescan from `pasw.manifest.json`, then `roster.csv` → root `AGENTS.md` → `USER.md` → `AGENTS.GrokWeb.md` if it exists → persona files (if any) → project `AGENTS.md` → project `MEMORY.md` if present. Precedence is root > `USER.md` > platform > project > persona. This `participant_id` is on `roster.csv`. The replace rule is archive-before-replace (`<Basename>_<YYYY-MM-DD>_<note>.<ext>` in `Archive/`, move first, report duplicates as open until trashed, no `_ToTrash`).
- **Persona and project context.** Confirm persona files (if any) at `Personas/<line>/<participant_id>/` and summarize `<projects.root>/<project>/` including `project.json`. If `projects.root` has no project trees, say so. State the exact `repos` list (empty if unset). If a listed repository cannot be accessed, report the exact reason rather than guessing. Working focus is not an access wall. Missing repo access blocks only work that needs that repository.
- **Reversible write and cleanup.** Create `smoke-test_grokweb_<YYYY-MM-DD>.md` in `<share root>/Archive` with a one-line “safe to trash” message, then trash it (PASW Owner trashes if refused). Without editing the live file, copy `AGENTS.GrokWeb.md` into `Archive/` as `AGENTS.GrokWeb_<YYYY-MM-DD>_smoke_test.md` and trash the copy. State the rule 3 fallback: copy the original into `Archive/` with the dated name, write the replacement as a new file, trash the old original once the PASW Owner approves (or ask the PASW Owner to trash it by exact name and path), and report the duplicate as open until it is trashed.

### Platform-specific rules and gotchas

- **Working focus, not an access wall.** `<project>` in Instructions names this chat’s usual project. Every agent on `roster.csv` may use every project in the share. One `grokweb` roster row per owner is the default; it is not an access wall.
- **Google Drive writes.** Follow workspace `AGENTS.GrokWeb.md` (copy from [`../templates/AGENTS.GrokWeb.md`](../templates/AGENTS.GrokWeb.md)). This platform’s Drive connector is inline-only; large tool-call payloads truncate. Do not restate those limits here.
- If the storage connector is Google Drive, see [`google-drive.md`](google-drive.md) for owner-only trash and the `drive.file` scope troubleshooting note.

## Workspace files to create

PASW Owners bootstrapping a **new** workspace create these files from [`../templates/`](../templates/). Operators joining an existing workspace skip this section.

| Workspace file | Create from |
| --- | --- |
| `AGENTS.GrokWeb.md` | Use [`../templates/AGENTS.GrokWeb.md`](../templates/AGENTS.GrokWeb.md) for workspace-level Google Drive write constraints. Do not put `participant_id` in that file. |
| `Setup/SETUP.GrokWeb.md` | Copy [`../templates/Setup/SETUP.platform.template.md`](../templates/Setup/SETUP.platform.template.md) and plug in the pointer and verification steps above. |
