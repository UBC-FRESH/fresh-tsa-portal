#!/usr/bin/env python3
"""Calibrate the WTP bid share and conversion-cost share jointly.

The target is an **unconstrained** max-profit harvest of 22.5M m3/yr (50% of the
45M planning AAC).  The LP is piecewise constant in the two parameters, so the
script scans a grid, refines around the best point, and writes the closest
feasible parameter pair and its harvest.

Outputs
-------
``data/supply_chain/portfolio/wtp_calibration_grid.csv``
``data/supply_chain/portfolio/wtp_calibration.json``
"""

from __future__ import annotations

import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[1]
SUPPLY = ROOT / "data/supply_chain/portfolio/tsa_supply.csv"
WTP = ROOT / "data/supply_chain/facilities/mill_wtp.csv"
SPECS = ROOT / "data/supply_chain/facilities/clews_bc_facility_specs.csv"
OUT = ROOT / "data/supply_chain/portfolio"

HARVEST_COST = 68.0
ROAD_COST = 3.45
HAUL_COST = 0.12
CIRCUITY = 1.20
TARGET = 22_500_000.0


def _facilities() -> pd.DataFrame:
    """Load WTP mills with coordinates and own-cost columns."""
    frame = pd.read_csv(WTP).copy()
    specs = pd.read_csv(SPECS).dropna(subset=["lat", "lon"])
    geometry = gpd.GeoDataFrame(
        specs,
        geometry=gpd.points_from_xy(specs["lon"], specs["lat"]),
        crs="EPSG:4326",
    ).to_crs(3005)
    coords = pd.DataFrame(
        {"facility": specs["facility"], "x": geometry.geometry.x, "y": geometry.geometry.y}
    )
    frame = frame.merge(coords, on="facility", how="left")
    return frame.dropna(subset=["x", "y"]).reset_index(drop=True)


def _keys_costs(supply: pd.DataFrame, facilities: pd.DataFrame):
    """Build variable keys, distances, and upstream costs once."""
    sx = supply["x"].to_numpy(float)[:, None]
    sy = supply["y"].to_numpy(float)[:, None]
    fx = facilities["x"].to_numpy(float)[None, :]
    fy = facilities["y"].to_numpy(float)[None, :]
    distances = np.hypot(sx - fx, sy - fy) / 1000.0 * CIRCUITY
    keys, costs = [], []
    for t in range(len(supply)):
        for f, facility in facilities.iterrows():
            if facility["facility_class"] in {"SAW", "PLY", "OSB"}:
                keys.append((t, f, "sawlog"))
                costs.append(HARVEST_COST + ROAD_COST + float(distances[t, f]) * HAUL_COST)
            if facility["facility_class"] in {"SAW", "PAP"}:
                keys.append((t, f, "pulp"))
                costs.append(HARVEST_COST + ROAD_COST + float(distances[t, f]) * HAUL_COST)
    return keys, np.asarray(costs)


def _constraints(supply: pd.DataFrame, facilities: pd.DataFrame, keys):
    """Build the TSA-supply and mill-capacity constraint matrix once."""
    rows, rhs = [], []
    for t, row in supply.reset_index(drop=True).iterrows():
        for product, share in (("sawlog", row["sawlog_share"]), ("pulp", row["pulp_share"])):
            mask = np.array([key[0] == t and key[2] == product for key in keys])
            if mask.any():
                rows.append(mask.astype(float))
                rhs.append(float(row["aac_m3_per_year"] * share))
    for f, facility in facilities.iterrows():
        if facility["facility_class"] == "SAW":
            mask = np.array([key[1] == f for key in keys])
        elif facility["facility_class"] in {"PLY", "OSB"}:
            mask = np.array([key[1] == f and key[2] == "sawlog" for key in keys])
        else:
            mask = np.array([key[1] == f and key[2] == "pulp" for key in keys])
        if mask.any():
            rows.append(mask.astype(float))
            rhs.append(float(facility["capacity_m3_y"]))
    return np.vstack(rows), np.asarray(rhs)


def _wtp(facilities: pd.DataFrame, cost_share: float) -> tuple[np.ndarray, np.ndarray]:
    """Return sawlog and pulp WTP arrays for a conversion-cost share."""
    own = facilities["own_operating_cost_per_m3"].to_numpy(float) * cost_share
    wtp = np.clip(
        facilities["output_revenue_per_m3_fibre"].to_numpy(float) - own, 0.0, None
    )
    sawlog = np.where(facilities["facility_class"].isin(["SAW", "PLY", "OSB"]), wtp, 0.0)
    pulp = np.where(
        facilities["facility_class"] == "PAP",
        wtp,
        np.where(facilities["facility_class"] == "SAW", wtp * 0.50, 0.0),
    )
    return sawlog, pulp


def _solve(
    keys,
    costs,
    a_ub,
    b_ub,
    facilities,
    cost_share,
    bid_share,
):
    """Solve one unconstrained max-profit LP and return harvest."""
    sawlog_wtp, pulp_wtp = _wtp(facilities, cost_share)
    wtp = np.array(
        [
            sawlog_wtp[f] if product == "sawlog" else pulp_wtp[f]
            for _t, f, product in keys
        ]
    )
    objective = -(bid_share * wtp - costs)
    result = linprog(
        objective,
        A_ub=a_ub,
        b_ub=b_ub,
        bounds=[(0.0, None)] * len(keys),
        method="highs",
    )
    if not result.success:
        return float("nan")
    return float(result.x.sum())


def main() -> int:
    """Scan, refine, and write the calibration."""
    supply = pd.read_csv(SUPPLY)
    facilities = _facilities()
    keys, costs = _keys_costs(supply, facilities)
    a_ub, b_ub = _constraints(supply, facilities, keys)

    records = []

    def evaluate(cost_share, bid_share):
        harvest = _solve(keys, costs, a_ub, b_ub, facilities, cost_share, bid_share)
        records.append(
            {
                "cost_share": round(float(cost_share), 6),
                "bid_share": round(float(bid_share), 6),
                "harvest_m3": harvest,
                "gap_m3": abs(harvest - TARGET) if np.isfinite(harvest) else np.inf,
            }
        )
        return harvest

    for cost_share in np.arange(0.30, 0.701, 0.05):
        for bid_share in np.arange(0.55, 0.801, 0.01):
            evaluate(cost_share, bid_share)
    frame = pd.DataFrame(records)
    best = frame.sort_values("gap_m3").iloc[0]
    # Refine around the best coarse point.
    for cost_share in np.arange(
        max(0.0, best["cost_share"] - 0.03), best["cost_share"] + 0.031, 0.005
    ):
        for bid_share in np.arange(
            max(0.0, best["bid_share"] - 0.015), best["bid_share"] + 0.0151, 0.001
        ):
            evaluate(cost_share, bid_share)
    frame = pd.DataFrame(records).drop_duplicates(["cost_share", "bid_share"])
    frame = frame.sort_values("gap_m3")
    frame.to_csv(OUT / "wtp_calibration_grid.csv", index=False)
    best = frame.iloc[0]
    payload = {
        "schema": "fresh.supply_chain.wtp_calibration.v1",
        "target_m3": TARGET,
        "cost_share": float(best["cost_share"]),
        "bid_share": float(best["bid_share"]),
        "harvest_m3": float(best["harvest_m3"]),
        "gap_m3": float(best["gap_m3"]),
        "gap_pct": float(best["gap_m3"] / TARGET * 100.0),
        "grid_points": int(len(frame)),
        "top10": frame.head(10).to_dict("records"),
    }
    (OUT / "wtp_calibration.json").write_text(json.dumps(payload, indent=2) + "\n")
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
