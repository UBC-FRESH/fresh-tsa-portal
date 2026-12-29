"""The dashboard runs the repository's gates."""

from __future__ import annotations

import dashboard


def test_the_dashboard_runs_the_repository_gates() -> None:
    """The gate list is the repository's own gates, in order."""

    names = [gate.name for gate in dashboard.gates("python")]
    assert names == ["validator", "tests", "recipes", "paths", "contracts", "provenance", "release", "verify"]


def test_every_gate_has_a_description() -> None:
    """A gate explains what a pass proves."""

    for gate in dashboard.gates("python"):
        assert gate.description
        assert gate.command
