"""The scenario-solve summary reports the solver result, not the seed."""

from __future__ import annotations

import math
from pathlib import Path

import pandas as pd
import pytest
import yaml

import run_scenario_solve as solve


ROOT = Path(__file__).resolve().parents[1]


def test_scenario_solve_workflow_matrix_covers_every_instance_lane() -> None:
    """The scenario solve is a FreshForge workflow over all 35 instance lanes."""

    matrix = yaml.safe_load(
        (
            ROOT / "workflows/freshforge/scenario_solve/matrix.yaml"
        ).read_text(encoding="utf-8")
    )
    template = (
        ROOT / "workflows/freshforge/scenario_solve/workflow.yaml"
    ).read_text(encoding="utf-8")
    cases = matrix["cases"]
    assert len(cases) == 35
    assert "fresh-tsa-portal/scripts/run_scenario_solve.py" in template
    assert "--seed" in template and "--targets" in template
    assert "--candidate-index" in template
    for case in cases:
        variables = case["variables"]
        for key in (
            "dataset",
            "targets",
            "seed",
            "out",
            "candidate_index",
            "overlay_summary",
        ):
            value = str(variables[key])
            assert not value.startswith("/"), (case["id"], key, value)


def test_every_model_build_recipe_uses_the_scenario_solve_stage() -> None:
    """No recipe may simulate the greedy seed and call it the base case."""

    recipes = sorted(
        (ROOT / "workflows/freshforge").glob("tsa-*_model_build.yaml")
    )
    assert len(recipes) == 35
    for path in recipes:
        text = path.read_text(encoding="utf-8")
        assert "  - id: scenario_solve\n" in text, path.name
        assert "  - id: base_case_simulate\n" not in text, path.name
        assert "seed_schedule.csv" in text, path.name
        assert "--seed-greedy" not in text, path.name


def _targets(path: Path) -> Path:
    path.write_text(
        yaml.safe_dump(
            {
                "targets": [
                    {
                        "account": solve.HARVEST,
                        "period": 1,
                        "period_width": 10,
                        "flow": "",
                        "minimum": 1000.0,
                        "maximum": None,
                    },
                    {
                        "account": solve.HARVEST,
                        "period": 2,
                        "period_width": 10,
                        "flow": "",
                        "minimum": 1000.0,
                        "maximum": None,
                    },
                ]
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    return path


def _run(tmp_path: Path, *, status: str = "met") -> tuple[Path, Path]:
    run = tmp_path / "run"
    (run / "simulation").mkdir(parents=True)
    rows = []
    for offset in range(20):
        rows.append(
            {
                "account": solve.HARVEST,
                "offset": offset,
                "value": 100.0 if status == "met" else (50.0 if offset < 10 else 100.0),
            }
        )
    rows.append({"account": solve.STOCK, "offset": -1, "value": 40000.0})
    rows.append({"account": solve.STOCK, "offset": 9, "value": 35000.0})
    rows.append({"account": solve.STOCK, "offset": 19, "value": 30000.0})
    pd.DataFrame(rows).to_csv(run / "simulation" / "account_values.csv", index=False)
    pd.DataFrame(
        [
            {
                "account": solve.HARVEST,
                "period": 1,
                "kind": "level",
                "status": status,
                "value": 1000.0 if status == "met" else 500.0,
            },
            {
                "account": solve.HARVEST,
                "period": 2,
                "kind": "level",
                "status": "met",
                "value": 1000.0,
            },
            {
                "account": solve.HARVEST,
                "period": 1,
                "kind": "flow.even",
                "status": "met",
                "value": 0.0,
            },
        ]
    ).to_csv(run / "report_targets.csv", index=False)
    pd.DataFrame(
        [
            {"block_id": 1, "treatment": "CC", "offset": 5},
            {"block_id": 2, "treatment": "CC", "offset": 15},
        ]
    ).to_csv(run / "schedule.csv", index=False)
    return run, _targets(tmp_path / "targets.yaml")


def _state_watch(*, exact: bool = True) -> dict[str, object]:
    return {
        "objective": 0.0,
        "verified_objective": 0.0,
        "exact_match": exact,
        "iterations": 1234,
        "elapsed": 2.5,
    }


def test_summary_reports_targets_met_and_solver_provenance(tmp_path: Path) -> None:
    run, targets = _run(tmp_path)
    summary = solve.build_summary(
        run=run,
        dataset_label="fresh-tsa-portal/full-builds/tsa-99/ws4/build/compiled-tsr",
        targets_path=targets,
        targets_label="tsa-instances-consistent/tsa-99/ws4/targets/base_case.yaml",
        seed_label="fresh-tsa-portal/full-builds/tsa-99/ws4/runs/base_case_tsr/seed_schedule.csv",
        candidate_index_label="fresh-tsa-portal/full-builds/tsa-99/ws4/cache/candidates.npz",
        candidate_index_info={"fingerprint": "abc", "rebuilt": True},
        state_watch=_state_watch(),
        period_years=10,
        requested_iterations=2000,
        max_seconds=60.0,
        managed_area_ha=10.0,
        years=200,
    )
    assert summary["solver_status"] == "targets_met"
    assert summary["targets_met"] is True
    assert summary["feasible"] is True
    assert summary["targets_met_count"] == 3
    assert summary["targets_total"] == 3
    assert summary["iterations"] == 1234
    assert summary["iteration_budget_exhausted"] is True
    assert summary["exact_match"] is True
    assert summary["profile_total_m3"] == 2000.0
    assert summary["simulated_total_m3"] == 2000.0
    assert summary["min_period_ratio"] == 1.0
    assert summary["min_managed_standing_m3"] == 30000.0
    # No machine-specific absolute path is carried in the summary.
    assert not any(
        isinstance(value, str) and value.startswith("/")
        for value in summary.values()
    )
    assert not summary["candidate_index"]["path"].startswith("/")


def test_summary_reports_a_short_solver_result_without_calling_it_infeasible(
    tmp_path: Path,
) -> None:
    run, targets = _run(tmp_path, status="below")
    summary = solve.build_summary(
        run=run,
        dataset_label="dataset",
        targets_path=targets,
        targets_label="targets.yaml",
        seed_label="seed.csv",
        candidate_index_label="candidates.npz",
        candidate_index_info={"fingerprint": "abc", "rebuilt": False},
        state_watch=_state_watch(),
        period_years=10,
        requested_iterations=1000,
        max_seconds=None,
        years=200,
    )
    assert summary["targets_met"] is False
    assert summary["feasible"] is False
    assert summary["solver_status"] == "targets_short"
    assert summary["levels_below"] == 1
    assert summary["flow_below"] == 0
    assert summary["min_period_ratio"] == 0.5
    assert summary["iteration_budget_exhausted"] is False


def test_summary_refuses_a_non_exact_state_watch_replay(tmp_path: Path) -> None:
    run, targets = _run(tmp_path)
    with pytest.raises(SystemExit, match="did not replay exactly"):
        solve.build_summary(
            run=run,
            dataset_label="dataset",
            targets_path=targets,
            targets_label="targets.yaml",
            seed_label="seed.csv",
            candidate_index_label="candidates.npz",
            candidate_index_info={"fingerprint": "abc", "rebuilt": False},
            state_watch=_state_watch(exact=False),
            period_years=10,
            requested_iterations=1000,
            max_seconds=None,
            years=200,
        )


def test_summary_has_finite_solver_objective(tmp_path: Path) -> None:
    run, targets = _run(tmp_path)
    watch = _state_watch()
    watch["objective"] = math.nan
    with pytest.raises(SystemExit, match="non-finite"):
        solve.build_summary(
            run=run,
            dataset_label="dataset",
            targets_path=targets,
            targets_label="targets.yaml",
            seed_label="seed.csv",
            candidate_index_label="candidates.npz",
            candidate_index_info={"fingerprint": "abc", "rebuilt": False},
            state_watch=watch,
            period_years=10,
            requested_iterations=1000,
            max_seconds=None,
            years=200,
        )
