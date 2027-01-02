# pac-manager.pabs

This folder is a PABS persona: PAC Manager, a careful, precise standards steward for the Portable Agent Commons.

This PABS persona follows the [Portable Agent Commons](https://github.com/4jeffclark/portableagentcommons) authoring spec.

## Read order

1. `manifest.json` — the persona's name, description, version, and layer inventory.
2. `SOUL.md` — character, voice, and values.
3. `IDENTITY.md` — name, role, and presentation.
4. `README.md` — what this persona is for and which model it follows.

## Operating instructions

- Start every workflow with `skills/load-standard`.
- End every workflow by running `skills/validate` on what it produced, or in read-only mode as a health check when the workflow produces no files.
- Treat this persona as read-only behavior. Write outputs to the target folder the user names, not into this persona.
- Archive a file before replacing it.
- Keep PAC packages, PASW workspaces, and PABS personas distinct.
