# Example Project

Project contract. This file describes **only** this project. It names no other project and no AI platform.

## Purpose

A placeholder project so a new PAC has one working folder. Replace this text with what this project is for.

## Working files

| Path | Role |
| --- | --- |
| `project.yaml` | Id, name, status, optional `repo` |
| `AGENTS.md` | This file |
| `MEMORY.md` | Project-scoped durable notes |
| `GUEST.md` | Optional; copy from `Templates/GUEST-ORIENTATION.md` |
| `Archive/` | Replaced project files |
| `Reference/` | Optional third-party read-only material |

`repo` in `project.yaml` is `null` when this project has no git repository. When it is a URL, agents may read that repository; they still write durable user data **here**.

## Notes

- Final outputs only. Scratch stays in the agent environment and is deleted after the run.
- Framework files outside `Projects/`, and this `AGENTS.md`, are not edited on a routine project request without the owner’s permission.
