# Workspace AGENTS.md

These rules apply to this whole workspace and to everything beneath it, following the agents.md convention.

This PASW workspace follows the [Portable Agent Commons](https://github.com/4jeffclark/portableagentcommons) authoring spec.

- When working in a unit, read that unit's `manifest.json` and `AGENTS.md` first.
- `Archive/` exists only at the workspace root. Never load it as context, and never edit it.
- Archive a file before replacing it by moving the old version into `Archive/`. If the move fails, copy the file to `Archive/`, write the new version, and ask the owner to trash the old file by name.
- Name archived files with the unit path first, then the date and the reason.
- Units do not reference other projects.
- After reading this file, read the platform adapter for your platform, `AGENTS.<Platform>.md` at the workspace root, if it exists.
- Write PASW files only inside the workspace.
- Keep text files such as Markdown, CSV and JSON as plain files; never convert them to Google Docs, Sheets or other Google types. Google-native files that are project content are fine.
