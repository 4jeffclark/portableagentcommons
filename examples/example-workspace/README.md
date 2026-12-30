# Example PASW workspace

Filled Portable Agent Shared Workspace instance. This tree is a copy of [`../../pasw/templates/`](../../pasw/templates/) with placeholder identities already filled (`owner-example`, `owner-example.example-bot`, `owner-example.grokbuild`). A project/team workspace adds collaborating humans and their agents to `roster.csv`; see the illustrative roster in [`../../pasw/SPEC.md`](../../pasw/SPEC.md).

Storage-root display name: `example-workspace.pasw`. That name is a folder, not a PAC archive file. Workspace `name` is in `pasw.manifest.json`.

## Start here

1. Rescan this folder from `pasw.manifest.json`.
2. Read `roster.csv` and look up the participant by `participant_id`.
3. Follow root `AGENTS.md`.

A participant is either on `roster.csv` or not a member of this workspace. This example includes `Projects/example-project/`; an empty `Projects/` folder is also a valid PASW (a workspace that hosts only persona lines and instance state).

## Validate

From the repository root:

```bash
python pasw/scripts/validate-pasw.py examples/example-workspace
```

Related examples:

- Run Hello World in this workspace: [`../hello-world-in-pasw/README.md`](../hello-world-in-pasw/README.md)
- Packed archive form: [`../example-archive/`](../example-archive/)
