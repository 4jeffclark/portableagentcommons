# Portable Agent Commons (PAC)

Portable Agent Commons is an independent open-standards umbrella for agent behavior packs and shared workspaces. It is not a product of Open Agent Workbench (OAW). **OAW is the reference platform** that promotes these standards: [4jeffclark/openagentworkbench](https://github.com/4jeffclark/openagentworkbench).

All PAC documents live **in this one repository**. There is no `PortableAgentCommons` GitHub organization and no separate `pac` / `pabs` / `pasw` / `examples` repositories.

| | |
| --- | --- |
| Umbrella | **PAC** — Portable Agent Commons |
| Site (promotion) | [openagentworkbench.org](https://openagentworkbench.org) |
| Reference platform | [4jeffclark/openagentworkbench](https://github.com/4jeffclark/openagentworkbench) |
| License | [Apache-2.0](LICENSE) |

PAC defines two subspecs. Subspec names are four letters starting with **PA**, never `PAC*`.

| Subspec | Expansion | Extension | Role |
| --- | --- | --- | --- |
| **PABS** | Portable Agent Behaviors Stack | `.pabs` | Portable behavior packs (workflows, skills, overlays, playbooks, contracts). Predecessor name: see [`docs/decisions/0001-naming.md`](docs/decisions/0001-naming.md). |
| **PASW** | Portable Agent Shared Workspace | `.pasw` | Shared workspace for hosted agents, private agents, and humans. |

See [`docs/decisions/0001-naming.md`](docs/decisions/0001-naming.md) for names, rejected candidates, and archive extensions.

## How instances travel

A **PABS pack instance** (`{packId}.pabs/`) or a **PASW workspace instance** may travel **alone** (copied or published as its own tree).

They may also travel **together** inside a **PAC archive**:

| Form | Use |
| --- | --- |
| `.pac.zip` | PAC archive (zip) |
| `.pac.gz` | PAC archive (gzip) |
| `.pacx` | Single-extension alternative for the same archive |

Do **not** use a bare `.pac` extension. It clashes with Proxy Auto-Config.

Archive layout and index naming: [`SPEC.md`](SPEC.md).

## Layout

| Path | What it is |
| --- | --- |
| [`pabs/`](pabs/) | PABS standards workbench (normative authoring/execution standard, schemas, validator, reference instance) |
| [`pasw/`](pasw/) | PASW specification (documentation only; describes the live Drive exemplar `myfirstprojects.pac`) |
| [`examples/hello-world/`](examples/hello-world/) | Minimal published PABS pack |
| [`examples/portfolio-coach/`](examples/portfolio-coach/) | PortfolioCoach published PABS pack |
| [`SPEC.md`](SPEC.md) | PAC archive / container |
| [`PROVENANCE.md`](PROVENANCE.md) | Source repositories and commit SHAs |
| [`AGENTS.md`](AGENTS.md) | Contributor notes for agents working in this repo |

## PABS

Start at [`pabs/README.md`](pabs/README.md). Normative files:

1. [`pabs/standard/pabs-authoring.md`](pabs/standard/pabs-authoring.md)
2. [`pabs/standard/pabs-execution.md`](pabs/standard/pabs-execution.md)
3. [`pabs/standard/pre-run-checklist.md`](pabs/standard/pre-run-checklist.md)
4. [`pabs/standard/post-run-checklist.md`](pabs/standard/post-run-checklist.md)

Validate manifests:

```bash
pip install -r pabs/standard/requirements.txt
python pabs/standard/validate-manifests.py
python pabs/standard/validate-manifests.py examples/hello-world/hello-world.pabs/pack.pabs.yaml \
  examples/hello-world/hello-world.pabs/layer3-playbooks/hello-world/hello-world.pabs.yaml
```

Behavior is unchanged from the sourced workbench and example packs listed in [`PROVENANCE.md`](PROVENANCE.md); only names, identifiers, folder suffixes, and filename extensions were rebranded.

## PASW

PASW documents the shared workspace as it exists today (Google Drive folder `myfirstprojects.pac/`, accessed by sharing with an agent work account). The share-root `roster.csv` is the access record: everyone on a PAC’s roster is entitled to all projects in that PAC. Formal per-project binding inside one PAC is not required. See [`pasw/README.md`](pasw/README.md) and [`pasw/SPEC.md`](pasw/SPEC.md). Items not confirmed from sources are marked **TBD - confirm against live workspace**.
