# Workflow — stub-pabs

Create a compliant PABS persona skeleton.

## Steps

1. Run `skills/load-standard`.
2. Ask only for the persona name and description.
3. Write `manifest.json`, `AGENTS.md`, `SOUL.md`, `IDENTITY.md`, and `README.md`.
4. Set the manifest `name` to the lowercase id, and `kind` to `persona`.
5. Create `workflows/`, `skills/`, `overlays/`, `playbooks/`, `contracts/`, and `assets/`.
6. Put a `README.md` in each empty layer folder, using the layer README text.
7. Set the six layer lists to `[]`.
8. Do not add `lineage` unless the user asks to record a parent.
9. Run `skills/validate` on what this workflow produced. Report errors and warnings.
