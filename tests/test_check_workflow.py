"""The workflow validator is a gate: it must report no errors."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_the_validator_reports_no_errors() -> None:
    """The planning surfaces and text hygiene pass."""

    result = subprocess.run(
        [sys.executable, "scripts/check_workflow.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
