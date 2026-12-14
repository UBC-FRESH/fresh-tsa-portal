"""The cash-flow builder sources every component and reports what it cannot."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

import build_cash_flows as cash


def test_an_unsourced_component_fails_the_check() -> None:
    """A component that carries a number without a source is a problem."""

    problems = cash.check(
        [{"component": "hauling", "available": True, "value_cad": 10.0}]
    )
    assert problems


def test_an_unavailable_component_needs_a_reason() -> None:
    """An unavailable component must say why."""

    problems = cash.check([{"component": "stumpage", "available": False}])
    assert any("reason" in problem for problem in problems)


def test_a_sourced_component_passes() -> None:
    """A sourced component and an unavailable component with a reason both pass."""

    problems = cash.check(
        [
            {"component": "hauling", "available": True, "value_cad": 10.0, "source": "routes.csv"},
            {"component": "stumpage", "available": False, "reason": "no source"},
        ]
    )
    assert problems == []


def test_a_mill_entry_without_a_source_fails() -> None:
    """A per-mill entry with a value and no source is a problem."""

    problems = cash.check(
        [
            {
                "component": "hauling",
                "available": True,
                "value_cad": 10.0,
                "source": "routes.csv",
                "detail": [{"mill_id": "MILL-1", "available": True, "value_cad": 10.0}],
            }
        ]
    )
    assert any("mill entry" in problem for problem in problems)


def test_harvesting_cost_counts_machine_days(tmp_path: Path) -> None:
    """Two machines on one day cost two machine-days at their role rates."""

    pytest.importorskip("fhops.costing.machine_rates")

    data = tmp_path / "data"
    data.mkdir(parents=True)
    pd.DataFrame(
        [
            {"machine_id": "M1", "block_id": "B1", "day": 1, "shift_id": "S1", "assigned": 1},
            {"machine_id": "M2", "block_id": "B1", "day": 1, "shift_id": "S1", "assigned": 1},
            {"machine_id": "M1", "block_id": "B2", "day": 2, "shift_id": "S1", "assigned": 1},
        ]
    ).to_csv(tmp_path / "assignments.csv", index=False)
    pd.DataFrame(
        [
            {"id": "M1", "crew": "C1", "daily_hours": 10.0, "role": "feller_buncher", "landing_id": "L1"},
            {"id": "M2", "crew": "C2", "daily_hours": 8.0, "role": "loader", "landing_id": "L1"},
        ]
    ).to_csv(data / "machines.csv", index=False)

    component = cash.harvesting_cost(tmp_path)
    feller, _ = cash.machine_rate("feller_buncher")
    loader, _ = cash.machine_rate("loader")
    expected = feller * 10.0 * 2 + loader * 8.0
    assert abs(component["value_cad"] - expected) < 1.0
    assert component["source"]
