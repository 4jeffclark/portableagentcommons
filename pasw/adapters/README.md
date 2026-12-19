# PASW adapters (informative)

Files in this directory are **informative** platform and storage bindings. They are not part of the normative core spec ([`../SPEC.md`](../SPEC.md)).

A platform adapter names `participant_id` and `participant_name` and the PAC root, then defers to root `AGENTS.md`. It names a persona only when that participant has one. Identities **MUST** be resolved from `roster.csv` by `participant_id` (`platform` is not a unique lookup key). The share root **MUST** be read from `pac.manifest.yaml` `root.folderName`. The projects folder **MUST** be read from `pac.manifest.yaml` `projects.root` (default `Projects/`).

The product pointer field **MUST** state `participant_id` alongside `participant_name` so the agent can verify its own `roster.csv` row per [`../SPEC.md`](../SPEC.md) §3.1. Include `Persona:` only when that participant has a persona.

## Platform adapters

Read a **platform adapter** to connect a client to a PASW workspace, or to author that product’s workspace files. Each file is self-contained for operators joining an existing share; skip **Workspace files to create** unless you are bootstrapping a new workspace.

| File | Product | Pointer | `participant_id` shape |
| --- | --- | --- | --- |
| [`grokbot.md`](grokbot.md) | Grok Bot | Bot profile description | `<owner>.grokbot` or `<owner>.grokbot.<instance>` |
| [`grokbuild.md`](grokbuild.md) | Grok Build (formerly Cursor) | `/join-pac` command | `<owner>.grokbuild` |
| [`grokweb.md`](grokweb.md) | Grok web | Project Instructions | `<owner>.grokweb` |

## Storage bindings

Read a **storage binding** when the PAC root lives on that provider. Storage is independent of which client you connect: sharing, work identity, and provider-specific trash or OAuth notes live here.

| File | Binding |
| --- | --- |
| [`google-drive.md`](google-drive.md) | Shared-folder storage on Google Drive |

Start from [`../templates/`](../templates/) so accounts are never hardcoded.
