"""Every argument-parsing script answers ``--help``."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = [
    "rollout_ndy_stock.py",
    "publish_ndy_stock.py",
    "rebuild_tsr_btc_lane.py",
    "rebuild_tsr_base_case.py",
    "sync_compiled_curves.py",
    "build_bc_scale_release.py",
]


@pytest.mark.parametrize("script", SCRIPTS)
def test_script_help(script: str) -> None:
    """The script parses arguments and prints usage."""

    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / script), "--help"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "usage" in result.stdout.lower()
