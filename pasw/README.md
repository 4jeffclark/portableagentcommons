# PASW — Portable Agent Shared Workspace

PASW is the Portable Agent Commons subspec for a **shared workspace** used by hosted agents, private agents, and humans. Extension: `.pasw`.

This directory is **documentation only**. There is no PASW runtime or schema validator here.

The live instance today is an informal Google Drive folder named **`AgentsProjectsShare/`**. Open Agent Workbench (OAW) names this share as the transitional PASW backing store; the share itself is not in the OAW git tree.

| Document | Contents |
| --- | --- |
| [`SPEC.md`](SPEC.md) | What exists today: start order, precedence, folders, persona files, MEMORY.md loading, ProjectsDataStores, access method |
| [OAW naming decision](https://github.com/4jeffclark/openagentworkbench/blob/main/docs/decisions/0001-naming-and-topology.md) | PASW as PAC subspec; access by sharing with the agent work account |
| [PAC umbrella](../README.md) | How PASW instances travel alone or in a `.pac.zip` / `.pac.gz` / `.pacx` archive |

Anything not confirmed from OAW, the PABS source trees listed in [`../PROVENANCE.md`](../PROVENANCE.md), or the live `AgentsProjectsShare/` tree is marked **TBD - confirm against live workspace** in the spec.

This spec omits personal emails, account ids, hostnames, IPs, and secrets.
