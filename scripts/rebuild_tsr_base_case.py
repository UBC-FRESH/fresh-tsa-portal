#!/usr/bin/env python3
"""Rebuild a TSA's published TSR base case on its current compiled dataset.

The base case is the profile-paced schedule from ``build_profile_schedule.py``,
simulated over the profile horizon, plus the run summary the portal and the
release read. This script rebuilds all three in place, so a repaired dataset is
followed by a base case that was actually run on it.

Usage:
    python scripts/rebuild_tsr_base_case.py --codes 12 13 41 43
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INSTANCES = ROOT.parent / "tsa-instances-consistent"
HARVEST = "product.HarvestedVolume.managed.Total.CC"
STOCK = "feature.Yield.managed.Total"
PERIOD_YEARS = 10


def _run(command: list[str]) -> None:
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"{' '.join(command)} failed:\n{result.stdout}\n{result.stderr}")


def rebuild(code: str) -> dict[str, object]:
    """Rebuild one instance's published base case on its current dataset.

    Parameters
    ----------
    code : str
        TSA code.

    Returns
    -------
    dict of str to object
        The rebuilt run's headline numbers.
    """
    root = INSTANCES / f"tsa-{code}"
    instance_path = root / "instance.json"
    instance = json.loads(instance_path.read_text())
    ws4 = instance["ws4"]
    dataset = root / str(ws4["dataset"])
    run = root / str(ws4["run"])
    profile = root / "ws4" / "targets" / "base_case_profile.csv"

    schedule = run / "schedule.csv"
    seed_summary_path = run / "seed_summary.json"
    simulation = run / "simulation"
    if simulation.exists():
        shutil.rmtree(simulation)
    run.mkdir(parents=True, exist_ok=True)

    _run(
        [
            sys.executable,
            str(ROOT / "scripts" / "build_profile_schedule.py"),
            "--dataset",
            str(dataset),
            "--profile",
            str(profile),
            "--out",
            str(schedule),
            "--summary",
            str(seed_summary_path),
        ]
    )
    seed = json.loads(seed_summary_path.read_text())
    seed["dataset"] = str(dataset)
    seed_summary_path.write_text(json.dumps(seed, indent=2) + "\n", encoding="utf-8")

    periods = int(seed["periods"])
    years = periods * PERIOD_YEARS
    _run(
        [
            "ws4",
            "simulate",
            "--dataset",
            str(dataset),
            "--schedule",
            str(schedule),
            "--years",
            str(years),
            "--out",
            str(simulation),
        ]
    )

    accounts = pd.read_csv(simulation / "account_values.csv")
    harvest = accounts[accounts["account"] == HARVEST].groupby("offset")["value"].sum()
    stock = accounts[accounts["account"] == STOCK].groupby("offset")["value"].sum()
    per_period = [
        float(harvest.reindex(range(period * PERIOD_YEARS, (period + 1) * PERIOD_YEARS)).fillna(0).sum())
        for period in range(periods)
    ]
    targets = [float(value) * PERIOD_YEARS for value in seed["target_m3_per_year"]]
    ratios = [
        value / target for value, target in zip(per_period, targets, strict=True) if target
    ]
    simulated_total = float(sum(per_period))
    initial_stock = float(stock.get(-1, float("nan")))
    final_stock = float(stock.get(years - 1, float("nan")))
    managed_area = float(
        json.loads((root / "ws4" / "schedule_summary.json").read_text()).get("managed_area_ha") or 0
    )
    summary = {
        "dataset": str(dataset),
        "profile": str(profile),
        "period_years": PERIOD_YEARS,
        "periods": periods,
        "profile_total_m3": seed["profile_total_m3"],
        "scheduled_total_m3": seed["scheduled_total_m3"],
        "simulated_total_m3": round(simulated_total, 3),
        "scheduled_blocks": seed["scheduled_blocks"],
        "min_managed_standing_m3": seed["min_managed_standing_m3"],
        "final_managed_standing_m3": round(final_stock, 3),
        "feasible": seed["feasible"],
        "min_period_ratio": round(min(ratios), 6),
        "max_period_ratio": round(max(ratios), 6),
        "simulation_feasible": bool(min(ratios) >= 0.99),
        "simulation_periods": len(per_period),
        "simulation": str(simulation.relative_to(root)),
        "mai_m3_per_ha_per_year": (
            round(simulated_total / (managed_area * years), 3) if managed_area else None
        ),
    }
    (run / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    ws4["standing_volume_m3"] = round(initial_stock, 3)
    ws4["scheduled_volume_m3"] = seed["scheduled_total_m3"]
    ws4["scheduled_blocks"] = seed["scheduled_blocks"]
    ws4["realized_max_ratio"] = summary["max_period_ratio"]
    instance_path.write_text(json.dumps(instance, indent=2) + "\n", encoding="utf-8")
    return {
        "tsa": code,
        "scheduled_total_m3": summary["scheduled_total_m3"],
        "simulated_total_m3": summary["simulated_total_m3"],
        "scheduled_blocks": summary["scheduled_blocks"],
        "initial_stock_m3": ws4["standing_volume_m3"],
        "final_stock_m3": summary["final_managed_standing_m3"],
        "min_period_ratio": summary["min_period_ratio"],
        "max_period_ratio": summary["max_period_ratio"],
        "simulation_feasible": summary["simulation_feasible"],
        "mai_m3_per_ha_per_year": summary["mai_m3_per_ha_per_year"],
    }


def main() -> int:
    """Rebuild the base cases for the requested instances.

    Returns
    -------
    int
        Zero when every instance completed.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codes", nargs="+", required=True)
    args = parser.parse_args()
    for code in args.codes:
        print(json.dumps(rebuild(code.zfill(2)), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
