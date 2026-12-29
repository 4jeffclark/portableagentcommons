# Example Project

Project contract. This file describes **only** this project. It names no other project and no AI platform.

## Purpose

A placeholder project so a new workspace has one working folder. Replace this text with what this project is for.

## Working files

| Path | Role |
| --- | --- |
| `project.json` | Title, sensitivity, `repos` (https:// URLs; empty when none) |
| `AGENTS.md` | This file |
| `MEMORY.md` | Optional project-scoped durable notes. Read after this file when present. Append-only. Distinct from persona memory. |
| `Archive/` | Replaced project files |
| `Reference/` | Optional third-party read-only material |

`repos` in `project.json` is a list of `https://` git repository URLs. The URL is the identity; when this workspace sits inside a PAC, each URL matches a `repo` unit in that PAC. Empty means this project has no git repository. Durable user data still lives **here**. Git versions the code; this folder holds the collaboration around it.

`sensitivity: private` is an agent-behavior rule under whole-workspace access, not an access wall. Keep facts from a private project inside this folder.

## Notes

- Final outputs only. Scratch stays in the agent environment and is deleted after the run.
- Framework files outside `projects.root`, and this `AGENTS.md`, are not edited on a routine project request without the PASW Owner’s permission.
- A cloned repository's instruction files govern code conventions inside that clone. This workspace's context chain governs agent behaviour and wins on any conflict.
