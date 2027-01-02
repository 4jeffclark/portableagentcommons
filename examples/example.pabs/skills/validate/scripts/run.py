#!/usr/bin/env python3
"""Run PAC Manager validation on a local folder."""

from __future__ import annotations

import sys
from pathlib import Path

LIB = Path(__file__).resolve().parents[3] / "assets" / "pac-lib"
sys.path.insert(0, str(LIB))

from pac_lib.cli import main

if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] != "validate":
        args = ["validate", *args]
    raise SystemExit(main(args))
