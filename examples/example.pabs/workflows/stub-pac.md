# Workflow — stub-pac

Create a compliant PAC package skeleton.

## Steps

1. Run `skills/load-standard`.
2. Ask only for the package name and description.
3. Create the folder and write `manifest.json` and `AGENTS.md`.
4. Set `kind` to `package` and `format_version` to the confirmed version.
5. Set `workspaces`, `personas`, and `projects` to empty lists unless the user already named units.
6. Run `skills/validate` on what this workflow produced. Report errors and warnings.
