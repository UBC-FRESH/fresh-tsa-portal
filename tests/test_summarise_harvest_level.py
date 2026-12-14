"""The province-wide summary reads the runs and reports what the data says."""

from __future__ import annotations

import json
from pathlib import Path

import summarise_harvest_level as summary


def _scenario(name: str, delivered: float, net: float, status: str = "ok") -> dict:
    """Return one scenario row of a run."""

    level = None if name == "base_case" else float(name.split("_")[1]) / 100
    return {
        "scenario": name,
        "level": level,
        "status": status,
        "profile_m3_per_year": delivered,
        "feasible": True,
        "delivered_volume_m3": delivered,
        "net_cad": net,
    }


def _run(root: Path, tsa: str, scenarios: list[dict], aac: float = 500_000.0) -> None:
    """Write one TSA's comparison."""

    directory = root / f"tsa-{tsa}"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "comparison.json").write_text(
        json.dumps({"tsa": tsa, "aac_m3_per_year": aac, "scenarios": scenarios}),
        encoding="utf-8",
    )


def _rebuild(root: Path, tsa: str, matches: bool, feasible: bool = True) -> None:
    """Write one TSA's parsed-TSR rebuild result."""

    root.mkdir(parents=True, exist_ok=True)
    (root / f"tsa-{tsa}.json").write_text(
        json.dumps(
            {
                "tsa": tsa,
                "matches": matches,
                "rebuilt": {"scheduled_total_m3": 100.0, "feasible": feasible},
                "instance_base_case": {"scheduled_total_m3": 100.0 if matches else 200.0},
                "scheduled_total_difference": 0.0 if matches else -100.0,
            }
        ),
        encoding="utf-8",
    )


def _pilot(instances: Path, tsa: str, blocks: int = 8) -> None:
    """Write the operational pilot an instance carries."""

    directory = instances / f"tsa-{tsa}" / "fhops"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "summary.json").write_text(
        json.dumps({"blocks": blocks, "target_volume_m3": 120_000.0}), encoding="utf-8"
    )


def test_the_summary_reports_each_tsa_and_its_totals(tmp_path: Path) -> None:
    """A complete TSA is totalled and an incomplete one is reported with its reason."""

    runs = tmp_path / "runs"
    rebuild = tmp_path / "rebuild"
    instances = tmp_path / "instances"
    _run(
        runs,
        "01",
        [
            _scenario("base_case", 500_000.0, 40_000_000.0),
            _scenario("level_50", 250_000.0, 20_000_000.0),
            _scenario("level_75", 375_000.0, 30_000_000.0),
        ],
    )
    _run(
        runs,
        "02",
        [
            _scenario("base_case", 400_000.0, 30_000_000.0),
            _scenario("level_50", 200_000.0, 15_000_000.0),
            _scenario("level_75", 0.0, 0.0, status="plan_failed"),
        ],
    )
    _rebuild(rebuild, "01", matches=True)
    _rebuild(rebuild, "02", matches=False, feasible=False)
    _pilot(instances, "01")
    _pilot(instances, "02")

    rows = summary.summarise(runs, rebuild, instances)
    assert [row["tsa"] for row in rows] == ["01", "02"]
    assert rows[0]["complete"] is True
    assert rows[1]["complete"] is False
    assert rows[0]["tsr"]["state"] == "reproduces"
    assert rows[1]["tsr"]["state"] == "not feasible"
    assert rows[1]["tsr"]["difference_percent"] == -50.0
    assert rows[0]["plan_from_own_schedule"] is True
    assert rows[0]["pilot"]["blocks"] == 8

    totals = summary.totals(rows)
    assert totals["tsas"] == 1
    assert totals["base_case"]["delivered_volume_m3"] == 500_000.0
    assert totals["level_75"]["net_cad"] == 30_000_000.0

    text = summary.render(rows, totals)
    assert "TSAs with all three scenarios solved: **1**" in text
    assert "tsa-02: base_case: ok, level_50: ok, level_75: plan_failed" in text
    assert "| 01 |" in text


def test_a_tsa_without_a_parsed_profile_is_reported(tmp_path: Path) -> None:
    """A TSA with no assembled rationale profile is reported, not guessed."""

    runs = tmp_path / "runs"
    rebuild = tmp_path / "rebuild"
    instances = tmp_path / "instances"
    _run(runs, "07", [_scenario("base_case", 100_000.0, 1_000_000.0)])
    _pilot(instances, "07")

    rows = summary.summarise(runs, rebuild, instances)
    assert rows[0]["tsr"]["state"] == "no parsed profile"
    assert rows[0]["complete"] is False
    assert rows[0]["scenarios"]["level_50"]["status"] == "missing"


def test_a_component_without_a_source_is_reported(tmp_path: Path) -> None:
    """A cash-flow component with no source is named in the summary."""

    runs = tmp_path / "runs"
    instances = tmp_path / "instances"
    _run(
        runs,
        "01",
        [
            _scenario("base_case", 500_000.0, 40_000_000.0),
            _scenario("level_50", 250_000.0, 20_000_000.0),
            _scenario("level_75", 375_000.0, 30_000_000.0),
        ],
    )
    plan = runs / "tsa-01" / "base_case" / "plan"
    plan.mkdir(parents=True)
    (plan / "cash_flow.json").write_text(
        json.dumps(
            {
                "complete": False,
                "components": [
                    {"component": "harvesting", "available": True, "value_cad": 1.0},
                    {
                        "component": "stumpage",
                        "available": False,
                        "reason": "no stumpage source is committed in this repository",
                    },
                ],
            }
        ),
        encoding="utf-8",
    )

    rows = summary.summarise(runs, tmp_path / "rebuild", instances)
    assert rows[0]["cash_flow_complete"] is False
    assert rows[0]["unavailable"] == [
        {"component": "stumpage", "reason": "no stumpage source is committed in this repository"}
    ]
    text = summary.render(rows, summary.totals(rows))
    assert "`stumpage`: no stumpage source is committed in this repository" in text
    assert "TSAs whose cash flow has every component sourced: **0**" in text


def test_a_tsa_without_a_run_is_reported_with_its_reason(tmp_path: Path) -> None:
    """A TSA with no completed run is listed, with why."""

    runs = tmp_path / "runs"
    rebuild = tmp_path / "rebuild"
    instances = tmp_path / "instances"
    _run(
        runs,
        "01",
        [
            _scenario("base_case", 500_000.0, 40_000_000.0),
            _scenario("level_50", 250_000.0, 20_000_000.0),
            _scenario("level_75", 375_000.0, 30_000_000.0),
        ],
    )
    _pilot(instances, "01")
    _pilot(instances, "46")
    _pilot(instances, "22")
    # tsa-46 has no base-case profile; tsa-22 has one and started, then did not
    # finish inside the run budget.
    targets = instances / "tsa-22" / "ws4" / "targets"
    targets.mkdir(parents=True)
    (targets / "base_case_profile.csv").write_text("offset,annual_m3\n0,1000.0\n", encoding="utf-8")
    (runs / "tsa-22").mkdir(parents=True)

    rows = summary.summarise(runs, rebuild, instances)
    by_tsa = {row["tsa"]: row for row in rows}
    assert set(by_tsa) == {"01", "22", "46"}
    assert by_tsa["46"]["run_status"] == "no base-case profile in the instance"
    assert by_tsa["22"]["run_status"] == "did not finish inside the run budget"
    assert by_tsa["46"]["complete"] is False
    assert by_tsa["46"]["scenarios"]["base_case"]["status"] == "missing"

    text = summary.render(rows, summary.totals(rows))
    assert "TSAs in the bundle: **3**" in text
    assert "- tsa-46: no base-case profile in the instance" in text
    assert "- tsa-22: did not finish inside the run budget" in text
