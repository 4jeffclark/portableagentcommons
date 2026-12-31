# AGENTS.GeminiWeb.md

Optional platform adapter. Standing rules live in root `AGENTS.md`. This file holds workspace-level tool and connector constraints only. It names no `participant_id`.

## Limits

- Work only as the roster `share_identity` for this participant.
- Do not write PASW files outside the storage root.

## Google Drive writes

Consumer Gemini Web (`gemini.google.com`) can read and search Google Drive through its Workspace extension. Its Drive connector is **read-only for direct folder writes**: it cannot create files in a specific Drive folder, edit existing Drive files in place, or move files. There is no `drive:create_file` (or equivalent folder-write) tool.

1. **Never attempt or claim a Drive write.** Do not call, invent, or report success of `drive:create_file` or any other folder-write tool. Do not tell the user a file has been saved to Drive unless a fresh Drive read has verified it.
2. **Reads and search are allowed.** List, read, and search files inside the storage root as usual.
3. **User-assisted upload for any save or update.** Whenever a task requires saving or updating a file in a writable PASW Drive folder, do not continue to downstream verification or analysis until the file is on Drive. Pause the workflow and **stop** before writing any final report or sending any completion or audit closeout, even if the user's prompt also asked for a report or audit summary. Ask the user to upload the file:
   - One concise sentence on the limit (for example: "Gemini Web cannot write files into that Drive folder directly, so I need you to upload this file.").
   - Tell the user the run is paused, waiting for them to upload the file(s) and reply once done.
   - Give both (a) a download link, chat attachment, or exact copy-ready file content with the exact target filename for each generated file and (b) the exact Google Drive URL of the destination subfolder (`https://drive.google.com/drive/folders/<subfolder_id>`), not only the workspace root.
   - Resume verification, final-report generation, and any audit handoff only after the user confirms the upload and a fresh Drive read verifies the file.

## External repositories and standards

Gemini Web has no URL fetch tool and web search may not index pinned tags. If a referenced repository or specification is unreachable, ask the user to add a **website** resource to the Gemini project or Gem using the repository URL. For the standards repository, use the pinned revision named in this workspace's orientation, `https://github.com/<owner>/<repo>/tree/<tag>`. Then learn the specification from that resource, starting with the specification path named in the orientation. GitHub Import code (**Add files → Import code**) is an untested alternative.
