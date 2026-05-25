#!/usr/bin/env python3
"""Compatibility wrapper for the package CLI."""

from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if SRC.exists() and str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from china_legal_all_in_one.cli import *  # noqa: F401,F403,E402
from china_legal_all_in_one.cli import main  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(main())
