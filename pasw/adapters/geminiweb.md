# Gemini web adapter (informative)

This file is an informative platform reference for connecting **Gemini web** to a PASW workspace. It is not part of the core PASW spec ([`../SPEC.md`](../SPEC.md)).

*Joining an existing workspace?* Follow **Connect this client** below (skip the workspace-authoring section). *Setting up a brand-new workspace?* Also see **Workspace files to create**.

## Connect this client

### Prerequisites and identity

Gemini web reaches the share through the **signed-in Google Drive connector** under the PAC Owner’s Drive identity (`share_identity` on its `roster.csv` row). Default `share_identity` is the PAC Owner’s Google Drive identity (illustrative `owner@example.com`). Confirm `<share root>` is visible as that work identity before pasting Instructions.

Resolve this client from `roster.csv` by `participant_id`. Gemini web uses **one row per owner** by default (illustrative id `owner-example.geminiweb`; `type=Agent`, `platform=geminiweb`, `share_identity=owner@example.com`) — two segments for a singleton. Do not mint a per-project id. A named or additional Gemini web participant uses a third `<instance>` segment. Once assigned, that `participant_id` is never renamed. Never look up that row by `platform` alone. `roster.csv` is PAC Owner-edited, and every participant may use every project.

Share root: the folder that contains `pac.manifest.yaml` (written `<share root>` below).
Projects folder: `pac.manifest.yaml` `projects.root` (default `Projects/`).

### Install the pointer

The Gemini **Gem** or **Project Instructions** field is a short adapter only. Agents cannot edit it; they propose text and the PAC Owner pastes it. The field holds no rules. It **MUST** state `participant_id`. Include `Persona: <line>` only when this participant has a persona.

Placeholders:

- `<participant_id>` = this participant’s `participant_id` in `roster.csv`.
- `<Name>` = this participant’s `participant_name` in `roster.csv`.
- `<share root>` = the folder that contains `pac.manifest.yaml`.
- `<projects.root>` = `pac.manifest.yaml` `projects.root` (default `Projects/`).
- `<project>` = working focus (path under `projects.root`). It is **not** an access limit.
- Name `Persona: <line>` only when this participant has a persona.

Paste **with a persona**:

```text
participant_id: <participant_id>. Participant: <Name>. Persona: <line>. Project: <share root>/<projects.root>/<project>. Before anything else, use the signed-in Google Drive connector as roster share_identity for this participant_id to rescan the shared folder <share root>, read roster.csv, confirm this participant_id, read AGENTS.md at its root, and follow its start order and precedence. Instance state: Personas/<line>/<participant_id>/. This field holds no rules.
```

Paste **without a persona** (no `Persona:` sentence):

```text
participant_id: <participant_id>. Participant: <Name>. Project: <share root>/<projects.root>/<project>. Before anything else, use the signed-in Google Drive connector as roster share_identity for this participant_id to rescan the shared folder <share root>, read roster.csv, confirm this participant_id, read AGENTS.md at its root, and follow its start order and precedence. This field holds no rules.
```

The path names this chat’s usual project. It must not become the long-term store of rules.

### Verify

In **one fresh session** of this Gemini Gem or project, run these three checks in order. Stop at the first failure. Substitute values from `pac.manifest.yaml` and `roster.csv` before pasting.

- **Start chain.** Rescan from `pac.manifest.yaml`, then `roster.csv` → root `AGENTS.md` → `USER.md` → `AGENTS.GeminiWeb.md` if it exists → persona files (if any) → project `AGENTS.md` → project `MEMORY.md` if present. Precedence is root > `USER.md` > platform > project > persona. This `participant_id` is on `roster.csv`. The replace rule is archive-before-replace (`<Basename>_<YYYY-MM-DD>_<note>.<ext>` in `Archive/`, move first, report duplicates as open until trashed, no `_ToTrash`).
- **Persona and project context.** Confirm persona files (if any) at `Personas/<line>/<participant_id>/` and summarize `<projects.root>/<project>/` including `project.yaml`. State the exact `repo` value (`null` if unset). If a named repository cannot be accessed, report the exact reason rather than guessing. Working focus is not an access wall.
- **Reversible write and cleanup.** Create `smoke-test_geminiweb_<YYYY-MM-DD>.md` in `<share root>/Archive` with a one-line “safe to trash” message, then trash it (PAC Owner trashes if refused). Without editing the live file, copy a root file into `Archive/` with a dated name and trash the copy. State the rule 3 fallback: copy the original into `Archive/` with the dated name, write the replacement as a new file, trash the old original once the PAC Owner approves (or ask the PAC Owner to trash it by exact name and path), and report the duplicate as open until it is trashed.

### Platform-specific rules and gotchas

- **Working focus, not an access wall.** `<project>` in Instructions names this chat’s usual project. Every agent on `roster.csv` may use every project in the share. One `geminiweb` roster row per owner is the default; it is not an access wall.
- **Owner Drive identity does not waive the irreversible-action gate.** Even when the connector runs under the PAC Owner’s Google Drive account (with owner-level Drive permissions), this agent still obeys root `AGENTS.md`’s irreversible-action approval gate. Never trash or permanently delete without PAC Owner approval.
- If the storage connector is Google Drive, see [`google-drive.md`](google-drive.md) for owner-only trash and the `drive.file` scope troubleshooting note.

## Workspace files to create

PAC Owners bootstrapping a **new** workspace create these files from [`../templates/`](../templates/). Operators joining an existing workspace skip this section.

| Workspace file | Create from |
| --- | --- |
| `AGENTS.GeminiWeb.md` | Create only if this platform has PAC-level tool or connector constraints. Copy [`../templates/AGENTS.platform.template.md`](../templates/AGENTS.platform.template.md). Do not put `participant_id` or standing rules in that file. |
| `Setup/SETUP.GeminiWeb.md` | Copy [`../templates/Setup/SETUP.platform.template.md`](../templates/Setup/SETUP.platform.template.md) and plug in the pointer and verification steps above. |
