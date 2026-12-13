# Contributor notes (this repository)

Portable Agent Commons (PAC) is the standards umbrella. Open Agent Workbench (OAW) is the platform that promotes it; do not treat this repo as the OAW product tree.

## Read first

| Need | Read |
| --- | --- |
| Names, extensions, rejected candidates | [`docs/decisions/0001-naming.md`](docs/decisions/0001-naming.md) |
| PAC archive | [`SPEC.md`](SPEC.md) |
| PABS (behavior packs) | [`pabs/README.md`](pabs/README.md), then `pabs/standard/` |
| PASW (shared workspace) | [`pasw/README.md`](pasw/README.md), [`pasw/SPEC.md`](pasw/SPEC.md) |
| Where the copy came from | [`PROVENANCE.md`](PROVENANCE.md) |

## Rules

- **No functional or design changes** to PABS relative to the sourced workbench and example packs, except the complete branding refactor (identifiers, `{packId}.pabs/`, `pack.pabs.yaml`, `<id>.pabs.yaml`, schema/validator names, Apache-2.0 license text). Predecessor names are recorded only in [`PROVENANCE.md`](PROVENANCE.md) and [`docs/decisions/0001-naming.md`](docs/decisions/0001-naming.md).
- Subspec names are four letters starting with PA, never `PAC*`. PAC is the umbrella only.
- Do not use a bare `.pac` extension (Proxy Auto-Config clash). Archives are `.pac.zip`, `.pac.gz`, or `.pacx`.
- PASW is documentation of **what exists today**. Mark unconfirmed items `TBD - confirm against live workspace`. Do not invent layout, files, or access rules.
- This repository is **public**. No personal emails, account ids, hostnames, IPs, or secrets.
- Validate after pack or schema edits:

```bash
pip install -r pabs/standard/requirements.txt
python pabs/standard/validate-manifests.py
python pabs/standard/validate-manifests.py $(find examples -name '*.pabs.yaml' | sort)
```

- `pabs/documentation/examples/` is format study only. Run published packs from `examples/`.
- `pabs/documentation/dev-archive/` is historical, not normative.
