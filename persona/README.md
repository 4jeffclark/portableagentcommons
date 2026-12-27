# Persona

A persona is a portable voice, identity, and optional bundled memory. AI products keep those in vendor silos, so moving an agent (or sharing one definition across several of a person's own agents) means rewriting the same files.

Persona is the Portable Agent Commons member standard for that unit. Standalone folders use `{id}.persona/`. PASW workspaces host the same format at `Personas/<line>/` and add per-participant instance folders.

| Document | Contents |
| --- | --- |
| [`SPEC.md`](SPEC.md) | Normative Persona specification v0.2 (RFC 2119): layout, manifest, mount modes, user-controlled segmentation, PASW composition |
| [`templates/example-persona.persona/`](templates/example-persona.persona/) | Copy-ready standalone unit |
| [`schemas/persona.manifest.schema.json`](schemas/persona.manifest.schema.json) | JSON Schema for `persona.manifest.json` |
| [`scripts/validate-persona.py`](scripts/validate-persona.py) | Validate a Persona unit directory |
| [`../SPEC.md`](../SPEC.md) | PAC specification: composition, mount modes, `pac.manifest.json` |
| [`../pasw/SPEC.md`](../pasw/SPEC.md) | PASW overlay: `Personas/<line>/<participant_id>/` instance state |

## Bootstrap a standalone unit

1. Copy [`templates/example-persona.persona/`](templates/example-persona.persona/) to `{id}.persona/`.
2. Fill `persona.manifest.json` (`id`, `name`), `SOUL.md`, and `IDENTITY.md`.
3. Include `MEMORY.md` and `memory/` only when you want that state to travel with the unit.
4. Declare the unit in a PAC `pac.manifest.json` (inline `path` or `uri`) with `access` `ro` or `rw`.

## Validate

From the repository root:

```bash
pip install -r pabs/standard/requirements.txt
python persona/scripts/validate-persona.py
python persona/scripts/validate-persona.py /path/to/example-persona.persona
python -m unittest discover -s persona/tests -q
```
