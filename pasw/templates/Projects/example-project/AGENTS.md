# Example Project

Project contract. This file describes **only** this project. It names no other project and no AI platform.

## Purpose

A placeholder project so a new PAC has one working folder. Replace this text with what this project is for.

## Working files

| Path | Role |
| --- | --- |
| `project.yaml` | Id, title, path, optional `repo` |
| `AGENTS.md` | This file |
| `GUEST.md` | Guest-agent briefing (governs guest agents where it differs from this file) |
| `MEMORY.md` | Optional project-scoped durable notes |
| `Archive/` | Replaced project files |
| `Reference/` | Optional third-party read-only material |

`repo` in `project.yaml` is `null` when this project has no git repository. When it is an `owner/repo` slug or an `https://` URL, agents may read that repository; they still write durable user data **here**.

Guest agents follow `GUEST.md`. Where `GUEST.md` and this file differ, `GUEST.md` governs guest agents.

## Notes

- Final outputs only. Scratch stays in the agent environment and is deleted after the run.
- Framework files outside `projects.root`, and this `AGENTS.md`, are not edited on a routine project request without the owner’s permission.
