#!/usr/bin/env python3
"""Write a base-case run's summary from its seed schedule and its simulation.

The workflow's base-case stages leave a schedule, a seed summary and a
simulation. The instance, the release and the TSR comparison read one run
summary that carries the simulated totals and the period ratios; this script
writes it from those artifacts, so the run is complete before anything is
imported.

Usage:
    python scripts/summarise_base_case_run.py --run full-builds/tsa-13/ws4/runs/base_case_tsr \\
        --managed-area-ha 166905.0
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

HARVEST = "product.HarvestedVolume.managed.Total.CC"
STOCK = "feature.Yield.managed.Total"
PERIOD_YEARS = 10


def main() -> int:
    """Write ``<run>/summary.json`` from the seed summary and the simulation."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--managed-area-ha", type=float, default=None)
    parser.add_argument(
        "--overlay-summary",
        type=Path,
        default=None,
        help="the THLB overlay summary; its managed area sets the mean annual increment",
    )
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()

    managed_area = args.managed_area_ha
    if managed_area is None and args.overlay_summary is not None:
        overlay = json.loads(args.overlay_summary.read_text(encoding="utf-8"))
        managed_area = overlay.get("fragments_managed_ha")

    run = args.run
    seed = json.loads((run / "seed_summary.json").read_text(encoding="utf-8"))
    accounts = pd.read_csv(run / "simulation" / "account_values.csv")
    periods = int(seed["periods"])
    period_years = int(seed.get("period_years", PERIOD_YEARS))
    years = periods * period_years

    harvest = accounts[accounts["account"] == HARVEST].groupby("offset")["value"].sum()
    stock = accounts[accounts["account"] == STOCK].groupby("offset")["value"].sum()
    per_period = [
        float(harvest.reindex(range(period * period_years, (period + 1) * period_years)).fillna(0).sum())
        for period in range(periods)
    ]
    targets = [float(value) * period_years for value in seed["target_m3_per_year"]]
    ratios = [value / target for value, target in zip(per_period, targets, strict=True) if target]
    simulated_total = float(sum(per_period))
    initial_stock = float(stock.get(-1, float("nan")))
    final_stock = float(stock.get(years - 1, float("nan")))

    summary = {
        "dataset": seed.get("dataset"),
        "profile": seed.get("profile"),
        "period_years": period_years,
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
        "simulation": "simulation",
        "initial_managed_standing_m3": round(initial_stock, 3),
        "mai_m3_per_ha_per_year": (
            round(simulated_total / (managed_area * years), 3) if managed_area else None
        ),
    }
    out = args.out or (run / "summary.json")
    out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
