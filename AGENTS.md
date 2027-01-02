# Contributor notes

This folder is the Portable Agent Commons authoring spec
repository: PAC packages, PASW workspaces, and PABS
personas.

This repository follows the
[Portable Agent Commons](https://github.com/4jeffclark/portableagentcommons)
authoring spec.

## Read first

| Need | Read |
| --- | --- |
| Concept and navigation | [`README.md`](README.md) |
| Normative contract | [`SPEC.md`](SPEC.md) |
| Filled example | [`examples/`](examples/) |
| Source history | [`PROVENANCE.md`](PROVENANCE.md) |
| Decision records | [`docs/decisions/`](docs/decisions/) |

## Rules

- `format_version` stays `"0.0-draft"` until the owner
  locks the spec.
- Say package, never bundle. PAC, PASW, and PABS stay
  distinct.
- Do not use a bare `.pac` file. Package folders may be
  archived as `.pac.zip`, `.pac.gz`, or `.pacx`.
- Keep `SPEC.md` platform-neutral. Host constraints belong
  in `AGENTS.<Platform>.md` on a workspace.
- Trees and fenced code in this repository stay about 50
  characters wide. Put comments on lines below a block.
- This repository is public. No secrets, credentials,
  account ids, or personal contact details. Example
  project content under `examples/` may include
  private (RFC1918) LAN addresses and internal
  hostnames.
- The example on disk is the only example. Keep its
  `location` values relative.
- PAC Manager `validate` is the repository validator.

Validate after spec, example, or validator edits:

```bash
python \
  examples/pac-manager.pabs/skills/\
validate/scripts/run.py examples
```

Then, from
`examples/pac-manager.pabs/assets/pac-lib`:

```bash
PYTHONPATH=. python -m unittest \
  discover -s tests -q
```

Then, from
`examples/MyWorkspace.pasw/Personas/`
`portfolio-coach.pabs/assets/pc-lib`:

```bash
python -m unittest discover -s tests -q
```
