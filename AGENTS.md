# Contributor notes (this repository)

Portable Agent Commons (PAC) is the standards umbrella in this repository. Do not treat this tree as a product runtime. This one repository holds PAC, PABS, PASW, and examples.

## Read first

| Need | Read |
| --- | --- |
| Names, extensions, rejected candidates | [`docs/decisions/0001-naming.md`](docs/decisions/0001-naming.md) |
| PAC archive | [`SPEC.md`](SPEC.md) |
| PABS (behavior packs) | [`pabs/README.md`](pabs/README.md), then `pabs/standard/` |
| PASW (shared workspace) | [`pasw/SPEC.md`](pasw/SPEC.md), starter kit in [`pasw/templates/`](pasw/templates/) |
| Where the copy came from | [`PROVENANCE.md`](PROVENANCE.md) |

## Rules

- **No functional or design changes** to PABS relative to the sourced workbench and example packs, except branding (identifiers, `{packId}.pabs/`, `pack.pabs.yaml`, `<id>.pabs.yaml`, schema/validator names, Apache-2.0 license text) and the coherence fixes listed in this file. Predecessor names are recorded only in [`PROVENANCE.md`](PROVENANCE.md) and [`docs/decisions/0001-naming.md`](docs/decisions/0001-naming.md).
- Subspec names are four letters starting with PA, never `PAC*`. PAC is the umbrella only.
- Do not use a bare `.pac` extension (Proxy Auto-Config clash). Archives are `.pac.zip`, `.pac.gz`, or `.pacx`.
- PASW is a **normative specification** plus a copy-ready starter kit. Maintain [`pasw/SPEC.md`](pasw/SPEC.md), [`pasw/templates/`](pasw/templates/), [`pasw/schemas/`](pasw/schemas/), and informative [`pasw/adapters/`](pasw/adapters/). Do not reintroduce live-instance names, personal emails, or account ids. Origin notes belong in [`PROVENANCE.md`](PROVENANCE.md).
- This repository is **public**. No personal emails, account ids, hostnames, IPs, or secrets.
- Validate after pack, schema, or PASW edits:

```bash
pip install -r pabs/standard/requirements.txt
python pabs/standard/validate-manifests.py
python pabs/standard/validate-manifests.py $(find examples -name '*.pabs.yaml' | sort)
python pasw/scripts/validate-pasw.py
python3 scripts/check-predecessor-name.py
```

- Published packs run from [`examples/`](examples/). `pabs/documentation/` is product guide and historical material, not an execution target.
- `pabs/documentation/dev-archive/` is historical, not normative.
