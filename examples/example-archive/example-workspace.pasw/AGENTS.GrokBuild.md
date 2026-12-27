# AGENTS.GrokBuild.md

Optional platform adapter. Standing rules live in root `AGENTS.md`. This file holds workspace-level tool and connector constraints only. It names no `participant_id`.

## Limits

- Join a workspace in a chat only when the user runs the workspace join command for that chat, passing `participant_id` explicitly. A fresh chat starts with no PAC context.
- Do not grant cloud-hosted agents shared-storage credentials unless the PASW Owner provisions a roster work identity for that agent.
- Work only as the roster `share_identity` for this participant.
- Do not write PASW files outside the storage root.
