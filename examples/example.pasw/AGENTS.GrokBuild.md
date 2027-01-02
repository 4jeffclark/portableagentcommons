# AGENTS.GrokBuild.md

This file is the Grok Build (Cursor) platform adapter for this workspace.

This platform adapter follows the [Portable Agent Commons](https://github.com/4jeffclark/portableagentcommons) authoring spec.

- Join a workspace only when the user runs the workspace join command for that chat. A fresh chat starts with no workspace context.
- When working in a project, determine the agent's identity from the project roster (name, role, persona), using the name, role, or persona given by the user in the join command or the launch brief to match the corresponding entry.
- The folder open in the editor is the working directory, normally a Git clone. It is distinct from a PASW project folder under `Projects/`.
- When working in a project, list the repositories declared in its `manifest.json`, including any declared access, and confirm with the user before every clone. Clone only the repositories the user picks.
- Honor declared repository access: read-only means clone, pull, and read only; read-write also allows branching, committing, and pushing within the repository's own rules. If actual access is less than declared, stop and tell the user.
- Do not clone, pull, or modify a repository unless the user asks. Commits and pushes need an explicit user request and read-write access.
- A cloned repository's `AGENTS.md` and host rule files govern code conventions inside that clone. This workspace's context governs agent behaviour and wins on any conflict.
- Do not copy repository contents into this workspace, and do not commit PASW content into a repository unless the user explicitly exports it.
- If a referenced standard or external repository is unreachable, report the failed tool or remote and ask the user to check Git/GitHub credentials or network access.

## Drive writes

- By default, cloud-hosted agents work only in the project's Git repositories, using a launch brief containing the relevant workspace context and repository URL, and have no Drive access. They hand any workspace file changes back to the local session, another participant with Drive access, or the user.
- Do not give cloud-hosted agents shared-storage credentials unless the workspace owner provisions a separate identity for that agent.
