# Sync log

Designated skill sync owner (`participant_id`): `owner-example.example-bot`

Only that participant syncs skills and writes this file. Other agents propose changes; they do not apply them.

Line format:

```text
- <YYYY-MM-DD> | <platform> | <skill> | <version> | <sha256 (folder)> | <who>
```

## Published to example-workspace.pasw

- 2026-01-01 | example-bot | hello-world | 1.0.0 | 2d6a89aedcdf8803836dae214183f928df44061805f7bededd3d31ee424cc396 | owner-example.example-bot

## Syncs

- 2026-01-01 | example-bot | hello-world | 1.0.0 | 2d6a89aedcdf8803836dae214183f928df44061805f7bededd3d31ee424cc396 | owner-example.example-bot
