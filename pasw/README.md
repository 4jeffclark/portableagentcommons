# PASW — Portable Agent Shared Workspace

AI platforms keep project files, personas, and skills in vendor silos. A team whose members use different products cannot share one workspace without joining someone else's stack, duplicating setup, or leaking private context.

PASW is a shared, plain-file workspace on storage collaborators already control (cloud drive, git, or local filesystem). Humans and their agents across platforms share projects, personas, and skills through those files.

PASW is the Portable Agent Commons member standard for that workspace. Extension: `.pasw`.

A PASW instance is a **shared storage root**. Access is granted with the storage provider’s native sharing or ACL. Who may use the workspace is `roster.csv` at that root (`pasw.manifest.json` `access.scope: whole-workspace`, `access.roster: roster.csv`): everyone on the roster is entitled to all projects in that workspace. Compartmentalize by making additional PASW workspaces.

A workspace can be one person's or a project/team share. Collaborating humans join on `roster.csv` and each can bring agents from the platforms they already use. Private persona or project PACs stay unmounted from that share. A workspace may exist only to host live persona lines and their participants' instance state: an empty `projects.root` (default `Projects/`) is valid.

A PASW may travel as a literal snapshot inside a PAC (`source: "inline"`) or be joined as an already-live share (`source: "uri"`). Delivery form and `ro`/`rw` access are independent. Normative table: [`SPEC.md` §1.1](SPEC.md#11-transmission-and-joining-via-a-pac).

| Document | Contents |
| --- | --- |
| [`SPEC.md`](SPEC.md) | Normative **PASW** specification v0.2 (RFC 2119): roster and access, PASW Owner, start order, precedence, layout, personas, Skills library, configurable `projects.root` (empty is valid), transmission and joining via a PAC, shared work patterns including irreversible-action approval and PAC sovereignty |
| [`templates/`](templates/) | Copy-ready starter kit to bootstrap a new workspace |
| [Filled example](../examples/example-workspace/) | Openable PASW workspace instance |
| [`schemas/`](schemas/) | JSON Schema for `pasw.manifest.json`, `project.json`, and `roster.csv` |
| [`adapters/`](adapters/) | Adapter templates and examples: user-authored prompt/configuration entry points |
| [`scripts/validate-pasw.py`](scripts/validate-pasw.py) | Validate templates, schemas, roster grammar, leakage, hashes, kit-example drift, and links; optional workspace root argument |
| [`../SPEC.md`](../SPEC.md) | PAC specification: architecture, session rules, and named artifacts |
| [`../README.md`](../README.md) | PAC naming map and reader paths |

## Bootstrap a new workspace

1. Copy [`templates/`](templates/) to a new shared storage root.
2. Fill `pasw.manifest.json` (`name`, and `projects.root` if the projects folder is not `Projects/`) and `roster.csv` (PASW Owner, collaborating humans, and each human's agents, keyed by `participant_id`). Optional `platforms` lists platform ids used on this workspace.
3. Name the skill sync owner in `Setup/SYNC-LOG.md` by `participant_id`.
4. Onboard each platform with `Setup/SETUP.<Platform>.md`, resolving identities from `roster.csv` by `participant_id` and the share root from `pasw.manifest.json`. Author each agent's adapter from a template under [`adapters/`](adapters/).
5. Validate this tree from the repository root:

```bash
pip install -r pabs/standard/requirements.txt
python pasw/scripts/validate-pasw.py
python pasw/scripts/validate-pasw.py /path/to/workspace
python pasw/scripts/validate-pasw.py examples/example-workspace
```
