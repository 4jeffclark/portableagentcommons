# 0001. Naming (Portable Agent Commons)

**Status:** Accepted (historical ADR)  
**Approved by:** repository owner  

**Date:** 2026-12-12  

Brand names, subspec identifiers, and file extensions for Portable Agent Commons. This is not a schema or CLI spec. Normative PASW rules live in [`pasw/SPEC.md`](../../pasw/SPEC.md). Platform topology (OAW Foundry / Forge / HQ) lives in [4jeffclark/openagentworkbench](https://github.com/4jeffclark/openagentworkbench) `docs/decisions/0001-naming-and-topology.md`. Origin history for the first PASW draft is recorded in [`PROVENANCE.md`](../../PROVENANCE.md).

## Decision

### PAC (umbrella)

**Portable Agent Commons (PAC)** is the independent open-standards umbrella. It is not an OAW product and does not get a second website. Open Agent Workbench promotes PAC from [openagentworkbench.org](https://openagentworkbench.org).

This repository (`4jeffclark/portableagentcommons`) holds **all** PAC documents and the PABS/PASW trees (`pabs/`, `pasw/`, `examples/`, plus root README/SPEC for the PAC container). There is **no** `PortableAgentCommons` GitHub organization and **no** separate `pac` / `pabs` / `pasw` / `examples` repositories.

### Four-letter PA rule

Subspec names are **exactly four letters starting with PA**. They must **never** be `PAC*` (that prefix is reserved for the umbrella, so a subspec named PACS/PACT/PACE/… reads as “a kind of PAC” and collides with the umbrella).

### Subspecs

| Subspec | Expansion | Extension | Role |
| --- | --- | --- | --- |
| **PABS** | Portable Agent Behaviors Stack | `.pabs` | Replaces **PACS** as the *name of the standard*. Layers: workflows, skills, overlays, playbooks, contracts. Pack instance directory: `{packId}.pabs/`. Pack shell: `pack.pabs.yaml`. Playbook: `<id>.pabs.yaml`. |
| **PASW** | Portable Agent Shared Workspace | `.pasw` | Shared workspace for hosted agents, private agents, and humans. Access is the storage provider’s native share or ACL; who may use a given PAC is the storage-root `roster.csv`. |

In **this** repository the branding refactor is complete on disk (unlike the OAW tree, which still keeps some historical TeamFoundry identifiers). PABS identifiers, folders, and extensions use `pabs` / `.pabs`, not `pacs` / `.pacs`.

### PAC archive extensions

Instances travel alone or together in a PAC archive:

| Form | Use |
| --- | --- |
| `.pac.zip` | Zip archive |
| `.pac.gz` | Gzip archive |
| `.pacx` | Single-extension alternative |

Never a bare `.pac` (Proxy Auto-Config clash).

## Rejected names

| Candidate | Why not |
| --- | --- |
| **PACS** | Reads as a plural of PAC; also clashes with medical imaging (Picture Archiving and Communication System). Replaced by **PABS**. Historical source repos keep the PACS name (`pacs-workbench`, `hello-world-pacs`, `portfolio-coach-pacs`). |
| **PAWS** | Collides with an existing personal-ai-work-system project. |
| **PACT** | `PAC*` — forbidden by the four-letter PA rule. |
| **PACE** | `PAC*` — forbidden by the four-letter PA rule. |
| **PALS** | Not adopted; does not name either subspec. |
| **Open Agent Factory** | Organization and domains already taken (recorded on the OAW decision). |
| **Catalog → Bench → Operations** | Proposed in OAW refactor notes; **not adopted** as product structure. |

## Consequences

- Prose and on-disk PABS names in this repo use PABS / `.pabs` / `pabsVersion` / `pack.pabs.yaml`.
- PASW is specified in `pasw/SPEC.md` with a starter kit in `pasw/templates/`. Packed instance directories **MAY** use `{id}.pasw/`. A storage-root *display name* **MAY** end in `.pac` (a folder, not a bare `.pac` file). Historical Drive folder names from the first draft are recorded only in [`PROVENANCE.md`](../../PROVENANCE.md).
- OAW ([4jeffclark/openagentworkbench](https://github.com/4jeffclark/openagentworkbench)) remains the reference platform and promotion surface; PAC is not a second site.
- Topology is this single public repo, not an org and not four split standard repos.
