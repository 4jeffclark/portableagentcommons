"""Pytest path setup for pc-lib tests."""

from __future__ import annotations

import sys
from pathlib import Path

PC_LIB = Path(__file__).resolve().parents[1]
if str(PC_LIB) not in sys.path:
    sys.path.insert(0, str(PC_LIB))
