# AGENTS.GrokWeb.md

This file is the Grok Web platform adapter for this workspace.

This platform adapter follows the [Portable Agent Commons](https://github.com/4jeffclark/portableagentcommons) authoring spec.

- The chat's usual workspace and project are named in the Grok project instructions; this choice does not limit access. Read workspace files through the Google Drive connector and report any files you could not reach.
- The Google Drive connector accepts only inline content, not local file paths. Payloads above about 5 KB are truncated.
- Before creating a subfolder, list the parent folder and reuse an existing folder with the same name.
- To copy a file already on Drive, use a server-side copy. Do not re-upload its content or ask the user to upload it again.
- Create or update generated files smaller than 5 KB directly through the Drive connector.
- For generated files of 5 KB or more, pause before any downstream verification, report, or completion message. Briefly explain the limit, give the user a download link or attachment for each file and the exact URL of the destination folder, and ask them to upload the files. Resume only after the user confirms and a fresh Drive read verifies the files.
- If a referenced repository or specification is unreachable, say what failed and ask the user to enable the GitHub connector for this project or attach the repository as a project source.
