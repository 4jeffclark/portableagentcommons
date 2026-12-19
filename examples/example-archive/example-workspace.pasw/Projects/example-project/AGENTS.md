# Example Project

Project contract. This file describes **only** this project. It names no other project and no AI platform.

## Purpose

A placeholder project so a new PAC has one working folder. Replace this text with what this project is for.

## Working files

| Path | Role |
| --- | --- |
| `project.yaml` | Id, title, path, optional `repo` |
| `AGENTS.md` | This file |
| `MEMORY.md` | Optional project-scoped durable notes. Read after this file when present. Append-only. Distinct from persona memory. |
| `Archive/` | Replaced project files |
| `Reference/` | Optional third-party read-only material |

`repo` in `project.yaml` is `null` when this project has no git repository. When it is an `owner/repo` slug or an `https://` URL, agents may read that repository; they still write durable user data **here**.

## Notes

- Final outputs only. Scratch stays in the agent environment and is deleted after the run.
- Framework files outside `projects.root`, and this `AGENTS.md`, are not edited on a routine project request without the owner’s permission.
- If `project.yaml` `sensitivity` is `private`, keep facts from this project inside this folder.
