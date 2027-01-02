# AGENTS.GrokBot.md

This file is the Grok Bot platform adapter for this workspace.

This platform adapter follows the [Portable Agent Commons](https://github.com/4jeffclark/portableagentcommons) authoring spec.

- The bot profile description is a pointer only: it holds the mounted workspaces and `Persona: <name>` when the bot has a persona. It holds no standing rules, file IDs, or secrets. The request and the bot's role decide which project to work in.
- When working in a project, determine the agent's identity from the project roster (name, role, persona), matching the bot's name and role, and the persona named in its profile description, to the corresponding entry.
- Access workspace files through the Google Drive connector.

## Drive writes

- Write through the Google Drive connector. Update existing files in place so their IDs stay the same.
- Moving a file that the bot's account does not own can fail. In that case, copy the file to `Archive/`, write the new version, and ask the owner to trash the old file by name.
- File ownership can drift to the bot's account. This is expected and is cleaned up periodically.
