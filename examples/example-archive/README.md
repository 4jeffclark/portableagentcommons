# Example PAC (unpacked)

Canonical `pacVersion: "0.2"` unzipped PAC. A packed archive file would be `.pac.zip`, `.pac.gz`, or `.pacx`. Do not use a bare `.pac` file extension.

| Entry | Role |
| --- | --- |
| `pac.manifest.json` | PAC index (`kind: "pac"`) |
| `example-persona.persona/` | Standalone Persona unit |
| `example-workspace.pasw/` | PASW workspace unit |
| `hello-world.pabs/` | Sibling read-only PABS pack unit |

This PAC shows all three first-party member standards as sibling units. The PASW workspace also hosts `Personas/example-persona/` for multi-participant instance state. The PABS pack is composed here as a sibling unit rather than installed under `Skills/`. The installed-under-Skills form is [`../hello-world-in-pasw/`](../hello-world-in-pasw/).

PAC specification: [`../../SPEC.md`](../../SPEC.md). Validate:

```bash
python scripts/validate-pac.py examples/example-archive
```
