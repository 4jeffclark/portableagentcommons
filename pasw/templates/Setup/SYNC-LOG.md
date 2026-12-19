# Sync log

Single designated skill sync owner: only that agent syncs skills and writes this file. Other agents propose changes; they do not apply them.

Line format:

```text
- <YYYY-MM-DD> | <platform> | <skill> | <version> | <sha256 (folder)> | <who>
```

## Published to <Storage>

- YYYY-MM-DD | platform | skill | version | sha256 (folder) | who

## Syncs

- YYYY-MM-DD | platform | skill | version | sha256 (folder) | who
