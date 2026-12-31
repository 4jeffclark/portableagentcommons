# AGENTS.GrokWeb.md

Optional platform adapter. Standing rules live in root `AGENTS.md`. This file holds workspace-level tool and connector constraints only. It names no `participant_id`.

## Limits

- Work only as the roster `share_identity` for this participant.
- Do not write PASW files outside the storage root.

## Google Drive writes

This platform’s Google Drive connector accepts only inline content (`textContent` / `base64Content`), not local file paths. Tool-call payloads above about 5 KB truncate on the wire.

1. **Reuse existing folders.** Before creating a subfolder (for example `data/raw/`), list the parent and reuse the existing folder id. Do not create a duplicate folder with the same name.
2. **Existing Drive files.** If a file is already stored in Drive, stage or copy it with server-side `copy_file`. Never ask the user to re-upload it, even if you also read it locally or from a chat attachment. Do not re-upload inline text.
3. **Small generated files (<5 KB).** Upload with `create_file` / `update_file_content`.
4. **Larger generated files (>5 KB).** Do not attempt inline upload or shell substitution (`$(cat ...)`). Do not continue to downstream verification or analysis until the file is on Drive. Pause the workflow and **stop** before writing any final report or sending any completion or audit closeout, even if the user's prompt also asked for a report or audit summary. Ask the user to upload the file:
   - One concise sentence on the limit (for example: "My Google Drive connection can only write small files directly, so I need you to upload this file.").
   - Tell the user the run is paused, waiting for them to upload the file(s) and reply once done.
   - Give both (a) a download link or chat attachment for each generated file and (b) the exact Google Drive URL of the destination subfolder (`https://drive.google.com/drive/folders/<subfolder_id>`), not only the workspace root.
   - Resume verification, final-report generation, and any audit handoff only after the user confirms the upload and a fresh Drive read verifies the file.

## External repositories and standards

*(Provisional — untested with the GitHub connector disabled.)* If a referenced repository or specification path is unreachable, state what failed and ask the user to enable the GitHub connector for this project or attach the repository as a project source.
