# Google Drive storage binding (example)

This file is a template/example of a user-authored storage binding for connecting a PASW workspace to **Google Drive**. Real bindings are written by users. The PASW contract is [`../SPEC.md`](../SPEC.md).

*Using Drive as the share?* Follow the shared-folder model below. *Connecting a client?* Use a [platform adapter](README.md); return here for Drive sharing, trash, and OAuth notes.

## Shared-folder model

- The workspace is a **Google Drive folder** (for example `acme-projects.pasw`). That display name is a folder, not a PAC archive file. The storage root is the folder that contains `pasw.manifest.json`.
- Access is **sharing that folder** with each participant’s `share_identity` from `roster.csv`.
- Agents work **as that work identity**. The share is the only work tree; agents must not write PASW files to the work account’s own Drive root.
- Exact Drive roles (viewer / commenter / editor / manager) are owner-chosen ACLs. Do not copy live account identifiers into a public repository.

## Owner-only trash

Trashing a file owned by the roster owner is refused for a work account regardless of OAuth scope. That is Google Drive’s owner-only rule. When a connector refuses trash, report the exact error and ask the PASW Owner to trash the file by exact name and path, per root archive-before-replace (try move first; if refused, copy to `Archive/`, write the replacement, leave the duplicate open until the owner trashes it).

Related: some Drive plugins can create and copy in a shared folder but refuse to trash shared files because they cannot prompt the user to approve trash. Treat that as the same fallback, not as a new PAC rule.

## Troubleshooting: OAuth scope downgrade (vendor note)

This section is a **vendor troubleshooting note**, not a PASW spec rule.

Some products that share **one** Google OAuth grant can overwrite that grant with the narrower `drive.file` (and often `drive.readonly`) scope when a desktop client signs in to Drive.

**Symptoms:**

- In-place edits, moves, or renames of preexisting owner files return `403 appNotAuthorizedToFile`.
- A Drive MCP or connector that previously advertised a large tool set drops to a much smaller set (for example, `docs_`, `sheets_`, and `slides_` tools disappear).
- Under `drive.file`, writes may cover only files this app created.

**Recovery (typical):** reconnect Google Drive from a client that requests full Drive access, using a forced re-auth (`force_reauth: true` or the product’s equivalent). Afterwards, avoid re-authorizing Drive from the client that installed the narrower scope.

Until recovered, use the root archive-before-replace fallback: try the move first; if it fails, copy to `Archive/`, write the new version, and ask the PASW Owner to trash the old file by name.

Do not treat the downgrade as a permanent PASW limit.
