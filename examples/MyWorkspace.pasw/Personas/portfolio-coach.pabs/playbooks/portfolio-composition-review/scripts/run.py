#!/usr/bin/env python3
"""Ordered composition pipeline. See portfolio-composition-review.md."""
from __future__ import annotations

import sys
from pathlib import Path

PERSONA_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PERSONA_ROOT / "assets" / "pc-lib"))

from pc_lib.composition_runner import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
