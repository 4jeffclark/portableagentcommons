# Contributor notes

This repository is the Portable Agent Commons (PAC) standards tree: PAC, Persona, PASW, PABS, and examples.

## Read first

| Need | Read |
| --- | --- |
| Naming map and reader paths | [`README.md`](README.md) |
| PAC specification | [`SPEC.md`](SPEC.md) (architecture, session rules, named artifacts) |
| Persona | [`persona/README.md`](persona/README.md), then [`persona/SPEC.md`](persona/SPEC.md) |
| PABS (behavior packs) | [`pabs/README.md`](pabs/README.md), then `pabs/standard/` |
| PASW (shared workspace) | [`pasw/SPEC.md`](pasw/SPEC.md), starter kit in [`pasw/templates/`](pasw/templates/) |
| Filled PASW example | [`examples/example-workspace/`](examples/example-workspace/) |
| Pack inside a PAC | [`examples/hello-world-in-pasw/README.md`](examples/hello-world-in-pasw/README.md) |

## Rules

- Do not use a bare `.pac` extension (Proxy Auto-Config clash). Archives are `.pac.zip`, `.pac.gz`, or `.pacx`.
- PASW is a **normative specification** plus a copy-ready starter kit. Maintain [`pasw/SPEC.md`](pasw/SPEC.md), [`pasw/templates/`](pasw/templates/), [`pasw/schemas/`](pasw/schemas/), and adapter templates under [`pasw/adapters/`](pasw/adapters/).
- Persona is a **normative specification** plus a copy-ready starter unit. Maintain [`persona/SPEC.md`](persona/SPEC.md), [`persona/templates/`](persona/templates/), and [`persona/schemas/`](persona/schemas/).
- Treat [`pabs/standard/`](pabs/standard/) as the PABS contract. When `standard/` and an example disagree, update the example.
- Keep all four core specs (`SPEC.md`, `persona/SPEC.md`, `pasw/SPEC.md`, `pabs/standard/`) platform-neutral. Host-specific constraints (for example Grok Web Drive write handoff) belong in `AGENTS.<Platform>.md` and `pasw/adapters/`.
- Sketch-Then-Materialize: do not create whole example trees unless explicitly requested.
- This repository is **public**. No personal emails, account ids, hostnames, IPs, or secrets.
- Validate after pack, schema, PAC, Persona, or PASW edits:

```bash
pip install -r pabs/standard/requirements.txt
python scripts/validate-pac.py examples/example-archive
python -m unittest discover -s tests -q
python persona/scripts/validate-persona.py
python -m unittest discover -s persona/tests -q
python pasw/scripts/validate-pasw.py
python -m unittest discover -s pasw/tests -q
python pasw/scripts/validate-pasw.py examples/example-workspace
python pasw/scripts/validate-pasw.py examples/example-archive/example-workspace.pasw
python pasw/scripts/validate-pasw.py examples/hello-world-in-pasw/workspace
python pabs/standard/validate-manifests.py
python pabs/standard/validate-manifests.py $(find examples -name '*.pabs.json' | sort)
```

- Published packs run from [`examples/`](examples/). Execution agents use [`pabs/standard/`](pabs/standard/); [`pabs/documentation/`](pabs/documentation/) is the product guide.
