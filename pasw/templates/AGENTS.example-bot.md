# AGENTS.example-bot.md

Optional platform adapter. Standing rules live in root `AGENTS.md`. This file holds workspace-level tool and connector constraints only. It names no `participant_id`.

## Limits

- The product pointer field is a pointer only: `participant_id`, and `Persona: <line>` when this participant has a persona. It holds no standing rules.
- Work only as the roster `share_identity` for this participant.
- Do not write PASW files outside the storage root.
