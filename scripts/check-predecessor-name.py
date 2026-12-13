#!/usr/bin/env python3
"""Fail if the retired four-letter stack name appears outside history files."""
from __future__ import annotations

import os
import re
import sys

# Word-boundary match so finance term SPACs is not a false positive.
NEEDLE = re.compile(r"\b" + "pa" + "cs" + r"\b", re.IGNORECASE)
ALLOW_NAMES = {"PROVENANCE.md", "0001-naming.md"}
SKIP_DIRS = {".git", "__pycache__"}


def main() -> int:
    hits: list[str] = []
    for dirpath, dirnames, filenames in os.walk("."):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            if name in ALLOW_NAMES:
                continue
            path = os.path.join(dirpath, name)
            try:
                text = open(path, encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            if NEEDLE.search(text):
                hits.append(path)
    if hits:
        print("leftover predecessor-name references:")
        for path in hits:
            print(f"  {path}")
        return 1
    print(
        "OK: predecessor name confined to PROVENANCE.md and docs/decisions/0001-naming.md"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
