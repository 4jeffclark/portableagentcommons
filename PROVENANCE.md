# Provenance

This repository is a **rebranded copy** of the predecessor PACS standards and example packs into Portable Agent Commons (PAC), plus a PASW document derived from Open Agent Workbench and the live shared workspace. Git history of the sources was not imported.

**Topology:** PAC is this **one** public repo ([4jeffclark/portableagentcommons](https://github.com/4jeffclark/portableagentcommons)). There is no `PortableAgentCommons` GitHub organization. Source trees below were copied into folders here (`pabs/`, `examples/hello-world/`, `examples/portfolio-coach/`); they are not published as separate PAC standard repos. The reference platform is [4jeffclark/openagentworkbench](https://github.com/4jeffclark/openagentworkbench).

Source repositories are **read-only** for this work; they were not modified.

## Source commits

Recorded from `main` (or the default branch) at copy time.

| Source | Role | Commit SHA | Commit date (from git) |
| --- | --- | --- | --- |
| [4jeffclark/pacs-workbench](https://github.com/4jeffclark/pacs-workbench) | PABS workbench (`pabs/`) | `a1a3bdbd7f03c41475654b93457e18882c5ec5ac` | 2026-07-04 |
| [4jeffclark/hello-world-pacs](https://github.com/4jeffclark/hello-world-pacs) | Example pack (`examples/hello-world/`) | `3cd321ba4eab3545d20a4c9c5657198ee0a9eeb9` | 2026-07-03 |
| [4jeffclark/portfolio-coach-pacs](https://github.com/4jeffclark/portfolio-coach-pacs) | Example pack (`examples/portfolio-coach/`) | `f9885715edbfc9d993cfac205c63dc7820eb6281` | 2026-07-26 |
| [4jeffclark/openagentworkbench](https://github.com/4jeffclark/openagentworkbench) | PASW derivation, naming topology, OAW links | `06986809ca45b37aea39e8e32dd75d10ccb69d6a` | 2026-12-13 |

Copy notes:

- Branding refactor is complete in the copied trees: PACS → PABS, `pacs` → `pabs`, `.pacs` → `.pabs`, `pack.pacs.yaml` → `pack.pabs.yaml`, `{packId}.pacs/` → `{packId}.pabs/`, `pacsVersion` → `pabsVersion`, schema `$id` host `pacs.dev` → `openagentworkbench.org/pac`. Behavior and layer design are unchanged.
- License on this repository is **Apache-2.0**. Pack manifest `license` fields that said MIT or TBD were aligned to Apache-2.0 in the copies.
- `TeamFoundry` in copied prose, if any, was replaced with Open Agent Workbench.
- PASW has no prior spec repo. The document in `pasw/` was first derived from OAW (`docs/decisions/0001-naming-and-topology.md`, `docs/refactor/inventory-and-term-map.md`, product documentation) and from the live Google Drive folder `AgentsProjectsShare/` as observed 2026-12-13. It was updated 2026-12-16 against the Drive exemplar `myfirstprojects.pac/` (cloned from that legacy share on 2026-12-13) and owner decisions for roster and access. Personal emails, account ids, hostnames, IPs, and secrets are omitted.
- Remaining `PACS` / `pacs` strings in this file and in [`docs/decisions/0001-naming.md`](docs/decisions/0001-naming.md) are historical (source repo names and rejected-name record).
