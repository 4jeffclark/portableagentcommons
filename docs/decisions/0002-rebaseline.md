# 0002. Rebaseline to format_version 0.0-draft

**Status:** Accepted
**Date:** 2027-01-02

Replace the v0.2.x member-standard model with the unit
model captured by the 2027-01-01 Drive example (commit
`d53387a` on `example-import`).

## Decision

- Three unit formats, kept distinct: PAC package (`.pac`),
  PASW workspace (`.pasw`), PABS persona (`.pabs`).
  Projects live inside a PASW. Say package, never bundle.
- A package holds only `manifest.json` and `AGENTS.md`.
  Its manifest is a pure index: `kind` `package`,
  `format_version`, `name`, then flat lists `workspaces`,
  `personas`, `projects`, each `{name, location}`.
- Every persona and project keeps its own manifest. No
  unit points back to a package. A workspace has no
  manifest.
- PABS is one persona, one instance. A line of instances
  is a clone of an archetype with a single `lineage`
  parent.
- `format_version` is `"0.0-draft"` until the owner locks
  the spec.
- PAC Manager (`examples/pac-manager.pabs`)
  `validate` is the repository validator.
  JSON Schema validators and the
  v0.2.x `pasw/`, `persona/`, `pabs/standard/`, `schemas/`,
  and `scripts/` trees are withdrawn.
- The filled example is the only example, at `examples/`
  with relative locations.
- Platform adapters are `AGENTS.<Platform>.md` at the
  workspace root, user-authored, never runtime code.
- `SPEC.md` is the single normative document, ordered
  Model, Session behavior, Artifact Specifications.
- Decision 0001 remains the naming-history record. This
  rebaseline does not claim a four-letter PA naming
  pattern in the live spec. PABS now names a persona unit,
  not a behavior pack.

## Supersedes

Live use of `pac.manifest.json`, `pasw.manifest.json`,
`persona.manifest.json`, `pack.pabs.json`, `project.json`,
root `roster.csv`, workspace `USER.md`, persona instance
folders, `participant_id`, `pabsVersion` / `packId`, and
layer folder names `layer0-workflows` through
`layer3-playbooks`.

The live format version is now `"0.1.0"`. See
[`0003-lock-0.1.0.md`](0003-lock-0.1.0.md).
