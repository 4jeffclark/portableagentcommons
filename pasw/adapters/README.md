# PASW adapters (templates and examples)

Adapters are **user-authored prompt or configuration entry points**. They name this participant and the PACs to mount for a session. They are not runtime code.

Files in this directory are **templates and examples**. Copy one and rewrite it for the PACs you actually mount. Real adapters are written by users; this repository does not ship canonical adapters.

The session adapter is [`../../SPEC.md#session-adapter`](../../SPEC.md#session-adapter). The instance's own root `AGENTS.md` tells the agent to read its specification first ([`../../SPEC.md#specification-orientation`](../../SPEC.md#specification-orientation)), so an adapter need not repeat that instruction. The PASW workspace contract is [`../SPEC.md`](../SPEC.md).

The product pointer field states `participant_id` so the agent can verify its own `roster.csv` row per [`../SPEC.md`](../SPEC.md) §3.2. Include `Persona: <line>` only when that participant has a persona. Instance state is then `Personas/<line>/<participant_id>/`. Identities resolve from `roster.csv` by `participant_id` (`platform` is not a unique lookup key). The share root is the folder that contains `pasw.manifest.json`. The projects folder is read from `pasw.manifest.json` `projects.root` (default `Projects/`). That folder may be empty.

`AGENTS.<Platform>.md` is optional. Rules for that file are in [`../SPEC.md`](../SPEC.md) §14.

## Platform adapters

Read a **platform adapter** example to connect a client to a PASW workspace, or to author that product’s workspace files. Each file is self-contained for operators joining an existing share; skip **Workspace files to create** unless you are bootstrapping a new workspace.

| File | Product | Pointer | `participant_id` shape |
| --- | --- | --- | --- |
| [`grokbot.md`](grokbot.md) | Grok Bot | Bot profile description | `<owner>.grokbot` or `<owner>.grokbot.<instance>` |
| [`grokbuild.md`](grokbuild.md) | Grok Build (code host: attach, bootstrap, cloud handoff) | `/join-pac <pac-location> <participant_id> [project]` | `<owner>.grokbuild` |
| [`grokweb.md`](grokweb.md) | Grok web | Project Instructions | `<owner>.grokweb` |
| [`geminiweb.md`](geminiweb.md) | Gemini web | Gem / Project Instructions | `<owner>.geminiweb` |
| [`geminiconsumeragent.md`](geminiconsumeragent.md) | Gemini Consumer Agent | Agent-tab paste prompt | `<owner>.geminiconsumeragent` |

## Storage bindings

Read a **storage binding** example when the workspace root lives on that provider. Storage is independent of which client you connect: sharing, work identity, and provider-specific trash or OAuth notes live here.

| File | Binding |
| --- | --- |
| [`google-drive.md`](google-drive.md) | Shared-folder storage on Google Drive |

Start from [`../templates/`](../templates/) so accounts are never hardcoded.
