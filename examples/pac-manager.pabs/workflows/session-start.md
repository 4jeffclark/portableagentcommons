# Workflow — session-start

Load the context chain in order.

## Steps

1. Run `skills/load-standard`.
2. Read the unit's `manifest.json` and `AGENTS.md`. A workspace has no manifest; read its `README.md` and `AGENTS.md`.
3. Read the workspace `AGENTS.md`, then the platform adapter `AGENTS.<Platform>.md` if it exists.
4. Read the project `AGENTS.md` when the work is in a project.
5. Read the persona files when a persona is in use.
6. Never load `Archive/`.
7. Run `skills/validate` in read-only mode as a health check of each loaded unit. This workflow produces no files. Report errors and warnings without changing the loaded units.
