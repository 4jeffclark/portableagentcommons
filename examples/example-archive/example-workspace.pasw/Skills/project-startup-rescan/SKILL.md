---
name: project-startup-rescan
description: "Load the shared workspace context chain at the start of a session or before file work. Use on cold start, after a long gap, or when unsure which rules apply."
license: Apache-2.0
metadata:
  portability: core
  platforms: example-bot, grokbuild
  scope: global
  version: "1.3"
---

# Project startup rescan

Load `references/platform-<your platform>.md` if present.

## Order

1. Rescan the storage root (fresh listing, starting from `pasw.manifest.json`; no remembered file ids).
2. Read `AGENTS.md` at the root and follow its "How agents should start" order exactly. This skill does not restate that order or precedence.

## Then

- Apply the root file's precedence rule.
- Report working mode (`full`, `local-only`, or `degraded`), what you read in order (`live` vs `pinned-snapshot`), anything missing or duplicated, and how to fix any unreachable reference.
- If a file is missing or duplicated, stop file work and tell the owner.
- Not missing: absent daily notes, an empty `memory/` folder, persona instance `MEMORY.md` skipped in group rooms (not project `MEMORY.md`).
- Duplicate: two live files with the same name in the same folder; ignore `Archive/`.
