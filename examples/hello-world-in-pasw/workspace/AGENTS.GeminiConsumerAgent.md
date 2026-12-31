# AGENTS.GeminiConsumerAgent.md

Optional platform adapter for the consumer **Gemini Consumer Agent** tab (`geminiconsumeragent`). Standing rules live in root `AGENTS.md`. This file holds workspace-level tool and connector constraints only. It names no `participant_id`. This file is not the adapter for Google Workspace or other business Gemini products.

## Limits

- Work only as the roster `share_identity` for this participant.
- Do not write PASW files outside the storage root.
- **Task-scoped sovereignty (feathered threads):** Because Gemini Consumer Agent runs in a single continuous thread, keep reads and writes for this PAC/PASW task strictly inside the mounted PAC and this PASW root. Do not pull unrelated personal Drive, Gmail, or Calendar data into PASW files, and do not interrupt unrelated ongoing tasks in the thread.
- **Zero native-memory bleed:** Never copy persona files into the PASW. Never modify a `ro` PAC. Do not write temporary PAC task state or persona preferences into native Gemini memory unless the user explicitly asks to save a preference there.

## Google Drive writes

Do not apply `AGENTS.GeminiWeb.md`'s read-only assumption here. Gemini Consumer Agent **can** write files directly into a target Google Drive folder with zero manual upload. Attempt your native Google Drive write/create tool when asked to save a file inside this writable PASW folder.

1. **Attempt the native Drive write.** Create or update the file in the exact destination folder. Do not ask the user to upload unless the write tool is unavailable or the user required a raw MIME type this platform cannot keep.
2. **Verify every write.** After each create or update, perform a fresh Drive metadata and content read of the written file. Do not claim the file was saved until that read succeeds. Report the actual MIME type in any audit or handoff report.
3. **Google Doc auto-conversion MIME quirk.** Google Drive may auto-convert uploaded `.md` content into a native Google Doc (`application/vnd.google-apps.document`) while preserving the `.md` filename. Treat this as known platform behavior. Do not fail the write, and do not duplicate the file, unless the user explicitly required strict raw `text/markdown`. In that case use the user-assisted upload fallback below.
4. **Plain-text snippet export numbering.** Plain-text snippet exports may render numbered list items as `1.` even when full or Markdown export preserves `1., 2., 3.`. Prefer Markdown or full export when verifying list numbering.
5. **Honest fallback if direct folder write is unavailable.** If your Drive tool cannot create or write a file directly into the target Drive folder, never claim the file was saved. Instead:
   1. State plainly that you cannot write directly into that Drive folder.
   2. Provide the downloadable file (or exact copy-ready file content with the exact target filename) and the direct Google Drive URL to the exact destination folder (`https://drive.google.com/drive/folders/<subfolder_id>`).
   3. Pause and wait for the user to confirm the upload, then verify the file with a fresh Drive read before claiming completion.

## External repositories and standards

If a referenced repository or specification path is unreachable directly, state what failed and ask the user to import or attach the repository (or enable GitHub access). Never substitute past-chat or notebook summaries for live or pinned-snapshot reads.
