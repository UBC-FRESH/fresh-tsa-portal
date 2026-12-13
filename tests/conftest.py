"""Make the repository scripts importable from the test suite."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"

for candidate in (str(SCRIPTS), str(ROOT)):
    if candidate not in sys.path:
        sys.path.insert(0, candidate)
