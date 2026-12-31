# Sync log

Designated skill sync owner (`participant_id`): `owner-example.example-bot`

Only that participant syncs skills and writes this file. Other agents propose changes; they do not apply them.

Line format:

```text
- <YYYY-MM-DD> | <platform> | <skill> | <version> | <sha256 (folder)> | <who>
```

## Published to example-workspace.pasw

- 2026-01-01 | example-bot | hello-world | 1.0.0 | 796226e591d5bef62da91205d0985b13420b4b11144b699dd4c4f56c27b32248 | owner-example.example-bot

## Syncs

- 2026-01-01 | example-bot | hello-world | 1.0.0 | 796226e591d5bef62da91205d0985b13420b4b11144b699dd4c4f56c27b32248 | owner-example.example-bot
