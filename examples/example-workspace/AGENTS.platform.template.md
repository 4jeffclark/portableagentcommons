# `AGENTS.<Platform>.md`

Optional platform adapter. Copy to `AGENTS.<Platform>.md` at the storage root only when this product has workspace-level tool or connector constraints. Replace `<Platform>` with the product name (no spaces).

This file holds **limits only**. Standing rules live in root `AGENTS.md`. Do not put `participant_id`, `participant_name`, or duplicated standing rules here.

Identity belongs in the product pointer field: `participant_id`, and `Persona: <line>` only when this participant has a persona. Instance state is then `Personas/<line>/<participant_id>/`.

## Limits

- Work only as the roster `share_identity` for this participant.
- Do not write PASW files outside the storage root.
- Add workspace-level tool or connector constraints for this platform here. If there are none, omit this file.
