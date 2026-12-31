# Gemini web adapter (example)

This file is a template/example of a user-authored adapter: a prompt or configuration entry point for connecting **Gemini web** to a PASW workspace. Real adapters are written by users and combine PACs as needed. The PASW contract is [`../SPEC.md`](../SPEC.md). The session adapter is [`../../SPEC.md#session-adapter`](../../SPEC.md#session-adapter).

*Joining an existing workspace?* Follow **Connect this client** below (skip the workspace-authoring section). *Setting up a brand-new workspace?* Also see **Workspace files to create**.

## Connect this client

### Prerequisites and identity

**Standards repository (recommended):** Gemini Web has no URL fetch tool. Add a **website** resource to the Gemini project or Gem with the URL of the standards repository at the pinned revision named in the workspace's orientation, `https://github.com/<owner>/<repo>/tree/<tag>`. The agent then learns the specification from that resource, starting with the specification path named in the orientation. GitHub Import code (**Add files → Import code**) is an untested alternative.

Gemini web reaches Drive through the **signed-in Google Drive connector** under the PASW Owner’s Drive identity (`share_identity` on its `roster.csv` row). Default `share_identity` is the PASW Owner’s Google Drive identity (illustrative `owner@example.com`). That account has **full Google Drive access**, not access limited to a single shared folder.

The pointer and this adapter **MUST** name the **full Drive path** to the workspace root (the folder that contains `pasw.manifest.json`). Illustrative forms: `My Drive/<path-to-pac>/<pac-name>/` or `gdrive:<path-to-pac>/<pac-name>`. Do not use a bare folder name, and do not refer to the workspace as "the shared folder `<pac-name>`". Confirm that full path is visible as the PASW Owner’s work identity before pasting Instructions.

Gemini web **MUST** stay scoped strictly inside that workspace root. Do not browse, read, or write unrelated Drive files outside it.

Resolve this client from `roster.csv` by `participant_id`. Gemini web uses **one row per owner** by default (illustrative id `owner-example.geminiweb`; `type=Agent`, `platform=geminiweb`, `share_identity=owner@example.com`) — two segments for a singleton. Do not mint a per-project id. A named or additional Gemini web participant uses a third `<instance>` segment. Once assigned, that `participant_id` is never renamed. Never look up that row by `platform` alone. `roster.csv` is PASW Owner-edited, and every participant may use every project.

Share root: the full Google Drive path to the folder that contains `pasw.manifest.json` (written `<share root>` below). Illustrative: `My Drive/<path-to-pac>/<pac-name>/` or `gdrive:<path-to-pac>/<pac-name>`.
Projects folder: `pasw.manifest.json` `projects.root` (default `Projects/`).

### Install the pointer

The Gemini **Gem** or **Project Instructions** field is a short adapter only. Agents cannot edit it; they propose text and the PASW Owner pastes it. The field holds no standing rules. It **MUST** state `participant_id`. It **MUST** state the full Drive path to the workspace root as `<share root>`. Include `Persona: <line>` only when this participant has a persona.

Placeholders:

- `<participant_id>` = this participant’s `participant_id` in `roster.csv`.
- `<Name>` = this participant’s `participant_name` in `roster.csv`.
- `<share root>` = the full Google Drive path to the folder that contains `pasw.manifest.json` (illustrative `My Drive/<path-to-pac>/<pac-name>/` or `gdrive:<path-to-pac>/<pac-name>`). Never a bare PAC folder name.
- `<projects.root>` = `pasw.manifest.json` `projects.root` (default `Projects/`).
- `<project>` = working focus (path under `projects.root`). It is **not** an access limit.
- Name `Persona: <line>` only when this participant has a persona.

Paste **with a persona**:

```text
participant_id: <participant_id>. Participant: <Name>. Persona: <line>. PAC root (full Drive path): <share root>. Project: <share root>/<projects.root>/<project>. Before anything else, use the signed-in Google Drive connector as roster share_identity for this participant_id to rescan the workspace root at the full Drive path <share root>, read roster.csv, confirm this participant_id, read AGENTS.md at its root, and follow its start order and precedence. Stay inside this workspace root; do not browse, read, or write Drive files outside it. Instance state: Personas/<line>/<participant_id>/. This field holds no standing rules.
```

Paste **without a persona** (no `Persona:` sentence):

```text
participant_id: <participant_id>. Participant: <Name>. PAC root (full Drive path): <share root>. Project: <share root>/<projects.root>/<project>. Before anything else, use the signed-in Google Drive connector as roster share_identity for this participant_id to rescan the workspace root at the full Drive path <share root>, read roster.csv, confirm this participant_id, read AGENTS.md at its root, and follow its start order and precedence. Stay inside this workspace root; do not browse, read, or write Drive files outside it. This field holds no standing rules.
```

The path names this chat’s usual project. It must not become the long-term store of rules.

### Verify

In **one fresh session** of this Gemini Gem or project, run these three checks in order. Stop at the first failure. Substitute values from `pasw.manifest.json` and `roster.csv` before pasting. Use the full Drive path for `<share root>` (illustrative `My Drive/<path-to-pac>/<pac-name>/` or `gdrive:<path-to-pac>/<pac-name>`).

- **Start chain.** Rescan from `pasw.manifest.json` at the full Drive path `<share root>`, then `roster.csv` → root `AGENTS.md` → `USER.md` → `AGENTS.GeminiWeb.md` if it exists → persona files (if any) → project `AGENTS.md` → project `MEMORY.md` if present. Precedence is root > `USER.md` > platform > project > persona. This `participant_id` is on `roster.csv`. Work stays inside this workspace root. The replace rule is archive-before-replace (`<Basename>_<YYYY-MM-DD>_<note>.<ext>` in `Archive/`, move first, report duplicates as open until trashed, no `_ToTrash`).
- **Persona and project context.** Confirm persona files (if any) at `Personas/<line>/<participant_id>/` and summarize `<projects.root>/<project>/` including `project.json`. If `projects.root` has no project trees, say so. State the exact `repos` list (empty if unset). If a listed repository cannot be accessed, report the exact reason rather than guessing. Working focus is not an access wall. Missing repo access blocks only work that needs that repository.
- **Reversible write and cleanup.** Put `smoke-test_geminiweb_<YYYY-MM-DD>.md` in `<share root>/Archive` with a one-line “safe to trash” message using the Google Drive write handoff in workspace `AGENTS.GeminiWeb.md`, then trash it (PASW Owner trashes if refused). Without editing the live file, copy `AGENTS.GeminiWeb.md` into `Archive/` as `AGENTS.GeminiWeb_<YYYY-MM-DD>_smoke_test.md` the same way and trash the copy. State the rule 3 fallback: copy the original into `Archive/` with the dated name, write the replacement as a new file, trash the old original once the PASW Owner approves (or ask the PASW Owner to trash it by exact name and path), and report the duplicate as open until it is trashed.

### Platform-specific rules and gotchas

- **Working focus, not an access wall.** `<project>` in Instructions names this chat’s usual project. Every agent on `roster.csv` may use every project in the share. One `geminiweb` roster row per owner is the default; it is not an access wall.
- **Google Drive writes.** Follow workspace `AGENTS.GeminiWeb.md` (copy from [`../templates/AGENTS.GeminiWeb.md`](../templates/AGENTS.GeminiWeb.md)). This platform’s consumer Drive connector is read-only for folder writes; there is no `drive:create_file`. Do not restate those limits here.
- **PAC-root scope.** Gemini web runs under the PASW Owner’s Google account with full Google Drive access. The pointer names the full Drive path to the workspace root (illustrative `My Drive/<path-to-pac>/<pac-name>/` or `gdrive:<path-to-pac>/<pac-name>`), not "the shared folder `<pac-name>`". This agent **MUST** stay scoped strictly inside that workspace root. Do not browse, read, or write unrelated Drive files outside it.
- **Owner Drive identity does not waive the irreversible-action gate.** Even when the connector runs under the PASW Owner’s Google Drive account (with owner-level Drive permissions), this agent still obeys root `AGENTS.md`’s irreversible-action approval gate. Never trash or permanently delete without PASW Owner approval.
- If the storage connector is Google Drive, see [`google-drive.md`](google-drive.md) for owner-only trash and the `drive.file` scope troubleshooting note.

## Workspace files to create

PASW Owners bootstrapping a **new** workspace create these files from [`../templates/`](../templates/). Operators joining an existing workspace skip this section.

| Workspace file | Create from |
| --- | --- |
| `AGENTS.GeminiWeb.md` | Use [`../templates/AGENTS.GeminiWeb.md`](../templates/AGENTS.GeminiWeb.md) for workspace-level Google Drive write constraints. Do not put `participant_id` in that file. |
| `Setup/SETUP.GeminiWeb.md` | Copy [`../templates/Setup/SETUP.platform.template.md`](../templates/Setup/SETUP.platform.template.md) and plug in the pointer and verification steps above. |
