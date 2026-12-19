# Portable Agent Commons (PAC)

Independent open-standards umbrella for **portable agent behavior packs** and **shared workspaces**.

| | |
| --- | --- |
| Umbrella | **PAC** — Portable Agent Commons |
| License | [Apache-2.0](LICENSE) |

PAC defines two subspecs. Subspec names are four letters starting with **PA**, never `PAC*`.

| Subspec | Expansion | Extension | Role |
| --- | --- | --- | --- |
| **PABS** | Portable Agent Behaviors Stack | `.pabs` | Portable behavior packs (workflows, skills, overlays, playbooks, contracts) |
| **PASW** | Portable Agent Shared Workspace | `.pasw` | Shared workspace for hosted agents, private agents, and humans |

Names, rejected candidates, and archive extensions: [`docs/decisions/0001-naming.md`](docs/decisions/0001-naming.md). Source trees and copy notes: [`PROVENANCE.md`](PROVENANCE.md).

## How instances travel

A **PABS pack instance** (`{packId}.pabs/`) or a **PASW workspace instance** may travel **alone** (copied or published as its own tree).

They may also travel **together** inside a **PAC archive**:

| Form | Use |
| --- | --- |
| `.pac.zip` | PAC archive (zip) |
| `.pac.gz` | PAC archive (gzip) |
| `.pacx` | Single-extension alternative for the same archive |

Do **not** use a bare `.pac` extension. It clashes with Proxy Auto-Config. Archive layout: [`SPEC.md`](SPEC.md).

## Layout

| Path | What it is |
| --- | --- |
| [`pabs/`](pabs/) | PABS standards workbench (authoring/execution standard, schemas, validator) |
| [`pasw/`](pasw/) | PASW specification, starter kit, schemas, and informative adapters |
| [`examples/hello-world/`](examples/hello-world/) | Minimal published PABS pack |
| [`examples/portfolio-coach/`](examples/portfolio-coach/) | PortfolioCoach published PABS pack |
| [`SPEC.md`](SPEC.md) | PAC archive / container |
| [`PROVENANCE.md`](PROVENANCE.md) | Source repositories and commit SHAs |
| [`AGENTS.md`](AGENTS.md) | Contributor notes for agents working in this repo |

## Bootstrap a PASW workspace

Copy [`pasw/templates/`](pasw/templates/) to a new shared storage root (cloud drive, synced folder, local filesystem, or git/object store), then:

1. Set `pac.manifest.yaml` `root.folderName` to the storage-root display name.
2. Fill `roster.csv` (owner + agent participants). Identities come from the roster, never from hardcoded accounts.
3. Copy `AGENTS.platform.template.md` and `Setup/SETUP.platform.template.md` for each product that will join.
4. Validate:

```bash
pip install -r pabs/standard/requirements.txt
python pasw/scripts/validate-pasw.py
```

Normative spec: [`pasw/SPEC.md`](pasw/SPEC.md). Informative platform bindings: [`pasw/adapters/`](pasw/adapters/).

## Validate PABS

Start at [`pabs/README.md`](pabs/README.md). Normative files live in `pabs/standard/`.

```bash
pip install -r pabs/standard/requirements.txt
python pabs/standard/validate-manifests.py
python pabs/standard/validate-manifests.py $(find examples -name '*.pabs.yaml' | sort)
```

`pabsVersion: "0.1"` on pack manifests is the **wire schema** version. Individual standard documents (`pabs-authoring.md`, checklists, and so on) carry their own document revision in the title.

Standalone PABS distribution repos contain only `README.md` and `*.pabs/` at repo root. This commons repository also hosts reference packs under [`examples/`](examples/).
