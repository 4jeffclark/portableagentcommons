# Guest orientation

This briefing is for **guest agents** invited to this project folder. Where this file and the project’s `AGENTS.md` differ, **this file governs guest agents**.

## Visibility

The guest agent sees only this project folder (marked ★). Other PAC folders are out of scope.

```text
<share root>/
└── ★ Projects/
    └── ★ example-project/
        ├── project.yaml
        ├── AGENTS.md
        ├── GUEST.md          ← this file
        ├── Archive/
        └── Reference/        (optional)
```

## This project

- **Name:** Example Project
- **Owner:** the `roster.csv` Human owner row
- **Repo:** (from `project.yaml` `repo`, or none)

## Guest Rules

1. **Archive before replacing.** Before replacing a live file, archive it as `Archive/<Basename>_<YYYY-MM-DD>_<note>.<ext>`. Keep one live version. Do not delete files.
2. **File new work** in the subfolder that fits its purpose, named `<Topic>_<YYYY-MM-DD>.<ext>`.
3. **Attest.** End substantive outputs with: `ran by <agent> for <principal> on project Example Project (<date>, <platform>)`.
4. **GUEST.md wins.** Where this file and the project’s `AGENTS.md` differ, this file governs guest agents.
