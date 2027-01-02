# Validation contract

This contract is the single source for the rules that `skills/validate` encodes. The scripts follow this file.

## Unit types

| Kind | How it is recognised |
| --- | --- |
| package | folder name ends in `.pac`, and `manifest.json` `kind` is `package` |
| persona | folder name ends in `.pabs`, and `manifest.json` `kind` is `persona` |
| workspace | folder name ends in `.pasw` |
| project | folder under `Projects/` with `manifest.json` `kind` `project` |
| container | a folder whose children are units |

A README does not make a folder a workspace. The stem before `.pac`, `.pasw`, or `.pabs` is free.

A PAC package, a PASW workspace, and a PABS persona are distinct.

## Required files and folders

- Package: `manifest.json` and `AGENTS.md`.
- Workspace: `README.md` and `Archive/` at the workspace root. A workspace has no `manifest.json`.
- Persona: `manifest.json`, `AGENTS.md`, `SOUL.md`, `IDENTITY.md`, and the six layer folders `workflows/`, `skills/`, `overlays/`, `playbooks/`, `contracts/`, and `assets/`.
- Project: `manifest.json` and `AGENTS.md`.

An empty persona layer folder holds a `README.md`.

## Manifests

Every manifest must parse as a JSON object.

- `kind` matches the unit type.
- `format_version` is `0.0-draft`.
- `name` is a non-empty string. A persona `name` is lowercase.
- A persona and a project have a non-empty `description`.

A package lists `workspaces`, `personas`, and `projects`. Each entry has `name` and `location`.

A persona lists the six layers. Each entry has `name` and `location`, and may have `description`. `README.md` is not listed as an item.

A persona `lineage` key is required. Its value is `null` (an original persona) or `{name, location}` of the single parent. A clone is a full copy; `lineage` records where it came from.

Optional persona fields `version`, `license`, `compatibility`, and `inputs` are allowed.

## Layer lists and locations

Each persona layer list matches the disk:

- `workflows/`, `overlays/`, and `contracts/`: Markdown files, excluding `README.md`.
- `skills/`, `playbooks/`, and `assets/`: child folders, excluding nothing named `README.md` because that is a file.

Every relative `location` must exist. A `location` that is an `http` or `https` URL is not checked on disk.

If a project names a `roster`, that relative path must exist.

## Archive

`Archive/` exists at the workspace root. It must not exist anywhere else, including inside a package, persona, or project.

## Plain files

Text files such as Markdown, CSV, and JSON are plain files. Google-native shortcut files (`.gdoc`, `.gsheet`, `.gslides`, `.gdraw`) are errors when they stand in for those text files. Google-native files that are project content are otherwise outside this check. Office files such as `.docx` and `.xlsx` are not errors.

## Width

In Markdown, lines inside fenced code blocks, and tree lines, should be about 50 characters wide. A longer line is a warning only.

## Result

Validation fails when there is any error. Warnings do not fail the run.
