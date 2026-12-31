# Gemini Consumer Agent adapter (example)

This file is a template/example of a user-authored adapter: a prompt or configuration entry point for connecting **Gemini Consumer Agent** to a PASW workspace. Real adapters are written by users and combine PACs as needed. The PASW contract is [`../SPEC.md`](../SPEC.md). The session adapter is [`../../SPEC.md#session-adapter`](../../SPEC.md#session-adapter).

Gemini Consumer Agent is the consumer Agent tab. It is not Google Workspace Gemini, and it is not Gemini web Gems or Projects. Those products use separate adapters.

*Joining an existing workspace?* Follow **Connect this client** below (skip the workspace-authoring section). *Setting up a brand-new workspace?* Also see **Workspace files to create**.

## Connect this client

### Prerequisites and identity

**Standards repository (recommended):** Ensure the session can reach `https://github.com/4jeffclark/portableagentcommons/tree/v0.2.2` (via GitHub access or repository import) so orientation reads succeed without falling back to `local-only` mode.

Gemini Consumer Agent reaches Drive through the **signed-in Google Drive connector** under the PASW Owner’s Drive identity (`share_identity` on its `roster.csv` row). Default `share_identity` is the PASW Owner’s Google Drive identity (illustrative `owner@example.com`). That account has **full Google Drive access**, not access limited to a single shared folder.

This product has **no visibility into Gemini Notebook or Project Instructions**. The pointer is a paste into the current Agent-tab thread, not a Gem or Project instructions field. The thread is **one continuous conversation** shared with other user tasks (feathered coexistence).

The pointer and this adapter **MUST** name the **full Drive path** to the workspace root (the folder that contains `pasw.manifest.json`). Illustrative forms: `My Drive/<path-to-pac>/<pac-name>/` or `gdrive:<path-to-pac>/<pac-name>`. Do not use a bare folder name, and do not refer to the workspace as "the shared folder `<pac-name>`". Confirm that full path is visible as the PASW Owner’s work identity before pasting.

Gemini Consumer Agent **MUST** stay scoped strictly inside that workspace root for this PAC/PASW task. Do not browse, read, or write unrelated Drive files outside it. Do not pull unrelated personal Drive, Gmail, or Calendar data into PASW files. Do not interrupt unrelated ongoing tasks in the thread.

Resolve this client from `roster.csv` by `participant_id`. Gemini Consumer Agent uses **one row per owner** by default (illustrative id `owner-example.geminiconsumeragent`; `type=Agent`, `platform=geminiconsumeragent`, `share_identity=owner@example.com`) — two segments for a singleton. Do not mint a per-project id. A named or additional Gemini Consumer Agent participant uses a third `<instance>` segment. Once assigned, that `participant_id` is never renamed. Never look up that row by `platform` alone. `roster.csv` is PASW Owner-edited, and every participant may use every project.

Share root: the full Google Drive path to the folder that contains `pasw.manifest.json` (written `<share root>` below). Illustrative: `My Drive/<path-to-pac>/<pac-name>/` or `gdrive:<path-to-pac>/<pac-name>`.
Projects folder: `pasw.manifest.json` `projects.root` (default `Projects/`).

### Install the pointer

There is no persistent Gem or Project Instructions field. Paste the adapter into the current Agent-tab thread at the start of a PAC/PASW task. Agents cannot edit a stored pointer; they propose text and the PASW Owner pastes it. The paste holds no standing rules. It **MUST** state `participant_id`. It **MUST** state the full Drive path to the workspace root as `<share root>` and the mount mode (`ro` or `rw`). Include `Persona: <line>` only when this participant has a persona.

Placeholders:

- `<participant_id>` = this participant’s `participant_id` in `roster.csv`.
- `<Name>` = this participant’s `participant_name` in `roster.csv`.
- `<share root>` = the full Google Drive path to the folder that contains `pasw.manifest.json` (illustrative `My Drive/<path-to-pac>/<pac-name>/` or `gdrive:<path-to-pac>/<pac-name>`). Never a bare PAC folder name.
- `<ro|rw>` = mount mode for this PAC (`ro` or `rw`).
- `<projects.root>` = `pasw.manifest.json` `projects.root` (default `Projects/`).
- `<project>` = working focus (path under `projects.root`). It is **not** an access limit.
- Name `Persona: <line>` only when this participant has a persona.

Paste **with a persona**:

```text
participant_id: <participant_id>. Participant: <Name>. Persona: <line>. PAC root (full Drive path): <share root> (mount: <ro|rw>). Project: <share root>/<projects.root>/<project>. If PAC standing rules are not already loaded in this thread, first read SPEC.md at the PAC root (session adapter, mount modes, start order), then follow root AGENTS.md. Before anything else, use the signed-in Google Drive connector as roster share_identity for this participant_id to rescan the workspace root at the full Drive path <share root>, read roster.csv, confirm this participant_id, read AGENTS.md at its root, and follow its start order and precedence. Stay inside this workspace root; do not browse, read, or write Drive files outside it; do not pull unrelated personal Drive, Gmail, or Calendar data into PASW files; and do not interrupt unrelated ongoing tasks in this thread. Never copy persona files into the PASW. Never modify a ro PAC. Do not write PAC task state or persona preferences into native Gemini memory unless the user explicitly asks. Instance state: Personas/<line>/<participant_id>/. This prompt holds no standing rules. When this PAC/PASW task finishes, unmount the persona, stop using that voice, and return to the agent's normal voice.
```

Paste **without a persona** (no `Persona:` sentence):

```text
participant_id: <participant_id>. Participant: <Name>. PAC root (full Drive path): <share root> (mount: <ro|rw>). Project: <share root>/<projects.root>/<project>. If PAC standing rules are not already loaded in this thread, first read SPEC.md at the PAC root (session adapter, mount modes, start order), then follow root AGENTS.md. Before anything else, use the signed-in Google Drive connector as roster share_identity for this participant_id to rescan the workspace root at the full Drive path <share root>, read roster.csv, confirm this participant_id, read AGENTS.md at its root, and follow its start order and precedence. Stay inside this workspace root; do not browse, read, or write Drive files outside it; do not pull unrelated personal Drive, Gmail, or Calendar data into PASW files; and do not interrupt unrelated ongoing tasks in this thread. Never copy persona files into the PASW. Never modify a ro PAC. Do not write PAC task state or persona preferences into native Gemini memory unless the user explicitly asks. This prompt holds no standing rules. When this PAC/PASW task finishes, return to the agent's normal voice and leave other tasks in this thread undisturbed.
```

The path names this chat’s usual project. It must not become the long-term store of rules.

Task closeout (paste or follow when the PAC/PASW work is done):

```text
Unmount this PAC/PASW task. Stop using the mounted persona voice. Return to the agent's normal voice. Do not keep PAC task state or persona preferences in native Gemini memory. Leave unrelated ongoing tasks in this thread undisturbed.
```

### Verify

In **one Agent-tab session**, run these three checks in order. Stop at the first failure. Substitute values from `pasw.manifest.json` and `roster.csv` before pasting. Use the full Drive path for `<share root>` (illustrative `My Drive/<path-to-pac>/<pac-name>/` or `gdrive:<path-to-pac>/<pac-name>`). Unrelated work already in the thread **MUST** be left undisturbed.

- **Start chain.** If PAC standing rules are not already loaded, read `SPEC.md` at the PAC root first. Then rescan from `pasw.manifest.json` at the full Drive path `<share root>`, then `roster.csv` → root `AGENTS.md` → `USER.md` → `AGENTS.GeminiConsumerAgent.md` if it exists → persona files (if any) → project `AGENTS.md` → project `MEMORY.md` if present. Precedence is root > `USER.md` > platform > project > persona. This `participant_id` is on `roster.csv`. Work stays inside this workspace root. The replace rule is archive-before-replace (`<Basename>_<YYYY-MM-DD>_<note>.<ext>` in `Archive/`, move first, report duplicates as open until trashed, no `_ToTrash`).
- **Persona and project context.** Confirm persona files (if any) at `Personas/<line>/<participant_id>/` and summarize `<projects.root>/<project>/` including `project.json`. If `projects.root` has no project trees, say so. State the exact `repos` list (empty if unset). If a listed repository cannot be accessed, report the exact reason rather than guessing. Working focus is not an access wall. Missing repo access blocks only work that needs that repository. After the check, unmount the persona if this was only a verify pass.
- **Reversible write and cleanup.** Put `smoke-test_geminiconsumeragent_<YYYY-MM-DD>.md` in `<share root>/Archive` with a one-line “safe to trash” message using the native Drive write in workspace `AGENTS.GeminiConsumerAgent.md`, then verify with a fresh Drive metadata and content read (report the actual MIME type) and trash it (PASW Owner trashes if refused). Without editing the live file, copy `AGENTS.GeminiConsumerAgent.md` into `Archive/` as `AGENTS.GeminiConsumerAgent_<YYYY-MM-DD>_smoke_test.md` the same way and trash the copy. State the rule 3 fallback: copy the original into `Archive/` with the dated name, write the replacement as a new file, trash the old original once the PASW Owner approves (or ask the PASW Owner to trash it by exact name and path), and report the duplicate as open until it is trashed.

### Platform-specific rules and gotchas

- **Working focus, not an access wall.** `<project>` in the paste names this task’s usual project. Every agent on `roster.csv` may use every project in the share. One `geminiconsumeragent` roster row per owner is the default; it is not an access wall.
- **No Notebook or Project Instructions.** This Agent tab does not see Gemini Notebook or Project instruction fields. Bootstrap from `SPEC.md` when PAC rules are not already loaded in the thread.
- **Single continuous thread.** Feather coexistence: keep this PAC/PASW task inside the mounted PAC and PASW root, and do not interrupt unrelated ongoing tasks. Unmount the persona and restore the agent’s normal voice when the task finishes.
- **Zero native-memory bleed.** Never copy persona files into the PASW. Never modify a `ro` PAC. Do not write PAC task state or persona preferences into native Gemini memory unless the user explicitly asks to save a preference there.
- **Google Drive writes.** Follow workspace `AGENTS.GeminiConsumerAgent.md` (copy from [`../templates/AGENTS.GeminiConsumerAgent.md`](../templates/AGENTS.GeminiConsumerAgent.md)). This platform can write directly into a Drive folder; verify every write and report the actual MIME type (Drive may auto-convert `.md` to a Google Doc). Do not restate those limits here.
- **PAC-root scope.** Gemini Consumer Agent runs under the PASW Owner’s Google account with full Google Drive access. The pointer names the full Drive path to the workspace root (illustrative `My Drive/<path-to-pac>/<pac-name>/` or `gdrive:<path-to-pac>/<pac-name>`), not "the shared folder `<pac-name>`". This agent **MUST** stay scoped strictly inside that workspace root for this task. Do not browse, read, or write unrelated Drive files outside it.
- **Owner Drive identity does not waive the irreversible-action gate.** Even when the connector runs under the PASW Owner’s Google Drive account (with owner-level Drive permissions), this agent still obeys root `AGENTS.md`’s irreversible-action approval gate. Never trash or permanently delete without PASW Owner approval.
- If the storage connector is Google Drive, see [`google-drive.md`](google-drive.md) for owner-only trash and the `drive.file` scope troubleshooting note.

## Workspace files to create

PASW Owners bootstrapping a **new** workspace create these files from [`../templates/`](../templates/). Operators joining an existing workspace skip this section.

| Workspace file | Create from |
| --- | --- |
| `AGENTS.GeminiConsumerAgent.md` | Use [`../templates/AGENTS.GeminiConsumerAgent.md`](../templates/AGENTS.GeminiConsumerAgent.md) for workspace-level Google Drive write constraints, feathered-thread scope, and native-memory limits. Do not put `participant_id` in that file. |
| `Setup/SETUP.GeminiConsumerAgent.md` | Copy [`../templates/Setup/SETUP.platform.template.md`](../templates/Setup/SETUP.platform.template.md) and plug in the pointer and verification steps above. |
