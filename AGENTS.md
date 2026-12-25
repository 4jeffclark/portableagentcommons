# Contributor notes

This repository is the Portable Agent Commons (PAC) standards tree: PAC, PABS, PASW, and examples. It is not a product runtime.

## Read first

| Need | Read |
| --- | --- |
| Naming map and reader paths | [`README.md`](README.md) |
| PAC umbrella specification | [`SPEC.md`](SPEC.md) (member standards, Multi-PAC, archive packaging) |
| PABS (behavior packs) | [`pabs/README.md`](pabs/README.md), then `pabs/standard/` |
| PASW (shared workspace) | [`pasw/SPEC.md`](pasw/SPEC.md), starter kit in [`pasw/templates/`](pasw/templates/) |
| Filled PASW example | [`examples/example-workspace/`](examples/example-workspace/) |
| Pack inside a PAC | [`examples/hello-world-in-pasw/README.md`](examples/hello-world-in-pasw/README.md) |

## Rules

- Subspec names are four letters starting with PA, never `PAC*`. PAC is the umbrella only.
- Do not use a bare `.pac` extension (Proxy Auto-Config clash). Archives are `.pac.zip`, `.pac.gz`, or `.pacx`.
- PASW is a **normative specification** plus a copy-ready starter kit. Maintain [`pasw/SPEC.md`](pasw/SPEC.md), [`pasw/templates/`](pasw/templates/), [`pasw/schemas/`](pasw/schemas/), and informative [`pasw/adapters/`](pasw/adapters/).
- This repository is **public**. No personal emails, account ids, hostnames, IPs, or secrets.
- Validate after pack, schema, or PASW edits:

```bash
pip install -r pabs/standard/requirements.txt
python pabs/standard/validate-manifests.py
python pabs/standard/validate-manifests.py $(find examples -name '*.pabs.yaml' | sort)
python pasw/scripts/validate-pasw.py
python pasw/scripts/validate-pasw.py examples/example-workspace
python pasw/scripts/validate-pasw.py examples/example-archive/example-workspace.pasw
python pasw/scripts/validate-pasw.py examples/hello-world-in-pasw/workspace
```

- Published packs run from [`examples/`](examples/). `pabs/documentation/` is product guide, not an execution target.
