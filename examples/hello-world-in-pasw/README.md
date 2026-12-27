# Hello World inside a PASW project

End-to-end: file the Hello World pack in a workspace `Skills/` library, bind a project folder as `{userDatastore}`, run the playbook, and write the report under that project. The same layout works for a personal workspace or a project/team workspace whose `roster.csv` lists several humans and the agents they bring. A PAC may instead compose the pack as a sibling read-only PABS unit (see [`../example-archive/`](../example-archive/)).

This walkthrough uses the filled workspace copy in [`workspace/`](workspace/). The published pack source is [`../hello-world/`](../hello-world/).

## Two pack homes

| Home | Role |
| --- | --- |
| [`../hello-world/`](../hello-world/) | Distribution copy. Authors ship `README.md` plus `hello-world.pabs/`. |
| [`workspace/Skills/hello-world.pabs/`](workspace/Skills/hello-world.pabs/) | Read-only execution copy on this workspace. This copy is authoritative during the PASW run. |

Record the inbound pack in `workspace/Setup/SYNC-LOG.md` (source, version, hash). Only the designated skill sync owner writes that log.

## Bindings

| PABS | PASW path in this example |
| --- | --- |
| `{userDatastore}` | `workspace/Projects/example-project/` |
| `{agentWorkspace}` | Agent-local scratch; not on the share; delete after the run |
| Pack instance | `workspace/Skills/hello-world.pabs/` |

Project `project.json` `repo` is `null`. Durable user data still lives in the project folder.

## Run

1. Join the workspace: rescan `workspace/pasw.manifest.json`, read `workspace/roster.csv`, follow `workspace/AGENTS.md`.
2. Read `workspace/Projects/example-project/AGENTS.md`, then `MEMORY.md` if present.
3. Refresh is optional for this local example. For a published run, follow [`../../pabs/standard/pabs-execution.md`](../../pabs/standard/pabs-execution.md).
4. Bind `{userDatastore}` to `workspace/Projects/example-project/`.
5. Run playbook `hello-world` from `workspace/Skills/hello-world.pabs/`.
6. Write the report under `workspace/Projects/example-project/reports/<YYYYMMDD-HHMMSS>-HelloWorld/Report.md`.

Skill smoke (greeting text only; report assembly is agent responsibility):

```bash
python examples/hello-world-in-pasw/workspace/Skills/hello-world.pabs/layer1-skills/compose-greeting/scripts/run.py \
  --recipient Alice \
  --workspace "$TMPDIR/hello-ws" \
  --datastore examples/hello-world-in-pasw/workspace/Projects/example-project
```

A sample report layout is in [`workspace/Projects/example-project/reports/20260101-000000-HelloWorld/Report.md`](workspace/Projects/example-project/reports/20260101-000000-HelloWorld/Report.md).

## Validate

```bash
python pasw/scripts/validate-pasw.py examples/hello-world-in-pasw/workspace
python pabs/standard/validate-manifests.py \
  examples/hello-world-in-pasw/workspace/Skills/hello-world.pabs/pack.pabs.json \
  examples/hello-world-in-pasw/workspace/Skills/hello-world.pabs/layer3-playbooks/hello-world/hello-world.pabs.json
```
