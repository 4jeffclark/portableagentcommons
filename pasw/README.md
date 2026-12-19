# PASW — Portable Agent Shared Workspace

PASW is the Portable Agent Commons subspec for a **shared workspace** used by hosted agents, private agents, and humans. Extension: `.pasw`.

This directory is **documentation only**. There is no PASW runtime or schema validator here.

The live instance today is a Google Drive folder named **`myfirstprojects.pac`** (observed 2026-12-17; Cursor desktop and setup-guide layout verified 2026-12-18). Access is sharing that folder with the agent work account. Who may use the PAC is `roster.csv` at the share root (`pac.manifest.yaml` `access.scope: whole-pac`, `access.roster: roster.csv`): everyone on the roster is entitled to all projects in that PAC. Grok Bot descriptions name persona + PAC; Grok web Instructions name the usual project, not an access limit. Cursor desktop joins with a user-level `/join-pac <pac-location> [project]` command (`~/.cursor/commands/join-pac.md`). Formal per-project binding inside one PAC is not required; compartmentalize by making additional PAC workspaces. The share itself is not in git.

Grok web: the owner’s read-only startup verification passed 2026-12-17 in all eight Grok web projects (setup-guide step 4 checks 2 and 3 were not in that test). Grok Bot: description-as-pointer adapter and owner-edited `roster.csv` (interim baseline until the product UI shows the description); smoke test still unverified. Cursor desktop: verified 2026-12-18 on the Drive exemplar (project `Investing`) — Drive sign-in, `/join-pac`, start chain, project datastore summary, create, copy, and rule 3 fallback. Reading a git repo named in `project.yaml` `repo` is not yet tested (`Investing` has `repo: null`). Cursor cloud agents must not get Drive access.

Each project’s `project.yaml` has a top-level `repo` field (or `null`). `pac.manifest.yaml` is the workspace descriptor (`root.folderName`, `projects` index, `access.roster`). Cursor desktop, Grok Bot, and Grok web share one Cursor Google OAuth grant; signing in from Cursor desktop can overwrite it with the narrower `drive.file` scope (`403 appNotAuthorizedToFile`; Grok Bot `user-Google-drive` drops from about 102 tools to about 22). Recover by reconnecting Drive from Grok Bot (`force_reauth: true`). The Cursor Drive plugin can create and copy in the shared folder but refuses to trash shared files; ask the owner to trash by exact name and path (rule 3).

| Document | Contents |
| --- | --- |
| [`SPEC.md`](SPEC.md) | What exists today: roster and access, start order, precedence, folders, persona files, Skills library, ProjectsDataStores, verified adapters |
| [OAW naming decision](https://github.com/4jeffclark/openagentworkbench/blob/main/docs/decisions/0001-naming-and-topology.md) | PASW as PAC subspec; access by sharing with the agent work account |
| [PAC umbrella](../README.md) | How PASW instances travel alone or in a `.pac.zip` / `.pac.gz` / `.pacx` archive |

Anything not confirmed from the live `myfirstprojects.pac` tree, the access decisions in [`SPEC.md`](SPEC.md), OAW, or the PABS source trees listed in [`../PROVENANCE.md`](../PROVENANCE.md) is marked **TBD - confirm against live workspace** in the spec.

This spec omits personal emails, account ids, hostnames, IPs, and secrets. The older share name `AgentsProjectsShare/` is historical.
