---
name: reindex
description: Regenerate a persona's six layer lists from disk, and optionally rebuild a package index.
compatibility: Requires Python 3.11+
---

# Reindex

Regenerates a persona's six layer lists from disk and preserves existing descriptions. With a units file, rebuilds a package index from a list of unit locations.

## Procedure

1. For a persona, run `reindex` on the persona folder.
2. For a package, run `reindex-package` with `--units`.
3. Review the printed manifest. Pass `--write` only when the user wants the file replaced.
4. Archive the manifest before replacing it.

```bash
python scripts/run.py reindex PERSONA
python scripts/run.py reindex-package PAC \
  --units units.json
```

Add `--write` to save the result.

A units file is either an object with `workspaces`, `personas`, and `projects`, or a list of objects with `type`, `name`, and `location`.
