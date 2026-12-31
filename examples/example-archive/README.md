# Example PAC (unpacked)

Canonical `pacVersion: "0.2"` unzipped PAC. A packed archive file would be `.pac.zip`, `.pac.gz`, or `.pacx`. Do not use a bare `.pac` file extension.

| Entry | Role |
| --- | --- |
| `pac.manifest.json` | PAC index (`kind: "pac"`) |
| `AGENTS.md` | Orientation to the PAC specification; points on to the `AGENTS.md` of each declared PASW, PABS, and Persona unit |
| `example-persona.persona/` | Standalone Persona unit |
| `example-workspace.pasw/` | PASW workspace unit |
| `hello-world.pabs/` | Sibling read-only PABS pack unit |
| `repo` unit `portableagentcommons` | Pointer-only git reference (`https://github.com/4jeffclark/portableagentcommons`, `access: "ro"`). The PAC does not carry the clone. |

This PAC shows the three first-party member standards plus a git repository unit as siblings. The PASW workspace also hosts `Personas/example-persona/` for multi-participant instance state. The sibling `example-persona.persona/` unit is the standalone copy; a snapshot of a hosted line would add `derivedFrom` and would normally be mounted `ro`. A PAC persona unit with `source: "uri"` that points at `Personas/<line>/` loads the line files only. The example project's `project.json` `repos` list cross-references the same URL. The PABS pack is composed here as a sibling unit rather than installed under `Skills/`. The installed-under-Skills form is [`../hello-world-in-pasw/`](../hello-world-in-pasw/).

PAC specification: [`../../SPEC.md`](../../SPEC.md). Validate:

```bash
python scripts/validate-pac.py examples/example-archive
```
