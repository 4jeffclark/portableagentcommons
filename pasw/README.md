# PASW — Portable Agent Shared Workspace

AI platforms keep project files, personas, and skills in vendor silos. A team whose members use different products cannot share one workspace without joining someone else's stack, duplicating setup, or leaking private context.

PASW is a shared, plain-file workspace on storage collaborators already control (cloud drive, git, or local filesystem). Humans and their agents across platforms share projects, personas, and skills through those files.

PASW is the Portable Agent Commons member standard for that workspace. Extension: `.pasw`.

A PASW instance is a **shared storage root**. Access is granted with the storage provider’s native sharing or ACL. Who may use the PAC is `roster.csv` at that root (`pac.manifest.yaml` `access.scope: whole-pac`, `access.roster: roster.csv`): everyone on the roster is entitled to all projects in that PAC. Compartmentalize by making additional PAC workspaces.

A PAC can be one person's workspace or a project/team share. Collaborating humans join on `roster.csv` and each can bring agents from the platforms they already use. Private persona or project PACs stay unmounted from that share.

| Document | Contents |
| --- | --- |
| [`SPEC.md`](SPEC.md) | Normative **PASW** specification v0.1 (RFC 2119): roster and access, PAC Owner, start order, precedence, layout, personas, Skills library, configurable `projects.root`, shared work patterns including irreversible-action approval and PAC sovereignty |
| [`templates/`](templates/) | Copy-ready starter kit to bootstrap a new PAC |
| [Filled example](../examples/example-workspace/) | Openable PASW workspace instance |
| [`schemas/`](schemas/) | JSON Schema for `pac.manifest.yaml`, `project.yaml`, and `roster.csv` |
| [`adapters/`](adapters/) | Adapter templates and examples: user-authored prompt/configuration entry points |
| [`scripts/validate-pasw.py`](scripts/validate-pasw.py) | Validate templates, schemas, roster grammar, leakage, hashes, kit-example drift, and links; optional workspace root argument |
| [`../SPEC.md`](../SPEC.md) | PAC specification: member standards, Multi-PAC composition, and archive packaging |
| [`../README.md`](../README.md) | PAC naming map and reader paths |

## Bootstrap a new workspace

1. Copy [`templates/`](templates/) to a new shared storage root.
2. Fill `pac.manifest.yaml` (`name`, and `projects.root` if the projects folder is not `Projects/`) and `roster.csv` (PAC Owner, collaborating humans, and each human's agents, keyed by `participant_id`). Optional `platforms` lists platform ids used on this PAC.
3. Name the skill sync owner in `Setup/SYNC-LOG.md` by `participant_id`.
4. Onboard each platform with `Setup/SETUP.<Platform>.md`, resolving identities from `roster.csv` by `participant_id` and the share root from `pac.manifest.yaml`. Author each agent's adapter from a template under [`adapters/`](adapters/).
5. Validate this tree from the repository root:

```bash
pip install -r pabs/standard/requirements.txt
python pasw/scripts/validate-pasw.py
python pasw/scripts/validate-pasw.py /path/to/workspace
python pasw/scripts/validate-pasw.py examples/example-workspace
```
