# AGENTS.GrokWeb.md

Optional platform adapter. Standing rules live in root `AGENTS.md`. This file holds workspace-level tool and connector constraints only. It names no `participant_id`.

## Limits

- Work only as the roster `share_identity` for this participant.
- Do not write PASW files outside the storage root.

## Google Drive writes

This platform’s Google Drive connector accepts only inline content (`textContent` / `base64Content`), not local file paths. Tool-call payloads above about 5 KB truncate on the wire.

1. **Reuse existing folders.** Before creating a subfolder (for example `data/raw/`), list the parent and reuse the existing folder id. Do not create a duplicate folder with the same name.
2. **Existing Drive files.** When staging or copying a file that already exists in Drive (for example copying an input export from `inputs/` into `data/raw/`), use server-side `copy_file`. Do not re-upload inline text.
3. **Small generated files (<5 KB).** Upload with `create_file` / `update_file_content`.
4. **Larger generated files (>5 KB).** Do not attempt inline upload or shell substitution (`$(cat ...)`). Do not continue to downstream verification or analysis until the file is on Drive. Pause and ask the user to upload it:
   - One concise sentence on the limit (for example: "My Google Drive connection can only write small files directly, so I need you to upload this file.").
   - Give both (a) a download link or chat attachment for the generated file and (b) the exact Google Drive URL of the destination subfolder (`https://drive.google.com/drive/folders/<subfolder_id>`), not only the workspace root.
   - Wait for the user to confirm the upload, then read the file fresh from Drive and run any required persistence check before downstream playbooks or reporting completion.
