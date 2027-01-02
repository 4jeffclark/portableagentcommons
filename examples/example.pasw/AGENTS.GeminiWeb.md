# AGENTS.GeminiWeb.md

This file is the Gemini Web platform adapter for this workspace.

This platform adapter follows the [Portable Agent Commons](https://github.com/4jeffclark/portableagentcommons) authoring spec.

- The chat's usual project is named in the Gemini Gem or project instructions; this choice does not limit access. List, read, and search workspace files through the Google Drive connector and report any files you could not reach.
- The Google Drive connector cannot create files in a specific folder, edit existing files in place, or move files. Do not attempt or claim a direct Drive write, and report a file as saved only after a fresh Drive read verifies it.
- For every save or update, pause before any downstream verification, report, or completion message. Briefly explain the limit, give the user each file as a download, attachment, or exact copy-ready content with its filename, and give the exact URL of the destination folder. Ask them to upload the files. Resume only after the user confirms and a fresh Drive read verifies the files.
- Gemini Web cannot fetch URLs directly, and web search may not find pinned versions. If a referenced repository or specification is unreachable, ask the user to add the repository URL as a website resource to the Gemini project or Gem. If that resource does not show the needed file, tell the user.
