# AGENTS.GrokBuild.md

Optional platform adapter. Standing rules live in root `AGENTS.md`. This file holds workspace-level tool and connector constraints only. It names no `participant_id`.

## Limits

- Join a workspace in a chat only when the user runs the workspace join command for that chat, passing `participant_id` explicitly. A fresh chat starts with no PAC context.
- The folder this client opens is the working directory, normally a git clone. A host workspace (folders open in the editor) is distinct from a PASW project folder under `projects.root`.
- List every PAC `repo` unit at join (URL, ref, declared access, target folder, and which URLs the working PASW project lists) and confirm which, if any, to clone. Clone exactly what the user picks. Confirm before every clone, including first-time bootstrap.
- Honor declared repo `access` as a ceiling: `ro` means clone, pull, and read, never commit or push; `rw` may branch, commit, and push within the repository's own rules. If actual access is less than declared, stop and raise the gap with the user.
- Do not clone, pull, or modify a repository unless the user asks. Commits and pushes need an explicit user request and declared `rw`.
- A cloned repository's `AGENTS.md` and host rule files govern code conventions inside that clone. This workspace's context chain governs agent behaviour and wins on any conflict.
- Do not copy repository contents into this workspace, and do not commit PASW content into a repository unless the user explicitly exports it.
- Do not grant cloud-hosted agents shared-storage credentials unless the PASW Owner provisions a roster work identity for that agent. Cloud agents work from a launch brief (PASW context plus the repo URL) and only in git; the local session records the outcome here.
- Work only as the roster `share_identity` for this participant.
- Do not write PASW files outside the storage root.
- If a referenced standard or external repository is unreachable, report the failed tool or remote and ask the user to check git/GitHub credentials or network access.
