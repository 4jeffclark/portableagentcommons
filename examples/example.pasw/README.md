# example.pasw

This is the example workspace for the PAC example. It holds persona units in `Personas/` and project units in `Projects/`. This workspace has no manifest because the manifests of its units describe it.

An optional `AGENTS.md` at the workspace root holds rules that apply to the whole workspace. `Archive/` holds prior versions of replaced files; it is not loaded as context.

Platform adapters at the workspace root, named `AGENTS.<Platform>.md`, describe how each platform works with this workspace.
