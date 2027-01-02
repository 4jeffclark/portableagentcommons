# PAC Manager

PAC Manager is a PABS persona. It holds capabilities that help users apply the Portable Agent Commons standard, and it serves as example content and rebaseline test material.

PAC Manager targets format version `0.0-draft` in `SPEC.md` of the standards repository. `load-standard` stops if the fetched spec is older than that version; if the fetched spec is newer, the spec wins and mismatches are reported.

## Capabilities

- `skills/load-standard` — fetch and digest the current spec, then confirm the format version to produce.
- `skills/validate` — check a local folder against the aligned model.
- `skills/reindex` — regenerate a persona's six layer lists, and optionally rebuild a package index.
- Workflows for stubbing a package, workspace, persona, or project, cloning a persona, and starting a session.

## Layout

```text
pac-manager.pabs/
  manifest.json
  AGENTS.md
  SOUL.md
  IDENTITY.md
  README.md
  workflows/
  skills/
  overlays/
  playbooks/
  contracts/
  assets/
```

`overlays/` and `playbooks/` are present and empty. Each holds a `README.md`.

## Try it

- *Validate this workspace folder.*
- *Create a PASW stub named notes.*
- *Reindex this persona's layer lists.*
