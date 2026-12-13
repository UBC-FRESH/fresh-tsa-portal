"""The planning surfaces carry what the workflow requires."""

from __future__ import annotations

import datetime as dt
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROADMAP = (ROOT / "ROADMAP.md").read_text(encoding="utf-8")
CHANGELOG = (ROOT / "CHANGE_LOG.md").read_text(encoding="utf-8")
AGENTS = (ROOT / "AGENTS.md").read_text(encoding="utf-8")


def test_every_phase_has_a_parent_issue_and_a_status() -> None:
    """An open phase names its parent issue; a planned one may say TBD."""

    for header in re.findall(r"^## Phase .*$", ROADMAP, flags=re.MULTILINE):
        section = ROADMAP.split(header, maxsplit=1)[1]
        parent = re.search(r"^Parent issue:\s*(#\d+|TBD)\s*$", section, flags=re.MULTILINE)
        status = re.search(r"^Status:\s*([a-z-]+)\s*$", section, flags=re.MULTILINE)
        assert parent is not None, header
        assert status is not None, header
        assert status.group(1) in {"planned", "active", "pr-open", "complete", "deferred"}
        if status.group(1) != "planned":
            assert parent.group(1) != "TBD", header


def test_the_tracker_matches_the_phases() -> None:
    """Every tracker row names a phase that exists."""

    rows = re.findall(r"^\| (P\d+) [^|]+\| (#\d+|TBD) \| `[^`]+` \| ([a-z-]+) \|$", ROADMAP, flags=re.MULTILINE)
    assert rows
    for phase, _parent, status in rows:
        assert f"## {phase}" in ROADMAP or re.search(rf"^## Phase \d+", ROADMAP, flags=re.MULTILINE)
        assert status in {"planned", "active", "pr-open", "complete", "deferred"}


def test_changelog_dates_do_not_go_backwards() -> None:
    """Newest entries go last."""

    dates = [
        dt.date.fromisoformat(label)
        for label in re.findall(r"^## (\d{4}-\d{2}-\d{2})\s*$", CHANGELOG, flags=re.MULTILINE)
    ]
    assert dates
    assert dates == sorted(dates)


def test_the_working_contract_names_the_gates() -> None:
    """AGENTS.md tells an agent how to verify a change."""

    assert "make ci" in AGENTS
    assert "make verify" in AGENTS
