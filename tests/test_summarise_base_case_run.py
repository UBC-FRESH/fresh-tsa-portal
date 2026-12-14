"""The run summary is written from the seed schedule and the simulation."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

import summarise_base_case_run as summariser


def _run(tmp_path: Path) -> Path:
    """Write a seed summary and a simulation with two periods."""

    run = tmp_path / "base_case_tsr"
    (run / "simulation").mkdir(parents=True)
    (run / "seed_summary.json").write_text(
        json.dumps(
            {
                "dataset": "ws4/build/compiled-tsr",
                "profile": "ws4/targets/base_case_profile.csv",
                "period_years": 10,
                "periods": 2,
                "profile_total_m3": 20000.0,
                "scheduled_total_m3": 20000.0,
                "scheduled_blocks": 7,
                "achieved_m3_per_year": [1000.0, 1000.0],
                "target_m3_per_year": [1000.0, 1000.0],
                "min_managed_standing_m3": 5000.0,
                "final_managed_standing_m3": 5000.0,
                "feasible": True,
            }
        ),
        encoding="utf-8",
    )
    rows = []
    for offset in range(20):
        rows.append(
            {
                "account": summariser.HARVEST,
                "offset": offset,
                "value": 1000.0,
            }
        )
    rows.append({"account": summariser.STOCK, "offset": -1, "value": 40000.0})
    rows.append({"account": summariser.STOCK, "offset": 19, "value": 30000.0})
    pd.DataFrame(rows).to_csv(run / "simulation" / "account_values.csv", index=False)
    return run


def test_the_summary_carries_the_simulated_totals_and_the_ratios(tmp_path: Path) -> None:
    """The run summary is written where the instance, the release and the TSR read it."""

    run = _run(tmp_path)
    overlay = tmp_path / "overlay.summary.json"
    overlay.write_text(json.dumps({"fragments_managed_ha": 100.0}), encoding="utf-8")

    import sys

    argv = sys.argv
    sys.argv = [
        "summarise_base_case_run.py",
        "--run",
        str(run),
        "--overlay-summary",
        str(overlay),
    ]
    try:
        assert summariser.main() == 0
    finally:
        sys.argv = argv

    summary = json.loads((run / "summary.json").read_text(encoding="utf-8"))
    assert summary["simulated_total_m3"] == 20000.0
    assert summary["simulation_feasible"] is True
    assert summary["min_period_ratio"] == 1.0
    assert summary["initial_managed_standing_m3"] == 40000.0
    assert summary["final_managed_standing_m3"] == 30000.0
    # 20,000 m3 over 100 ha and 20 years is 10 m3/ha/yr
    assert summary["mai_m3_per_ha_per_year"] == 10.0


def test_an_infeasible_run_is_reported_as_infeasible(tmp_path: Path) -> None:
    """A run that cannot meet its profile is reported, not hidden."""

    run = _run(tmp_path)
    seed = json.loads((run / "seed_summary.json").read_text(encoding="utf-8"))
    seed["target_m3_per_year"] = [1000.0, 5000.0]
    (run / "seed_summary.json").write_text(json.dumps(seed), encoding="utf-8")

    import sys

    argv = sys.argv
    sys.argv = ["summarise_base_case_run.py", "--run", str(run)]
    try:
        assert summariser.main() == 0
    finally:
        sys.argv = argv

    summary = json.loads((run / "summary.json").read_text(encoding="utf-8"))
    assert summary["simulation_feasible"] is False
    assert summary["min_period_ratio"] < 1.0
