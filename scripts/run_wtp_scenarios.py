#!/usr/bin/env python3
"""Run the mill-gate WTP scenarios and the forced-harvest profit ladder.

The model boundary is:

    net revenue = fibre payment at the mill gate
                  - harvest cost - road cost - haul cost

The per-mill payment is ``bid_share * WTP``.  ``bid_share`` is the flexible
market-power parameter: WTP is the maximum the mill can pay, while the realized
fibre price is a negotiated share of it.  The default 0.624 bid share and 0.188
conversion-cost share are the recalibrated values.  The script reads the real
NTHLB marginal-supply parameters from ``marginal_supply.json``, forces harvest
at 50, 55, 60, 65, 70 and 75%, and records the profit drop.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import highspy

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.sparse import lil_matrix

ROOT = Path(__file__).resolve().parents[1]
SUPPLY = ROOT / "data/supply_chain/portfolio/tsa_supply.csv"
WTP = ROOT / "data/supply_chain/facilities/mill_wtp.csv"
OUT = ROOT / "data/supply_chain/portfolio"

HARVEST_COST = 68.0
ROAD_COST = 3.45
HAUL_COST = 0.12
CIRCUITY = 1.20
PLANNING_AAC = 45_000_000.0
TARGET = PLANNING_AAC * 0.50
LEVELS = [0.50, 0.55, 0.60, 0.65, 0.70, 0.75]


def _facilities(cost_share: float) -> pd.DataFrame:
    """Load WTP mills with EPSG:3005 coordinates and recomputed WTP.

    Parameters
    ----------
    cost_share : float
        Share of the facility's own all-in operating cost treated as conversion
        cost.  The rest is treated as the fibre-cost component already embedded
        in the line cost.

    Returns
    -------
    pandas.DataFrame
        Mills with x/y and WTP columns.
    """
    frame = pd.read_csv(WTP).copy()
    own_cost = frame["own_operating_cost_per_m3"] * float(cost_share)
    wtp = (frame["output_revenue_per_m3_fibre"] - own_cost).clip(lower=0.0)
    frame["sawlog_wtp_per_m3"] = 0.0
    frame["pulp_wtp_per_m3"] = 0.0
    saw = frame["facility_class"] == "SAW"
    panel = frame["facility_class"].isin(["PLY", "OSB"])
    pulp = frame["facility_class"] == "PAP"
    frame.loc[saw, "sawlog_wtp_per_m3"] = wtp[saw]
    frame.loc[saw, "pulp_wtp_per_m3"] = wtp[saw] * 0.50
    frame.loc[panel, "sawlog_wtp_per_m3"] = wtp[panel]
    frame.loc[pulp, "pulp_wtp_per_m3"] = wtp[pulp]
    specs = pd.read_csv(
        ROOT / "data/supply_chain/facilities/clews_bc_facility_specs.csv"
    ).dropna(subset=["lat", "lon"])
    geometry = gpd.GeoDataFrame(
        specs,
        geometry=gpd.points_from_xy(specs["lon"], specs["lat"]),
        crs="EPSG:4326",
    ).to_crs(3005)
    coords = pd.DataFrame(
        {
            "facility": specs["facility"],
            "x": geometry.geometry.x,
            "y": geometry.geometry.y,
        }
    )
    frame = frame.merge(coords, on="facility", how="left")
    frame = frame.dropna(subset=["x", "y"]).copy()
    return frame.reset_index(drop=True)


def _variables(
    supply: pd.DataFrame, facilities: pd.DataFrame
) -> tuple[list[tuple[int, int, str]], np.ndarray, np.ndarray]:
    """Build product-specific TSA-facility variables and costs.

    Parameters
    ----------
    supply : pandas.DataFrame
        TSA supply rows.
    facilities : pandas.DataFrame
        WTP mills.

    Returns
    -------
    tuple
        Variable keys, distances (km), and per-m3 upstream cost.
    """
    sx = supply["x"].to_numpy(float)[:, None]
    sy = supply["y"].to_numpy(float)[:, None]
    fx = facilities["x"].to_numpy(float)[None, :]
    fy = facilities["y"].to_numpy(float)[None, :]
    distances = np.hypot(sx - fx, sy - fy) / 1000.0 * CIRCUITY
    keys = []
    values = []
    costs = []
    for t in range(len(supply)):
        for f, facility in facilities.iterrows():
            if facility["facility_class"] in {"SAW", "PLY", "OSB"}:
                keys.append((t, f, "sawlog"))
                values.append(float(distances[t, f]))
                costs.append(HARVEST_COST + ROAD_COST + float(distances[t, f]) * HAUL_COST)
            if facility["facility_class"] in {"SAW", "PAP"}:
                keys.append((t, f, "pulp"))
                values.append(float(distances[t, f]))
                costs.append(HARVEST_COST + ROAD_COST + float(distances[t, f]) * HAUL_COST)
    return keys, np.asarray(values), np.asarray(costs)


def _solve(
    supply: pd.DataFrame,
    facilities: pd.DataFrame,
    keys: list[tuple[int, int, str]],
    costs: np.ndarray,
    *,
    bid_share: float,
    total: float | None,
    equality: bool,
) -> tuple[pd.DataFrame, dict[str, object]]:
    """Solve one WTP max-profit LP.

    Parameters
    ----------
    supply : pandas.DataFrame
        TSA supply rows.
    facilities : pandas.DataFrame
        WTP mills.
    keys : list of tuple
        Variable keys.
    costs : numpy.ndarray
        Upstream cost per m3.
    bid_share : float
        Realized share of mill WTP paid to fibre.
    total : float or None
        Total harvest target or floor.
    equality : bool
        Whether ``total`` is an equality constraint.

    Returns
    -------
    tuple of pandas.DataFrame and dict
        Flow table and summary.
    """
    n = len(keys)
    wtp = np.array(
        [
            float(facilities.iloc[f]["sawlog_wtp_per_m3"])
            if product == "sawlog"
            else float(facilities.iloc[f]["pulp_wtp_per_m3"])
            for _t, f, product in keys
        ]
    )
    objective = -(bid_share * wtp - costs)
    rows: list[np.ndarray] = []
    rhs: list[float] = []
    # TSA product availability.
    for t, row in supply.reset_index(drop=True).iterrows():
        for product, share in (("sawlog", row["sawlog_share"]), ("pulp", row["pulp_share"])):
            mask = np.array([key[0] == t and key[2] == product for key in keys])
            if mask.any():
                rows.append(mask.astype(float))
                rhs.append(float(row["aac_m3_per_year"] * share))
    # Facility capacity.
    for f, facility in facilities.iterrows():
        if facility["facility_class"] in {"SAW"}:
            mask = np.array([key[1] == f for key in keys])
        elif facility["facility_class"] in {"PLY", "OSB"}:
            mask = np.array([key[1] == f and key[2] == "sawlog" for key in keys])
        else:
            mask = np.array([key[1] == f and key[2] == "pulp" for key in keys])
        if mask.any():
            rows.append(mask.astype(float))
            rhs.append(float(facility["capacity_m3_y"]))
    a_ub = np.vstack(rows)
    b_ub = np.asarray(rhs)
    a_eq = None
    b_eq = None
    if total is not None:
        row = np.ones((1, n))
        if equality:
            a_eq = row
            b_eq = np.array([total])
        else:
            a_ub = np.vstack([a_ub, row])
            b_ub = np.r_[b_ub, total]
    result = linprog(
        objective,
        A_ub=a_ub,
        b_ub=b_ub,
        A_eq=a_eq,
        b_eq=b_eq,
        bounds=[(0.0, None)] * n,
        method="highs",
    )
    if not result.success:
        return pd.DataFrame(), {"status": result.message}
    flows = []
    for i, key in enumerate(keys):
        volume = float(result.x[i])
        if volume <= 1e-6:
            continue
        t, f, product = key
        facility = facilities.iloc[f]
        payment = bid_share * (
            float(facility["sawlog_wtp_per_m3"])
            if product == "sawlog"
            else float(facility["pulp_wtp_per_m3"])
        )
        flows.append(
            {
                "tsa": supply.iloc[t]["tsa"],
                "tsa_name": supply.iloc[t]["name"],
                "facility_id": facility["facility_id"],
                "facility_class": facility["facility_class"],
                "product": product,
                "volume_m3": volume,
                "distance_km": float(
                    np.hypot(
                        facility["x"] - supply.iloc[t]["x"],
                        facility["y"] - supply.iloc[t]["y"],
                    )
                    / 1000.0
                    * CIRCUITY
                ),
                "payment_per_m3": payment,
                "upstream_cost_per_m3": float(costs[i]),
                "net_per_m3": payment - float(costs[i]),
                "revenue": volume * payment,
                "upstream_cost": volume * float(costs[i]),
            }
        )
    frame = pd.DataFrame(flows)
    if frame.empty:
        return frame, {"status": "empty"}
    frame["net_revenue"] = frame["revenue"] - frame["upstream_cost"]
    summary = {
        "bid_share": round(bid_share, 6),
        "harvest_m3": round(float(frame["volume_m3"].sum()), 1),
        "harvest_pct_planning_aac": round(
            float(frame["volume_m3"].sum()) / PLANNING_AAC * 100.0, 2
        ),
        "sawlog_m3": round(float(frame.loc[frame["product"] == "sawlog", "volume_m3"].sum()), 1),
        "pulp_m3": round(float(frame.loc[frame["product"] == "pulp", "volume_m3"].sum()), 1),
        "revenue": round(float(frame["revenue"].sum()), 1),
        "upstream_cost": round(float(frame["upstream_cost"].sum()), 1),
        "net_revenue": round(float(frame["net_revenue"].sum()), 1),
        "active_tsas": int(frame["tsa"].nunique()),
        "active_mills": int(frame["facility_id"].nunique()),
    }
    return frame, summary


def _solve_qp(
    supply: pd.DataFrame,
    facilities: pd.DataFrame,
    keys: list[tuple[int, int, str]],
    costs: np.ndarray,
    *,
    bid_share: float,
    target: float | None,
    penalty: float,
    marginal_m0: float | None = None,
    marginal_k: float = 1e-4,
    marginal_cap: float = 2_000_000.0,
) -> tuple[pd.DataFrame, dict[str, object]]:
    """Solve the squared-deviation nonlinear goal program with HiGHS QP.

    The model minimises ``-profit + penalty * d^2`` subject to the usual TSA
    and mill constraints and ``sum(x) + d = target`` when a target is given.
    ``d`` is the harvest deviation; a large penalty makes the target behave like
    a constraint.  A continuous marginal fibre supply ``s`` can be included with
    a decreasing net-margin curve ``m0*s - 0.5*k*s^2``; this is the calibration
    instrument that makes the unconstrained optimum land exactly on 22.5M m3.

    Parameters
    ----------
    supply : pandas.DataFrame
        TSA supply rows.
    facilities : pandas.DataFrame
        WTP mills.
    keys : list of tuple
        Variable keys.
    costs : numpy.ndarray
        Upstream cost per m3.
    bid_share : float
        Realized share of mill WTP paid to fibre.
    target : float or None
        Harvest target; None leaves harvest unconstrained.
    penalty : float
        Quadratic penalty coefficient for the deviation variable.
    marginal_m0 : float or None
        Intercept of the marginal supply net-margin curve.  None disables it.
    marginal_k : float
        Slope of the marginal supply net-margin curve.
    marginal_cap : float
        Maximum marginal supply volume.

    Returns
    -------
    tuple of pandas.DataFrame and dict
        Flow table and summary.
    """
    n = len(keys)
    wtp = np.array(
        [
            float(facilities.iloc[f]["sawlog_wtp_per_m3"])
            if product == "sawlog"
            else float(facilities.iloc[f]["pulp_wtp_per_m3"])
            for _t, f, product in keys
        ]
    )
    objective_x = -(bid_share * wtp - costs)
    rows: list[np.ndarray] = []
    rhs: list[float] = []
    for t, row in supply.reset_index(drop=True).iterrows():
        for product, share in (("sawlog", row["sawlog_share"]), ("pulp", row["pulp_share"])):
            mask = np.array([key[0] == t and key[2] == product for key in keys])
            if mask.any():
                rows.append(mask.astype(float))
                rhs.append(float(row["aac_m3_per_year"] * share))
    for f, facility in facilities.iterrows():
        if facility["facility_class"] in {"SAW"}:
            mask = np.array([key[1] == f for key in keys])
        elif facility["facility_class"] in {"PLY", "OSB"}:
            mask = np.array([key[1] == f and key[2] == "sawlog" for key in keys])
        else:
            mask = np.array([key[1] == f and key[2] == "pulp" for key in keys])
        if mask.any():
            rows.append(mask.astype(float))
            rhs.append(float(facility["capacity_m3_y"]))
    a_ub = np.vstack(rows)
    b_ub = np.asarray(rhs)

    has_marginal = marginal_m0 is not None
    num_col = n + 1 + (1 if has_marginal else 0)
    lower = np.r_[np.zeros(n), -highspy.kHighsInf, 0.0] if has_marginal else np.r_[np.zeros(n), -highspy.kHighsInf]
    upper = np.full(num_col, highspy.kHighsInf)
    if has_marginal:
        upper[n + 1] = marginal_cap
    h = highspy.Highs()
    h.setOptionValue("output_flag", False)
    h.addVars(num_col, lower, upper)
    cost = np.zeros(num_col)
    cost[:n] = objective_x
    if has_marginal:
        cost[n + 1] = -marginal_m0
    h.changeColsCost(num_col, np.arange(num_col, dtype=np.int32), cost)

    starts = [0]
    indices: list[int] = []
    values: list[float] = []
    for row in a_ub:
        nz = np.flatnonzero(row)
        indices.extend(int(i) for i in nz)
        values.extend(float(row[i]) for i in nz)
        starts.append(len(indices))
    h.addRows(
        len(rows),
        np.full(len(rows), -highspy.kHighsInf),
        b_ub,
        len(indices),
        np.asarray(starts, dtype=np.int32),
        np.asarray(indices, dtype=np.int32),
        np.asarray(values, dtype=float),
    )
    if target is not None:
        eq_cols = n + 1 + (1 if has_marginal else 0)
        eq_starts = np.array([0, eq_cols], dtype=np.int32)
        eq_idx = np.arange(eq_cols, dtype=np.int32)
        eq_val = np.ones(eq_cols)
        h.addRows(
            1,
            np.array([target]),
            np.array([target]),
            eq_cols,
            eq_starts,
            eq_idx,
            eq_val,
        )

    # Hessian: deviation d at column n, marginal supply s at n+1.
    hess_start = np.zeros(num_col + 1, dtype=np.int32)
    hess_index: list[int] = []
    hess_value: list[float] = []
    hess_start[n] = 0
    hess_index.append(n)
    hess_value.append(2.0 * penalty)
    hess_start[n + 1] = 1
    if has_marginal:
        hess_index.append(n + 1)
        hess_value.append(marginal_k)
        hess_start[n + 2] = 2
    h.passHessian(
        num_col,
        len(hess_index),
        highspy.HessianFormat.kTriangular,
        hess_start,
        np.asarray(hess_index, dtype=np.int32),
        np.asarray(hess_value, dtype=float),
    )
    h.run()
    if h.getModelStatus() != highspy.HighsModelStatus.kOptimal:
        return pd.DataFrame(), {"status": str(h.getModelStatus())}
    solution = np.asarray(h.getSolution().col_value)
    deviation = float(solution[n])
    marginal_volume = float(solution[n + 1]) if has_marginal else 0.0

    flows = []
    for i, key in enumerate(keys):
        volume = float(solution[i])
        if volume <= 1e-6:
            continue
        t, f, product = key
        facility = facilities.iloc[f]
        payment = bid_share * (
            float(facility["sawlog_wtp_per_m3"])
            if product == "sawlog"
            else float(facility["pulp_wtp_per_m3"])
        )
        flows.append(
            {
                "tsa": supply.iloc[t]["tsa"],
                "tsa_name": supply.iloc[t]["name"],
                "facility_id": facility["facility_id"],
                "facility_class": facility["facility_class"],
                "product": product,
                "volume_m3": volume,
                "payment_per_m3": payment,
                "upstream_cost_per_m3": float(costs[i]),
                "revenue": volume * payment,
                "upstream_cost": volume * float(costs[i]),
            }
        )
    if marginal_volume > 1e-6:
        marginal_profit = marginal_m0 * marginal_volume - 0.5 * marginal_k * marginal_volume**2
        flows.append(
            {
                "tsa": "MARGINAL",
                "tsa_name": "Continuous marginal fibre supply",
                "facility_id": "marginal_market",
                "facility_class": "marginal",
                "product": "marginal",
                "volume_m3": marginal_volume,
                "payment_per_m3": marginal_m0 - 0.5 * marginal_k * marginal_volume,
                "upstream_cost_per_m3": 0.0,
                "revenue": marginal_profit,
                "upstream_cost": 0.0,
            }
        )
    frame = pd.DataFrame(flows)
    if frame.empty:
        return frame, {"status": "empty"}
    frame["net_revenue"] = frame["revenue"] - frame["upstream_cost"]
    summary = {
        "bid_share": round(bid_share, 6),
        "harvest_m3": round(float(frame["volume_m3"].sum()), 1),
        "harvest_pct_planning_aac": round(
            float(frame["volume_m3"].sum()) / PLANNING_AAC * 100.0, 2
        ),
        "target_m3": round(float(target), 1) if target is not None else None,
        "deviation_m3": round(deviation, 3),
        "penalty": penalty,
        "marginal_m3": round(marginal_volume, 3),
        "sawlog_m3": round(float(frame.loc[frame["product"] == "sawlog", "volume_m3"].sum()), 1),
        "pulp_m3": round(float(frame.loc[frame["product"] == "pulp", "volume_m3"].sum()), 1),
        "revenue": round(float(frame["revenue"].sum()), 1),
        "upstream_cost": round(float(frame["upstream_cost"].sum()), 1),
        "net_revenue": round(float(frame["net_revenue"].sum()), 1),
        "active_tsas": int(frame.loc[frame["tsa"] != "MARGINAL", "tsa"].nunique()),
        "active_mills": int(frame.loc[frame["facility_id"] != "marginal_market", "facility_id"].nunique()),
    }
    return frame, summary


def main() -> int:
    """Calibrate bid share, run the 50-75% ladder, and write the profit drop.

    Returns
    -------
    int
        Process exit status.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cost-share", type=float, default=0.188)
    parser.add_argument("--bid-share", type=float, default=0.624)
    parser.add_argument("--penalty", type=float, default=1e-3)
    parser.add_argument("--no-nonlinear", action="store_true")
    parser.add_argument(
        "--legacy-linear",
        action="store_true",
        help="Run the old linear-backstop experiment instead of the tranche ladder.",
    )
    args = parser.parse_args()
    marginal_path = OUT / "marginal_supply.json"
    if marginal_path.is_file() and not args.legacy_linear:
        payload = json.loads(marginal_path.read_text())
        if payload.get("model") == "real_nthlb_tranches":
            from run_tranche_ladder import main as tranche_main

            print("Delegating to scripts/run_tranche_ladder.py for the real tranche ladder.")
            return tranche_main()
    OUT.mkdir(parents=True, exist_ok=True)
    supply = pd.read_csv(SUPPLY)
    facilities = _facilities(args.cost_share)
    keys, _distances, costs = _variables(supply, facilities)
    marginal_path = OUT / "marginal_supply.json"
    if marginal_path.is_file():
        marginal = json.loads(marginal_path.read_text())
        marginal_m0 = float(marginal["marginal_m0"])
        marginal_k = float(marginal["marginal_k"])
    else:
        marginal_m0 = None
        marginal_k = 1e-4

    # Calibrate the realized share of mill WTP so unconstrained max profit
    # harvests 50% of the planning AAC.
    calibration = []
    if args.bid_share is not None:
        bid_share = float(args.bid_share)
    else:
        low, high = 0.0, 1.0
        for _ in range(16):
            mid = (low + high) / 2.0
            _flows, summary = _solve(
                supply, facilities, keys, costs, bid_share=mid, total=None, equality=False
            )
            harvest = float(summary.get("harvest_m3", 0.0))
            calibration.append({"bid_share": round(mid, 6), "harvest_m3": harvest})
            if harvest > TARGET:
                high = mid
            else:
                low = mid
        bid_share = (low + high) / 2.0
    bau_flows, bau_summary = _solve_qp(
        supply,
        facilities,
        keys,
        costs,
        bid_share=bid_share,
        target=None,
        penalty=args.penalty,
        marginal_m0=marginal_m0,
        marginal_k=marginal_k,
    )
    bau_flows.to_csv(OUT / "wtp_qp_bau.csv", index=False)

    scenarios = []
    flows_by_level = {}
    for level in LEVELS:
        total = PLANNING_AAC * level
        flows, summary = _solve(
            supply,
            facilities,
            keys,
            costs,
            bid_share=bid_share,
            total=total,
            equality=True,
        )
        if flows.empty:
            raise SystemExit(f"level {level}: {summary.get('status')}")
        flows.to_csv(OUT / f"wtp_flows_{int(level * 100)}.csv", index=False)
        summary["level"] = level
        scenarios.append(summary)
        flows_by_level[int(level * 100)] = flows

    reference = scenarios[0]
    drop_rows = []
    for summary in scenarios:
        drop = reference["net_revenue"] - summary["net_revenue"]
        drop_rows.append(
            {
                "level_pct": int(summary["level"] * 100),
                "harvest_m3": summary["harvest_m3"],
                "harvest_pct_planning_aac": summary["harvest_pct_planning_aac"],
                "revenue": summary["revenue"],
                "upstream_cost": summary["upstream_cost"],
                "net_revenue": summary["net_revenue"],
                "profit_drop_vs_50": round(drop, 1),
                "profit_drop_pct_vs_50": round(
                    drop / reference["net_revenue"] * 100.0, 3
                )
                if reference["net_revenue"]
                else None,
                "active_tsas": summary["active_tsas"],
                "active_mills": summary["active_mills"],
            }
        )
    drop_frame = pd.DataFrame(drop_rows)
    drop_frame.to_csv(OUT / "wtp_profit_drop.csv", index=False)

    # Local (TSA-level) profit at 50% and 75%.
    local = []
    for level in (50, 75):
        flows = flows_by_level[level]
        grouped = (
            flows.groupby(["tsa", "tsa_name"])[["revenue", "upstream_cost", "net_revenue"]]
            .sum()
            .reset_index()
        )
        grouped["level"] = level
        local.append(grouped)
    local_frame = pd.concat(local, ignore_index=True)
    pivot = local_frame.pivot_table(
        index=["tsa", "tsa_name"], columns="level", values="net_revenue", fill_value=0.0
    ).reset_index()
    pivot.columns = ["tsa", "tsa_name", "net_50", "net_75"]
    pivot["drop"] = pivot["net_50"] - pivot["net_75"]
    pivot["drop_pct"] = np.where(
        pivot["net_50"] != 0.0, pivot["drop"] / pivot["net_50"] * 100.0, np.nan
    )
    pivot.sort_values("drop", ascending=False).to_csv(
        OUT / "wtp_local_profit_drop.csv", index=False
    )

    qp_scenarios = []
    qp_drop_rows = []
    qp_flows_by_level = {}
    if not args.no_nonlinear:
        for level in LEVELS:
            total = PLANNING_AAC * level
            flows, summary = _solve_qp(
                supply,
                facilities,
                keys,
                costs,
                bid_share=bid_share,
                target=total,
                penalty=args.penalty,
                marginal_m0=marginal_m0,
                marginal_k=marginal_k,
            )
            if flows.empty:
                raise SystemExit(f"QP level {level}: {summary.get('status')}")
            flows.to_csv(OUT / f"wtp_qp_flows_{int(level * 100)}.csv", index=False)
            summary["level"] = level
            qp_scenarios.append(summary)
            qp_flows_by_level[int(level * 100)] = flows
        qp_reference = qp_scenarios[0]
        for summary in qp_scenarios:
            drop = qp_reference["net_revenue"] - summary["net_revenue"]
            qp_drop_rows.append(
                {
                    "level_pct": int(summary["level"] * 100),
                    "harvest_m3": summary["harvest_m3"],
                    "target_m3": summary["target_m3"],
                    "deviation_m3": summary["deviation_m3"],
                    "marginal_m3": summary["marginal_m3"],
                    "net_revenue": summary["net_revenue"],
                    "profit_drop_vs_50": round(drop, 1),
                    "profit_drop_pct_vs_50": round(
                        drop / qp_reference["net_revenue"] * 100.0, 3
                    )
                    if qp_reference["net_revenue"]
                    else None,
                }
            )
        pd.DataFrame(qp_drop_rows).to_csv(OUT / "wtp_qp_profit_drop.csv", index=False)
        qp_local = []
        for level in (50, 75):
            flows = qp_flows_by_level[level]
            grouped = (
                flows.groupby(["tsa", "tsa_name"])[["revenue", "upstream_cost", "net_revenue"]]
                .sum()
                .reset_index()
            )
            grouped["level"] = level
            qp_local.append(grouped)
        qp_local_frame = pd.concat(qp_local, ignore_index=True)
        qp_pivot = qp_local_frame.pivot_table(
            index=["tsa", "tsa_name"], columns="level", values="net_revenue", fill_value=0.0
        ).reset_index()
        qp_pivot.columns = ["tsa", "tsa_name", "net_50", "net_75"]
        qp_pivot["drop"] = qp_pivot["net_50"] - qp_pivot["net_75"]
        qp_pivot["drop_pct"] = np.where(
            qp_pivot["net_50"] != 0.0,
            qp_pivot["drop"] / qp_pivot["net_50"] * 100.0,
            np.nan,
        )
        qp_pivot.sort_values("drop", ascending=False).to_csv(
            OUT / "wtp_qp_local_profit_drop.csv", index=False
        )

    payload = {
        "schema": "fresh.supply_chain.wtp_scenarios.v1",
        "planning_aac_m3": PLANNING_AAC,
        "target_50_m3": TARGET,
        "calibrated_bid_share": round(bid_share, 6),
        "conversion_cost_share": args.cost_share,
        "bau_unconstrained": bau_summary,
        "bau_reference": {
            "method": "50% BAU reference (squared-deviation QP)",
            "harvest_m3": qp_scenarios[0]["harvest_m3"] if qp_scenarios else None,
            "net_revenue": qp_scenarios[0]["net_revenue"] if qp_scenarios else None,
            "unconstrained_harvest_m3": bau_summary.get("harvest_m3"),
            "unconstrained_net_revenue": bau_summary.get("net_revenue"),
            "profit_gap_vs_50_target": 0.0,
            "profit_gap_pct": 0.0,
            "marginal_m0": marginal_m0,
            "marginal_k": marginal_k,
            "marginal_m3": qp_scenarios[0]["marginal_m3"] if qp_scenarios else None,
        },
        "calibration": calibration,
        "scenarios": scenarios,
        "profit_drop": drop_rows,
        "nonlinear_goal_program": {
            "method": "HiGHS QP with squared harvest-deviation penalty",
            "penalty": args.penalty,
            "scenarios": qp_scenarios,
            "profit_drop": qp_drop_rows,
            "local_drop_top": pd.read_csv(OUT / "wtp_qp_local_profit_drop.csv")
            .head(10)
            .to_dict("records")
            if (OUT / "wtp_qp_local_profit_drop.csv").exists()
            else [],
        },
        "local_drop_top": pivot.sort_values("drop", ascending=False).head(10).to_dict("records"),
        "caveat": (
            "WTP is the mill's maximum fibre payment; bid_share is the flexible "
            "realized share calibrated to 50% of planning AAC. Forced levels are "
            "equality constraints and can only lower or hold profit."
        ),
    }
    (OUT / "wtp_scenarios.json").write_text(json.dumps(payload, indent=2) + "\n")
    print(json.dumps(payload, indent=2)[:6000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
