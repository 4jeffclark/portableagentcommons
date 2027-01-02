# Provenance

This repository is a **rebranded copy** of Jeff Clark's
PACS standards and example packs into Portable Agent
Commons (PAC), plus a PASW document derived from Open Agent
Workbench and the live shared workspace. Git history of the
sources was not imported.

Source repositories are **read-only** for this work; they
were not modified.

On 2027-01-02 the live contract was rebaselined to
`format_version` `"0.0-draft"`. See
[`docs/decisions/0002-rebaseline.md`](docs/decisions/0002-rebaseline.md).
The owner then locked the spec as `"0.1.0"`. See
[`docs/decisions/0003-lock-0.1.0.md`](docs/decisions/0003-lock-0.1.0.md).
The example tree came from the Drive snapshot imported on
branch `example-import` at commit `d53387a`.

## Source commits

Recorded from `main` (or the default branch) at copy time.

| Source | Role | Commit SHA | Date |
| --- | --- | --- | --- |
| [4jeffclark/pacs-workbench](https://github.com/4jeffclark/pacs-workbench) | Original PABS workbench | `a1a3bdbd7f03c41475654b93457e18882c5ec5ac` | 2026-07-04 |
| [4jeffclark/hello-world-pacs](https://github.com/4jeffclark/hello-world-pacs) | Original hello-world pack | `3cd321ba4eab3545d20a4c9c5657198ee0a9eeb9` | 2026-07-03 |
| [4jeffclark/portfolio-coach-pacs](https://github.com/4jeffclark/portfolio-coach-pacs) | Original PortfolioCoach pack | `f9885715edbfc9d993cfac205c63dc7820eb6281` | 2026-07-26 |
| [4jeffclark/openagentworkbench](https://github.com/4jeffclark/openagentworkbench) | PASW derivation, naming topology | `06986809ca45b37aea39e8e32dd75d10ccb69d6a` | 2026-12-13 |

Copy notes:

- Branding refactor in the copied trees: PACS to PABS,
  `pacs` to `pabs`, `.pacs` to `.pabs`. Behavior of the
  copied packs was unchanged at copy time.
- License on this repository is **Apache-2.0**. Pack
  manifest `license` fields that said MIT or TBD were
  aligned to Apache-2.0 in the copies.
- `TeamFoundry` in copied prose, if any, was replaced with
  Open Agent Workbench.
- PASW had no prior spec repo. The original `pasw/`
  document was derived from OAW and from the live Google
  Drive folder `AgentsProjectsShare/` as observed
  2026-12-13. Personal emails, account ids, hostnames,
  IPs, and secrets are omitted.
- Remaining `PACS` / `pacs` strings in this file and in
  [`docs/decisions/0001-naming.md`](docs/decisions/0001-naming.md)
  are historical (source repo names and rejected-name
  record).
- After the 2027-01-02 rebaseline, Hello World is no longer
  shipped. PortfolioCoach ships as
  `examples/MyWorkspace.pasw/Personas/`
  `portfolio-coach.pabs`. PAC Manager ships as
  `examples/pac-manager.pabs`.
