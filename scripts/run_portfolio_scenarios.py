#!/usr/bin/env python3
"""Run the provincial industrial-licensee scenarios.

Three transport LPs share the same TSA supply, CLEWs mill capacities, log-sort
prices, and haul/road/harvest costs:

``min_cost``
    Meet the calibrated 50%-of-AAC harvest target at minimum delivered cost.
``max_profit``
    Maximise net revenue subject only to AAC and mill-capacity limits.
``max_profit_calibrated``
    Maximise net revenue with total harvest capped at the same 50%-of-AAC
    target, the observed-behaviour calibration case.

A TSA-facility variable is a **total harvested volume**.  The TSA's sawlog and
pulp shares are fixed, so both sorts are produced together; the LP chooses where
the volume is processed, not whether to leave the pulp behind.  The 50% target
is the 30M/60M realized-to-AAC ratio applied to the 44.37M m3/yr sum of the 35
portal TSAs plus the published TSA 46/47 GBR benchmarks.
"""

from __future__ import annotations

import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.sparse import lil_matrix

ROOT = Path(__file__).resolve().parents[1]
SUPPLY = ROOT / "data/supply_chain/portfolio/tsa_supply.csv"
FACILITIES = ROOT / "data/supply_chain/facilities/clews_bc_facility_specs.csv"
OUT = ROOT / "data/supply_chain/portfolio"

HARVEST_COST_PER_M3 = 68.0
ROAD_COST_PER_M3 = 3.45
HAUL_COST_PER_M3_KM = 0.12
CIRCUITY = 1.20
SAWLOG_PRICE = 95.0
PULP_PRICE = 45.0
TARGET_FRACTION = 0.50
TARGET_AAC_M3 = 45_000_000.0
PULP_M3_PER_BDMT = 1.0


def _facilities() -> pd.DataFrame:
    """Load placed CLEWs facilities and convert coordinates to EPSG:3005.

    Returns
    -------
    pandas.DataFrame
        Facilities with x/y, class, and capacity columns.
    """
    frame = pd.read_csv(FACILITIES).dropna(subset=["lat", "lon"]).copy()
    geometry = gpd.GeoDataFrame(
        frame,
        geometry=gpd.points_from_xy(frame["lon"], frame["lat"]),
        crs="EPSG:4326",
    ).to_crs(3005)
    frame["x"] = geometry.geometry.x
    frame["y"] = geometry.geometry.y
    frame["sawlog_capacity_m3_y"] = np.where(
        frame["facility_class"].isin(["SAW", "PLY", "OSB"]),
        frame["log_infeed_m3_y"].clip(lower=0.0),
        0.0,
    )
    frame["pulp_capacity_m3_y"] = np.where(
        frame["facility_class"] == "PAP",
        frame["chip_infeed_bdmt_y"].clip(lower=0.0) * PULP_M3_PER_BDMT,
        0.0,
    )
    return frame[
        frame["facility_class"].isin(["SAW", "PLY", "OSB", "PAP"])
    ].reset_index(drop=True)


def _variables(
    supply: pd.DataFrame, facilities: pd.DataFrame
) -> tuple[list[tuple[int, int]], np.ndarray]:
    """Enumerate one total-harvest variable per TSA-facility pair.

    Parameters
    ----------
    supply : pandas.DataFrame
        TSA supply rows.
    facilities : pandas.DataFrame
        Facility rows.

    Returns
    -------
    tuple of list and numpy.ndarray
        Variable keys and the distance for each key.
    """
    sx = supply["x"].to_numpy(float)[:, None]
    sy = supply["y"].to_numpy(float)[:, None]
    fx = facilities["x"].to_numpy(float)[None, :]
    fy = facilities["y"].to_numpy(float)[None, :]
    distances = np.hypot(sx - fx, sy - fy) / 1000.0 * CIRCUITY
    keys = [(t, f) for t in range(len(supply)) for f in range(len(facilities))]
    values = np.array([distances[t, f] for t, f in keys], dtype=float)
    return keys, values


def _solve(
    supply: pd.DataFrame,
    facilities: pd.DataFrame,
    keys: list[tuple[int, int]],
    distances: np.ndarray,
    *,
    mode: str,
    target: float | None,
) -> tuple[pd.DataFrame, dict[str, object]]:
    """Solve one total-harvest transport LP.

    Parameters
    ----------
    supply : pandas.DataFrame
        TSA supply rows.
    facilities : pandas.DataFrame
        Facility rows.
    keys : list of tuple
        Variable keys.
    distances : numpy.ndarray
        Variable distances in kilometres.
    mode : str
        ``min_cost``, ``max_profit``, or ``max_profit_calibrated``.
    target : float or None
        Total harvest target or cap.

    Returns
    -------
    tuple of pandas.DataFrame and dict
        Flow table and summary.
    """
    n = len(keys)
    sawlog_share = supply["sawlog_share"].to_numpy(float)
    pulp_share = supply["pulp_share"].to_numpy(float)
    aac = supply["aac_m3_per_year"].to_numpy(float)
    cost = HARVEST_COST_PER_M3 + ROAD_COST_PER_M3 + distances * HAUL_COST_PER_M3_KM
    weighted_price = np.array(
        [sawlog_share[t] * SAWLOG_PRICE + pulp_share[t] * PULP_PRICE for t, _f in keys]
    )
    objective = cost if mode == "min_cost" else -(weighted_price - cost)

    rows: list[dict[int, float]] = []
    rhs: list[float] = []

    # TSA AAC.
    for t in range(len(supply)):
        rows.append({i: 1.0 for i, key in enumerate(keys) if key[0] == t})
        rhs.append(float(aac[t]))

    # Facility capacity.
    for f, facility in facilities.iterrows():
        row_map: dict[int, float] = {}
        for i, key in enumerate(keys):
            if key[1] != f:
                continue
            t = key[0]
            if facility["facility_class"] == "SAW":
                row_map[i] = 1.0
            elif facility["facility_class"] in {"PLY", "OSB"}:
                row_map[i] = sawlog_share[t]
            elif facility["facility_class"] == "PAP":
                row_map[i] = pulp_share[t]
        rows.append(row_map)
        rhs.append(
            float(
                facility["pulp_capacity_m3_y"]
                if facility["facility_class"] == "PAP"
                else facility["sawlog_capacity_m3_y"]
            )
        )

    a_ub = lil_matrix((len(rows), n), dtype=float)
    for r, row_map in enumerate(rows):
        for i, value in row_map.items():
            a_ub[r, i] = value
    a_ub = a_ub.tocsr()

    a_eq = None
    b_eq = None
    if mode in {"min_cost", "max_profit_calibrated"} and target is not None:
        a_eq = lil_matrix((1, n), dtype=float)
        a_eq[0, :] = 1.0
        a_eq = a_eq.tocsr()
        b_eq = np.array([target])

    result = linprog(
        objective,
        A_ub=a_ub,
        b_ub=np.asarray(rhs),
        A_eq=a_eq,
        b_eq=b_eq,
        bounds=[(0.0, None)] * n,
        method="highs",
    )
    if not result.success:
        raise SystemExit(f"{mode}: LP failed: {result.message}")

    flows: list[dict[str, object]] = []
    for i, key in enumerate(keys):
        total_volume = float(result.x[i])
        if total_volume <= 1e-6:
            continue
        t, f = key
        row = supply.iloc[t]
        facility = facilities.iloc[f]
        distance = float(distances[i])
        for product, share, price in (
            ("sawlog", float(row["sawlog_share"]), SAWLOG_PRICE),
            ("pulp", float(row["pulp_share"]), PULP_PRICE),
        ):
            volume = total_volume * share
            if volume <= 1e-6:
                continue
            flows.append(
                {
                    "tsa": row["tsa"],
                    "tsa_name": row["name"],
                    "facility_id": f"mill_{facility['facility']}",
                    "facility_class": facility["facility_class"],
                    "product": product,
                    "volume_m3": volume,
                    "distance_km": distance,
                    "harvest_cost": volume * HARVEST_COST_PER_M3,
                    "road_cost": volume * ROAD_COST_PER_M3,
                    "haul_cost": volume * distance * HAUL_COST_PER_M3_KM,
                    "revenue": volume * price,
                }
            )
    frame = pd.DataFrame(flows)
    if frame.empty:
        raise SystemExit(f"{mode}: empty solution")
    frame["total_cost"] = frame[["harvest_cost", "road_cost", "haul_cost"]].sum(axis=1)
    frame["net_revenue"] = frame["revenue"] - frame["total_cost"]
    summary = {
        "mode": mode,
        "solver": "highs",
        "status": result.message,
        "objective": float(result.fun),
        "harvest_m3": round(float(frame["volume_m3"].sum()), 1),
        "sawlog_m3": round(float(frame.loc[frame["product"] == "sawlog", "volume_m3"].sum()), 1),
        "pulp_m3": round(float(frame.loc[frame["product"] == "pulp", "volume_m3"].sum()), 1),
        "harvest_cost": round(float(frame["harvest_cost"].sum()), 1),
        "road_cost": round(float(frame["road_cost"].sum()), 1),
        "haul_cost": round(float(frame["haul_cost"].sum()), 1),
        "total_cost": round(float(frame["total_cost"].sum()), 1),
        "revenue": round(float(frame["revenue"].sum()), 1),
        "net_revenue": round(float(frame["net_revenue"].sum()), 1),
        "active_tsas": int(frame["tsa"].nunique()),
        "active_facilities": int(frame["facility_id"].nunique()),
        "target_m3": round(float(target), 1) if target is not None else None,
    }
    return frame, summary


def main() -> int:
    """Build and solve the three portfolio scenarios.

    Returns
    -------
    int
        Process exit status.
    """
    OUT.mkdir(parents=True, exist_ok=True)
    supply = pd.read_csv(SUPPLY)
    facilities = _facilities()
    keys, distances = _variables(supply, facilities)
    target = TARGET_AAC_M3 * TARGET_FRACTION

    summaries = []
    for mode, target_value in (
        ("min_cost", target),
        ("max_profit", None),
        ("max_profit_calibrated", target),
    ):
        flows, summary = _solve(
            supply, facilities, keys, distances, mode=mode, target=target_value
        )
        flows.to_csv(OUT / f"portfolio_{mode}_flows.csv", index=False)
        summaries.append(summary)

    comparison = {
        "schema": "fresh.supply_chain.portfolio_scenarios.v1",
        "aac_m3_per_year": round(float(supply["aac_m3_per_year"].sum()), 1),
        "planning_aac_m3_per_year": TARGET_AAC_M3,
        "target_fraction": TARGET_FRACTION,
        "target_m3_per_year": round(target, 1),
        "scenarios": summaries,
        "inputs": {
            "supply": str(SUPPLY.relative_to(ROOT)),
            "facilities": str(FACILITIES.relative_to(ROOT)),
            "harvest_cost_per_m3": HARVEST_COST_PER_M3,
            "road_cost_per_m3": ROAD_COST_PER_M3,
            "haul_cost_per_m3_km": HAUL_COST_PER_M3_KM,
            "circuity": CIRCUITY,
            "sawlog_price_per_m3": SAWLOG_PRICE,
            "pulp_price_per_m3": PULP_PRICE,
        },
    }
    (OUT / "portfolio_scenarios.json").write_text(json.dumps(comparison, indent=2) + "\n")
    print(json.dumps(comparison, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
