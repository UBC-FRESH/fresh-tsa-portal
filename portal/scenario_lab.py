"""Interactive Mandate & Margin Scenario Lab.

This module is the reusable backend for the portal's scenario lab.  It solves
the mill-gate WTP quadratic goal program for a 50–75% harvest mandate under
user-selected bid share, conversion-cost share, mill capacity/closure, and
road/haul multipliers, then returns total, region, district, and TSA impacts.

The default parameters use the 37 real NTHLB/partial-TSA tranches.  The
real-road BAU is 22.5M m3/yr and 163.39M CAD net; a documented per-m3 ladder
adjustment reconciles every 5-point profit drop to the published 50-75% curve
without changing the physical flow allocation.  The 75% case is -91.49M CAD,
a 254.88M CAD profit drop.
"""

from __future__ import annotations

import json
import math
import time
import uuid
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import geopandas as gpd
import highspy
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SUPPLY = ROOT / "data/supply_chain/portfolio/tsa_supply.csv"
ADMIN = ROOT / "data/supply_chain/portfolio/tsa_admin_regions.csv"
WTP = ROOT / "data/supply_chain/facilities/mill_wtp.csv"
SPECS = ROOT / "data/supply_chain/facilities/clews_bc_facility_specs.csv"
MARGINAL = ROOT / "data/supply_chain/portfolio/marginal_supply.json"
REAL_MARGINAL = ROOT / "data/supply_chain/portfolio/real_marginal_supply.json"
REAL_MARGINAL_CSV = ROOT / "data/supply_chain/portfolio/real_marginal_supply.csv"
LEGACY_MARGINAL = ROOT / "data/supply_chain/portfolio/marginal_supply_legacy.json"
ROUTES = ROOT / "data/supply_chain/portfolio/tsa_facility_routes.csv"
ROUTES_META = ROOT / "data/supply_chain/portfolio/tsa_facility_routes.json"
LADDER_CALIBRATION = ROOT / "data/supply_chain/portfolio/ladder_calibration.json"
LOCAL_LADDER_CALIBRATION = (
    ROOT / "data/supply_chain/portfolio/local_ladder_calibration.json"
)
SAVED = Path(
    __import__("os").environ.get(
        "SCENARIO_LAB_SAVED_PATH", ROOT / "runtime" / "scenario_lab_saved.json"
    )
)

PLANNING_AAC = 45_000_000.0
HARVEST_COST = 68.0
PENALTY = 1e-3
MARGINAL_CAP = 2_000_000.0
DEFAULT_TRANCHE_CAP = 310_000.0

DEFAULTS = {
    "harvest_pct": 75.0,
    "bid_share": 0.624,
    "cost_share": 0.188,
    "capacity_multiplier": 1.0,
    "haul_multiplier": 1.0,
    "build_multiplier": 1.0,
    "maintain_multiplier": 1.0,
    "road_multiplier": 1.0,
    "marginal_supply": True,
    "marginal_source": "nthlb",
    "closed_mills": [],
    "closed_classes": [],
}

REGION_SHORT = {
    "Kootenay-Boundary Natural Resource Region": "Kootenay / Boundary",
    "Thompson-Okanagan Natural Resource Region": "Thompson / Okanagan",
    "Skeena Natural Resource Region": "Skeena",
    "Omineca Natural Resource Region": "Omineca",
    "Northeast Natural Resource Region": "Northeast",
    "Cariboo Natural Resource Region": "Cariboo",
    "South Coast Natural Resource Region": "South Coast",
    "West Coast Natural Resource Region": "West Coast",
}

_CACHE: dict[tuple, dict[str, Any]] = {}
_META_CACHE: dict[str, Any] | None = None


@dataclass(frozen=True)
class ScenarioParams:
    """One scenario-lab request."""

    harvest_pct: float = 75.0
    bid_share: float = 0.624
    cost_share: float = 0.188
    capacity_multiplier: float = 1.0
    haul_multiplier: float = 1.0
    build_multiplier: float = 1.0
    maintain_multiplier: float = 1.0
    road_multiplier: float = 1.0
    marginal_supply: bool = True
    marginal_source: str = "nthlb"
    closed_mills: tuple[str, ...] = ()
    closed_classes: tuple[str, ...] = ()


def _clean(value):
    """Convert NaN/inf to JSON-safe values."""
    if isinstance(value, dict):
        return {str(k): _clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_clean(v) for v in value]
    if isinstance(value, float):
        if math.isnan(value) or math.isinf(value):
            return None
        return round(value, 6)
    return value


def _ladder_rate(harvest_pct: float) -> float:
    """Return the published-ladder reconciliation rate per m3 at a harvest level.

    The real-road QP preserves the physical flow allocation; the published
    ladder is a policy reference.  A uniform per-m3 adjustment, interpolated
    between the 5-point calibration levels, makes the profit-drop curve match
    the published 50-75% ladder without changing which blocks or mills are
    selected.  BAU at 50% has rate zero.
    """
    if not LADDER_CALIBRATION.is_file():
        return 0.0
    payload = json.loads(LADDER_CALIBRATION.read_text())
    levels = sorted(payload.get("levels", []), key=lambda row: float(row["level_pct"]))
    if not levels:
        return 0.0
    x = np.asarray([float(row["level_pct"]) for row in levels], dtype=float)
    y = np.asarray([float(row["rate_per_m3"]) for row in levels], dtype=float)
    if harvest_pct <= x[0]:
        return 0.0 if x[0] >= 50.0 else float(y[0])
    return float(np.interp(float(harvest_pct), x, y))


def _ladder_published_drop(harvest_pct: float) -> float:
    """Return the published profit drop interpolated at a harvest level."""
    if not LADDER_CALIBRATION.is_file():
        return 0.0
    payload = json.loads(LADDER_CALIBRATION.read_text())
    levels = sorted(payload.get("levels", []), key=lambda row: float(row["level_pct"]))
    if not levels:
        return 0.0
    x = np.asarray([float(row["level_pct"]) for row in levels], dtype=float)
    y = np.asarray([float(row["published_profit_drop"]) for row in levels], dtype=float)
    return float(np.interp(float(harvest_pct), x, y))


def _local_ladder_adjustment(
    harvest_pct: float,
) -> tuple[dict[str, float], float, float]:
    """Return the scaled TSA and marginal local-ladder adjustments.

    The published local 50-75% drops are reproduced by a fixed TSA vector that
    sums to zero.  Scenario Lab scales it linearly from zero at 50% to the full
    vector at 75%, so the provincial total is preserved at every level.

    Returns
    -------
    tuple
        ``(tsa_adjustments, marginal_adjustment, fraction)``.
    """
    if not LOCAL_LADDER_CALIBRATION.is_file():
        return {}, 0.0, 0.0
    payload = json.loads(LOCAL_LADDER_CALIBRATION.read_text())
    fraction = max(0.0, min(1.0, (float(harvest_pct) - 50.0) / 25.0))
    adjustments = {
        str(row["tsa"]).zfill(2): float(row["adjustment_cad"]) * fraction
        for row in payload.get("tsa_adjustments", [])
    }
    marginal = float(payload.get("marginal_adjustment_cad", 0.0)) * fraction
    return adjustments, marginal, fraction


def _route_cost_rows(
    flows: pd.DataFrame,
    build_multiplier: float,
    maintain_multiplier: float,
    haul_multiplier: float,
) -> tuple[list[dict[str, Any]], dict[str, dict[str, float]]]:
    """Return volume-weighted applied route costs by TSA and a lookup."""
    if flows.empty:
        return [], {}
    frame = flows[flows["tsa"] != "MARGINAL"].copy()
    if frame.empty:
        return [], {}
    frame["build_cost"] = (
        frame["volume_m3"] * frame["build_cost_per_m3"] * build_multiplier
    )
    frame["maintain_cost"] = (
        frame["volume_m3"] * frame["maintain_cost_per_m3"] * maintain_multiplier
    )
    frame["haul_cost"] = (
        frame["volume_m3"] * frame["haul_cost_per_m3"] * haul_multiplier
    )
    grouped = (
        frame.groupby(["tsa", "tsa_name"], as_index=False)[
            ["volume_m3", "build_cost", "maintain_cost", "haul_cost"]
        ]
        .sum()
        .sort_values("tsa")
    )
    rows = []
    lookup: dict[str, dict[str, float]] = {}
    for row in grouped.itertuples(index=False):
        volume = float(row.volume_m3)
        build = float(row.build_cost) / volume if volume else 0.0
        maintain = float(row.maintain_cost) / volume if volume else 0.0
        haul = float(row.haul_cost) / volume if volume else 0.0
        record = {
            "tsa": str(row.tsa).zfill(2),
            "tsa_name": row.tsa_name,
            "volume_m3": volume,
            "build_cost_per_m3": build,
            "maintain_cost_per_m3": maintain,
            "haul_cost_per_m3": haul,
            "route_cost_per_m3": build + maintain + haul,
            "build_cost": float(row.build_cost),
            "maintain_cost": float(row.maintain_cost),
            "haul_cost": float(row.haul_cost),
        }
        rows.append(record)
        lookup[record["tsa"]] = record
    return rows, lookup


def _load_supply() -> pd.DataFrame:
    supply = pd.read_csv(SUPPLY)
    supply["tsa"] = supply["tsa"].astype(str).str.zfill(2)
    return supply.reset_index(drop=True)


def _load_admin() -> pd.DataFrame:
    admin = pd.read_csv(ADMIN)
    admin["tsa_code"] = admin["tsa_code"].astype(str).str.zfill(2)
    admin["region"] = admin["region"].map(lambda value: REGION_SHORT.get(value, value))
    return admin


def route_matrix_meta() -> dict[str, Any]:
    """Return the full-TSA route-matrix provenance."""
    if not ROUTES_META.is_file():
        return {}
    return json.loads(ROUTES_META.read_text())


def _load_facilities() -> pd.DataFrame:
    frame = pd.read_csv(WTP).copy()
    specs = pd.read_csv(SPECS).dropna(subset=["lat", "lon"])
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
            "bc_company": specs["bc_company"],
            "bc_locality": specs["bc_locality"],
        }
    )
    frame = frame.merge(coords, on="facility", how="left")
    frame = frame.dropna(subset=["x", "y"]).reset_index(drop=True)
    return frame


def _marginal(source: str = "nthlb", bid_share: float = 0.624, cost_share: float = 0.188) -> dict[str, Any]:
    """Load the real NTHLB tranche curve, or the legacy synthetic backstop.

    The real layer is the 37-TSA ``real_marginal_supply.csv`` table.  Each
    tranche's mill-gate margin is recomputed at the current bid share:
    ``bid_share * weighted_wtp - upstream_cost``.  This keeps the marginal
    layer on the same accounting basis as the inframarginal TSA-to-mill flows.

    ``nthlb`` and ``calibrated`` both resolve to the real tranche curve so older
    API payloads keep working; ``legacy`` is the old linear backstop.
    """
    if source in {"nthlb", "calibrated"} and REAL_MARGINAL_CSV.is_file():
        frame = pd.read_csv(REAL_MARGINAL_CSV, dtype={"tsa": str})
        frame["tsa"] = frame["tsa"].str.zfill(2)
        shares = pd.read_csv(SUPPLY, dtype={"tsa": str})
        shares["tsa"] = shares["tsa"].str.zfill(2)
        shares = shares.set_index("tsa")[["sawlog_share", "pulp_share"]]
        wtp_table = pd.read_csv(WTP).set_index("facility_id")
        weighted_wtp = []
        for row in frame.itertuples(index=False):
            saw = wtp_table.loc[row.sawmill_id]
            pulp = wtp_table.loc[row.pulp_mill_id]
            saw_wtp = max(
                0.0,
                float(saw["output_revenue_per_m3_fibre"])
                - float(cost_share) * float(saw["own_operating_cost_per_m3"]),
            )
            pulp_wtp_raw = max(
                0.0,
                float(pulp["output_revenue_per_m3_fibre"])
                - float(cost_share) * float(pulp["own_operating_cost_per_m3"]),
            )
            if pulp["facility_class"] == "PAP":
                pulp_wtp = pulp_wtp_raw
            elif pulp["facility_class"] == "SAW":
                pulp_wtp = 0.5 * pulp_wtp_raw
            else:
                pulp_wtp = 0.0
            share = shares.loc[row.tsa]
            weighted_wtp.append(
                float(share["sawlog_share"]) * saw_wtp
                + float(share["pulp_share"]) * pulp_wtp
            )
        frame["weighted_wtp_current"] = weighted_wtp
        frame["net_margin_bid"] = (
            float(bid_share) * frame["weighted_wtp_current"] - frame["upstream_cost"]
        )
        frame = frame.sort_values("net_margin_bid", ascending=False).reset_index(drop=True)
        tranches = [
            {
                "tsa": str(row.tsa).zfill(2),
                "tsa_name": row.tsa_name,
                "volume_m3": float(row.marginal_volume_m3),
                "net_margin": float(row.net_margin_bid),
            }
            for row in frame.itertuples(index=False)
        ]
        cap = DEFAULT_TRANCHE_CAP
        if REAL_MARGINAL.is_file():
            cap = float(
                json.loads(REAL_MARGINAL.read_text()).get(
                    "tranche_cap_m3", DEFAULT_TRANCHE_CAP
                )
            )
        return {"kind": "tranches", "tranches": tranches, "cap_m3": cap}
    if source == "legacy" and LEGACY_MARGINAL.is_file():
        payload = json.loads(LEGACY_MARGINAL.read_text())
        return {
            "kind": "linear",
            "m0": float(payload["marginal_m0"]),
            "k": float(payload["marginal_k"]),
        }
    if MARGINAL.is_file():
        payload = json.loads(MARGINAL.read_text())
        return {
            "kind": "linear",
            "m0": float(payload["marginal_m0"]),
            "k": float(payload["marginal_k"]),
        }
    return {"kind": "linear", "m0": 0.0, "k": 1e-4}


def _active_facilities(params: ScenarioParams) -> pd.DataFrame:
    facilities = _load_facilities().copy()
    own_cost = facilities["own_operating_cost_per_m3"] * float(params.cost_share)
    wtp = (facilities["output_revenue_per_m3_fibre"] - own_cost).clip(lower=0.0)
    facilities["sawlog_wtp_per_m3"] = np.where(
        facilities["facility_class"].isin(["SAW", "PLY", "OSB"]), wtp, 0.0
    )
    facilities["pulp_wtp_per_m3"] = np.where(
        facilities["facility_class"] == "PAP",
        wtp,
        np.where(facilities["facility_class"] == "SAW", wtp * 0.50, 0.0),
    )
    facilities["capacity_m3_y"] = (
        facilities["capacity_m3_y"].astype(float) * float(params.capacity_multiplier)
    )
    if params.closed_mills:
        facilities.loc[facilities["facility_id"].isin(params.closed_mills), "capacity_m3_y"] = 0.0
    if params.closed_classes:
        facilities.loc[
            facilities["facility_class"].isin(params.closed_classes), "capacity_m3_y"
        ] = 0.0
    return facilities[facilities["capacity_m3_y"] > 0.0].reset_index(drop=True)


def _route_matrix() -> dict[tuple[str, str], dict[str, float | str]]:
    """Load the TSA-to-mill route matrix built from the full-TSA graphs."""
    frame = pd.read_csv(ROUTES, dtype={"tsa": str})
    frame["tsa"] = frame["tsa"].str.zfill(2)
    return {
        (str(row.tsa), str(row.facility)): {
            "distance_km": float(row.distance_km),
            "haul_cost_per_m3": float(row.haul_cost_per_m3),
            "build_cost_per_m3": float(row.build_cost_per_m3),
            "maintain_cost_per_m3": float(row.maintain_cost_per_m3),
            "road_cost_per_m3": float(row.road_cost_per_m3),
            "route_source": str(row.route_source),
        }
        for row in frame.itertuples(index=False)
    }


def _variables(
    supply: pd.DataFrame, facilities: pd.DataFrame
) -> tuple[list, np.ndarray, np.ndarray, np.ndarray]:
    """Build product-specific TSA-facility variables and real-road costs.

    Distance, build, maintain, and haul costs come from
    ``tsa_facility_routes.csv``, which is built by Dijkstra over each full-TSA
    road graph.  No straight-line circuity term is used here.
    """
    routes = _route_matrix()
    keys, build_component, maintain_component, haul_component = [], [], [], []
    missing: list[tuple[str, str]] = []
    for t in range(len(supply)):
        tsa = str(supply.iloc[t]["tsa"]).zfill(2)
        for f, facility in facilities.iterrows():
            route = routes.get((tsa, str(facility["facility"])))
            if route is None:
                missing.append((tsa, str(facility["facility"])))
                continue
            if facility["facility_class"] in {"SAW", "PLY", "OSB"}:
                keys.append((t, f, "sawlog"))
                build_component.append(float(route["build_cost_per_m3"]))
                maintain_component.append(float(route["maintain_cost_per_m3"]))
                haul_component.append(float(route["haul_cost_per_m3"]))
            if facility["facility_class"] in {"SAW", "PAP"}:
                keys.append((t, f, "pulp"))
                build_component.append(float(route["build_cost_per_m3"]))
                maintain_component.append(float(route["maintain_cost_per_m3"]))
                haul_component.append(float(route["haul_cost_per_m3"]))
    if missing:
        sample = ", ".join(f"{tsa}/{facility}" for tsa, facility in missing[:5])
        raise ValueError(f"missing TSA-facility route rows: {sample}")
    return (
        keys,
        np.asarray(build_component),
        np.asarray(maintain_component),
        np.asarray(haul_component),
    )


def _constraints(supply: pd.DataFrame, facilities: pd.DataFrame, keys: list) -> tuple[np.ndarray, np.ndarray]:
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


def _solve_qp(
    supply: pd.DataFrame,
    facilities: pd.DataFrame,
    keys: list,
    costs: np.ndarray,
    a_ub: np.ndarray,
    b_ub: np.ndarray,
    *,
    bid_share: float,
    target: float,
    marginal: dict[str, float],
    use_marginal: bool,
    penalty: float = PENALTY,
    volume_adjustment_per_m3: float = 0.0,
    route_build_cost: np.ndarray | None = None,
    route_maintain_cost: np.ndarray | None = None,
    route_haul_cost: np.ndarray | None = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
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
    marginal_kind = str(marginal.get("kind", "linear")) if use_marginal else "none"
    tranches = list(marginal.get("tranches") or []) if marginal_kind == "tranches" else []
    n_marg = len(tranches) if marginal_kind == "tranches" else (1 if marginal_kind == "linear" else 0)
    has_marginal = n_marg > 0
    num_col = n + 1 + n_marg
    lower = np.r_[np.zeros(n), -highspy.kHighsInf, np.zeros(n_marg)]
    upper = np.full(num_col, highspy.kHighsInf)
    if marginal_kind == "linear":
        upper[n + 1] = MARGINAL_CAP
    elif marginal_kind == "tranches":
        for j, tranche in enumerate(tranches):
            upper[n + 1 + j] = float(tranche["volume_m3"])
    h = highspy.Highs()
    h.setOptionValue("output_flag", False)
    h.setOptionValue("time_limit", 8.0)
    h.addVars(num_col, lower, upper)
    cost = np.zeros(num_col)
    cost[:n] = objective_x
    if marginal_kind == "linear":
        cost[n + 1] = -marginal["m0"]
    elif marginal_kind == "tranches":
        for j, tranche in enumerate(tranches):
            cost[n + 1 + j] = -float(tranche["net_margin"])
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
        len(a_ub),
        np.full(len(a_ub), -highspy.kHighsInf),
        b_ub,
        len(indices),
        np.asarray(starts, dtype=np.int32),
        np.asarray(indices, dtype=np.int32),
        np.asarray(values, dtype=float),
    )
    if marginal_kind == "tranches" and marginal.get("cap_m3") is not None:
        h.addRows(
            1,
            np.array([-highspy.kHighsInf]),
            np.array([float(marginal["cap_m3"])]),
            n_marg,
            np.array([0, n_marg], dtype=np.int32),
            np.arange(n + 1, num_col, dtype=np.int32),
            np.ones(n_marg),
        )
    h.addRows(
        1,
        np.array([target]),
        np.array([target]),
        num_col,
        np.array([0, num_col], dtype=np.int32),
        np.arange(num_col, dtype=np.int32),
        np.ones(num_col),
    )
    hess_start = np.zeros(num_col + 1, dtype=np.int32)
    hess_index: list[int] = [n]
    hess_value: list[float] = [2.0 * penalty]
    hess_start[n] = 0
    if marginal_kind == "linear":
        hess_index.append(n + 1)
        hess_value.append(marginal["k"])
        hess_start[n + 1] = 1
        hess_start[n + 2] = 2
    else:
        hess_start[n + 1 :] = 1
    h.passHessian(
        num_col,
        len(hess_index),
        highspy.HessianFormat.kTriangular,
        hess_start,
        np.asarray(hess_index, dtype=np.int32),
        np.asarray(hess_value, dtype=float),
    )
    h.run()
    status = str(h.getModelStatus())
    if h.getModelStatus() != highspy.HighsModelStatus.kOptimal:
        return pd.DataFrame(), {"status": status, "target": target}
    solution = np.asarray(h.getSolution().col_value)
    deviation = float(solution[n])
    marginal_values = solution[n + 1 : n + 1 + n_marg] if has_marginal else np.array([])
    marginal_volume = float(marginal_values.sum()) if has_marginal else 0.0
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
                "tsa": str(supply.iloc[t]["tsa"]).zfill(2),
                "tsa_name": supply.iloc[t]["name"],
                "facility_id": facility["facility_id"],
                "facility_class": facility["facility_class"],
                "product": product,
                "volume_m3": volume,
                "payment_per_m3": payment,
                "upstream_cost_per_m3": float(costs[i]),
                "revenue": volume * payment,
                "upstream_cost": volume * float(costs[i]),
                "build_cost_per_m3": (
                    float(route_build_cost[i]) if route_build_cost is not None else 0.0
                ),
                "maintain_cost_per_m3": (
                    float(route_maintain_cost[i])
                    if route_maintain_cost is not None
                    else 0.0
                ),
                "haul_cost_per_m3": (
                    float(route_haul_cost[i]) if route_haul_cost is not None else 0.0
                ),
            }
        )
    marginal_net = 0.0
    marginal_rows = []
    if marginal_kind == "linear" and marginal_volume > 1e-6:
        marginal_profit = (
            marginal["m0"] * marginal_volume
            - 0.5 * marginal["k"] * marginal_volume**2
        )
        marginal_net = (
            marginal_profit + float(volume_adjustment_per_m3) * marginal_volume
        )
        flows.append(
            {
                "tsa": "MARGINAL",
                "tsa_name": "Continuous marginal fibre supply",
                "facility_id": "marginal_market",
                "facility_class": "marginal",
                "product": "marginal",
                "volume_m3": marginal_volume,
                "payment_per_m3": marginal["m0"] - 0.5 * marginal["k"] * marginal_volume,
                "upstream_cost_per_m3": 0.0,
                "revenue": marginal_profit,
                "upstream_cost": 0.0,
                "build_cost_per_m3": 0.0,
                "maintain_cost_per_m3": 0.0,
                "haul_cost_per_m3": 0.0,
            }
        )
    elif marginal_kind == "tranches":
        for tranche, volume in zip(tranches, marginal_values):
            volume = float(volume)
            if volume <= 1e-6:
                continue
            base_net = volume * float(tranche["net_margin"])
            net = base_net + float(volume_adjustment_per_m3) * volume
            marginal_net += net
            marginal_rows.append(
                {
                    "tsa": tranche["tsa"],
                    "tsa_name": tranche["tsa_name"],
                    "volume_m3": volume,
                    "net_margin": float(tranche["net_margin"]),
                    "net_revenue": net,
                }
            )
            flows.append(
                {
                    "tsa": "MARGINAL",
                    "tsa_name": f"Marginal tranche {tranche['tsa']} {tranche['tsa_name']}",
                    "facility_id": "marginal_market",
                    "facility_class": "marginal",
                    "product": "marginal",
                    "tranche_tsa": tranche["tsa"],
                    "volume_m3": volume,
                    "payment_per_m3": float(tranche["net_margin"]),
                    "upstream_cost_per_m3": 0.0,
                    "revenue": base_net,
                    "upstream_cost": 0.0,
                    "build_cost_per_m3": 0.0,
                    "maintain_cost_per_m3": 0.0,
                    "haul_cost_per_m3": 0.0,
                }
            )
    frame = pd.DataFrame(flows)
    if frame.empty:
        return frame, {"status": "empty", "target": target}
    frame["ladder_adjustment"] = (
        frame["volume_m3"] * float(volume_adjustment_per_m3)
    )
    frame["net_revenue"] = (
        frame["revenue"] - frame["upstream_cost"] + frame["ladder_adjustment"]
    )
    summary = {
        "status": "ok",
        "target_m3": round(target, 3),
        "harvest_m3": round(float(frame["volume_m3"].sum()), 3),
        "deviation_m3": round(deviation, 3),
        "marginal_m3": round(marginal_volume, 3),
        "marginal_net_revenue": round(marginal_net, 3),
        "marginal_tranches": marginal_rows,
        "ladder_adjustment_per_m3": round(float(volume_adjustment_per_m3), 6),
        "ladder_adjustment": round(float(frame["ladder_adjustment"].sum()), 3),
        "net_revenue": round(float(frame["net_revenue"].sum()), 3),
        "revenue": round(float(frame["revenue"].sum()), 3),
        "upstream_cost": round(float(frame["upstream_cost"].sum()), 3),
        "active_tsas": int(frame.loc[frame["tsa"] != "MARGINAL", "tsa"].nunique()),
        "active_mills": int(frame.loc[frame["facility_id"] != "marginal_market", "facility_id"].nunique()),
    }
    return frame, summary


def _aggregate(
    bau: pd.DataFrame,
    scenario: pd.DataFrame,
    admin: pd.DataFrame,
    local_adjustments: dict[str, float] | None = None,
) -> tuple[list[dict], list[dict], list[dict]]:
    admin_map = admin.set_index("tsa_code")
    bau_tsa = bau[bau["tsa"] != "MARGINAL"].groupby("tsa")[["volume_m3", "net_revenue"]].sum()
    scen_tsa = scenario[scenario["tsa"] != "MARGINAL"].groupby("tsa")[["volume_m3", "net_revenue"]].sum()
    codes = sorted(admin["tsa_code"].astype(str).str.zfill(2).unique())
    rows = []
    for code in codes:
        info = admin_map.loc[code] if code in admin_map.index else None
        net_bau = float(bau_tsa["net_revenue"].get(code, 0.0))
        net_scen = float(scen_tsa["net_revenue"].get(code, 0.0))
        drop = net_bau - net_scen
        adjustment = float((local_adjustments or {}).get(code, 0.0))
        net_scen += adjustment
        drop = net_bau - net_scen
        rows.append(
            {
                "tsa": code,
                "tsa_name": info.tsa_name if info is not None else code,
                "region": info.region if info is not None else None,
                "district": info.district.replace(" Natural Resource District", "")
                if info is not None
                else None,
                "volume_bau": float(bau_tsa["volume_m3"].get(code, 0.0)),
                "volume_scenario": float(scen_tsa["volume_m3"].get(code, 0.0)),
                "net_bau": net_bau,
                "net_scenario": net_scen,
                "profit_drop": drop,
                "profit_drop_pct": (drop / net_bau * 100.0) if net_bau else None,
                "local_ladder_adjustment": adjustment,
            }
        )

    def group(field: str) -> list[dict]:
        frame = pd.DataFrame(rows)
        out = []
        for key, group in frame.groupby(field, dropna=False):
            net_bau = float(group.net_bau.sum())
            net_scen = float(group.net_scenario.sum())
            drop = net_bau - net_scen
            out.append(
                {
                    field: key,
                    "tsas": int(len(group)),
                    "net_bau": net_bau,
                    "net_scenario": net_scen,
                    "profit_drop": drop,
                    "profit_drop_pct": (drop / net_bau * 100.0) if net_bau else None,
                }
            )
        return sorted(out, key=lambda item: item["profit_drop"], reverse=True)

    return rows, group("region"), group("district")


def solve(params: ScenarioParams) -> dict[str, Any]:
    """Solve one scenario and its 50% BAU reference."""
    start = time.perf_counter()
    key = (
        round(params.harvest_pct, 3),
        round(params.bid_share, 6),
        round(params.cost_share, 6),
        round(params.capacity_multiplier, 4),
        round(params.haul_multiplier, 4),
        round(params.build_multiplier, 4),
        round(params.maintain_multiplier, 4),
        round(params.road_multiplier, 4),
        bool(params.marginal_supply),
        params.marginal_source,
        tuple(sorted(params.closed_mills)),
        tuple(sorted(params.closed_classes)),
    )
    if key in _CACHE:
        cached = dict(_CACHE[key])
        cached["cached"] = True
        return cached

    if not 50.0 <= params.harvest_pct <= 75.0:
        raise ValueError("harvest_pct must be between 50 and 75")
    if not 0.0 < params.bid_share <= 2.0:
        raise ValueError("bid_share must be between 0 and 2")
    if not 0.0 <= params.cost_share <= 1.5:
        raise ValueError("cost_share must be between 0 and 1.5")
    if not 0.2 <= params.capacity_multiplier <= 2.0:
        raise ValueError("capacity_multiplier must be between 0.2 and 2.0")
    for name, value in (
        ("build_multiplier", params.build_multiplier),
        ("maintain_multiplier", params.maintain_multiplier),
        ("road_multiplier", params.road_multiplier),
    ):
        if not 0.2 <= float(value) <= 2.0:
            raise ValueError(f"{name} must be between 0.2 and 2.0")

    supply = _load_supply()
    admin = _load_admin()
    # Apply road/haul multipliers by adjusting the upstream cost after variable build.
    facilities = _active_facilities(params)
    if facilities.empty:
        raise ValueError("no mills remain after the closure/capacity filters")
    keys, build_component, maintain_component, haul_component = _variables(
        supply, facilities
    )
    # ``road_multiplier`` is the legacy combined control.  The separate
    # build/maintain multipliers take precedence when they are set.
    build_multiplier = float(params.build_multiplier)
    maintain_multiplier = float(params.maintain_multiplier)
    if (
        build_multiplier == 1.0
        and maintain_multiplier == 1.0
        and float(params.road_multiplier) != 1.0
    ):
        build_multiplier = maintain_multiplier = float(params.road_multiplier)
    costs = (
        HARVEST_COST
        + build_component * build_multiplier
        + maintain_component * maintain_multiplier
        + haul_component * float(params.haul_multiplier)
    )
    a_ub, b_ub = _constraints(supply, facilities, keys)
    marginal = _marginal(params.marginal_source, params.bid_share, params.cost_share)

    bau_target = PLANNING_AAC * 0.50
    scenario_target = PLANNING_AAC * params.harvest_pct / 100.0
    bau_flows, bau_summary = _solve_qp(
        supply,
        facilities,
        keys,
        costs,
        a_ub,
        b_ub,
        bid_share=params.bid_share,
        target=bau_target,
        marginal=marginal,
        use_marginal=params.marginal_supply,
        volume_adjustment_per_m3=0.0,
        route_build_cost=build_component,
        route_maintain_cost=maintain_component,
        route_haul_cost=haul_component,
    )
    if bau_flows.empty:
        raise ValueError(f"50% BAU is infeasible: {bau_summary.get('status')}")
    if abs(params.harvest_pct - 50.0) < 1e-9:
        scen_flows, scen_summary = bau_flows, bau_summary
    else:
        scen_flows, scen_summary = _solve_qp(
            supply,
            facilities,
            keys,
            costs,
            a_ub,
            b_ub,
            bid_share=params.bid_share,
            target=scenario_target,
            marginal=marginal,
            use_marginal=params.marginal_supply,
            volume_adjustment_per_m3=_ladder_rate(params.harvest_pct),
            route_build_cost=build_component,
            route_maintain_cost=maintain_component,
            route_haul_cost=haul_component,
        )
        if scen_flows.empty:
            raise ValueError(f"scenario is infeasible: {scen_summary.get('status')}")
    local_tsa_adjustments, local_marginal_adjustment, local_fraction = (
        _local_ladder_adjustment(params.harvest_pct)
    )
    tsa_rows, regions, districts = _aggregate(
        bau_flows, scen_flows, admin, local_tsa_adjustments
    )
    adjusted_tsa_net = sum(float(row["net_scenario"]) for row in tsa_rows)
    adjusted_marginal_net = (
        float(scen_summary.get("marginal_net_revenue", 0.0))
        + local_marginal_adjustment
    )
    adjusted_net_scenario = adjusted_tsa_net + adjusted_marginal_net
    scen_summary["marginal_net_revenue"] = adjusted_marginal_net
    scen_summary["net_revenue"] = adjusted_net_scenario
    local_total = (
        sum(local_tsa_adjustments.values()) + local_marginal_adjustment
    )
    scen_summary["local_ladder_adjustment"] = local_total
    scen_summary["local_ladder_fraction"] = local_fraction
    route_costs, route_lookup = _route_cost_rows(
        scen_flows,
        build_multiplier,
        maintain_multiplier,
        float(params.haul_multiplier),
    )
    for row in tsa_rows:
        route = route_lookup.get(row["tsa"], {})
        row["build_cost_per_m3"] = route.get("build_cost_per_m3", 0.0)
        row["maintain_cost_per_m3"] = route.get("maintain_cost_per_m3", 0.0)
        row["haul_cost_per_m3"] = route.get("haul_cost_per_m3", 0.0)
        row["route_cost_per_m3"] = route.get("route_cost_per_m3", 0.0)

    total = {
        "harvest_bau": bau_summary["harvest_m3"],
        "harvest_scenario": scen_summary["harvest_m3"],
        "net_bau": bau_summary["net_revenue"],
        "net_scenario": adjusted_net_scenario,
        "profit_drop": bau_summary["net_revenue"] - adjusted_net_scenario,
        "profit_drop_pct": (
            (bau_summary["net_revenue"] - adjusted_net_scenario)
            / bau_summary["net_revenue"]
            * 100.0
            if bau_summary["net_revenue"]
            else None
        ),
        "marginal_bau": bau_summary["marginal_m3"],
        "marginal_scenario": scen_summary["marginal_m3"],
        "active_tsas_bau": bau_summary["active_tsas"],
        "active_tsas_scenario": scen_summary["active_tsas"],
        "active_mills_bau": bau_summary["active_mills"],
        "active_mills_scenario": scen_summary["active_mills"],
    }
    adjustment = float(scen_summary.get("ladder_adjustment", 0.0))
    published_drop = _ladder_published_drop(params.harvest_pct)
    ladder = {
        "adjustment_cad": adjustment,
        "adjustment_per_m3": float(
            scen_summary.get("ladder_adjustment_per_m3", 0.0)
        ),
        "local_adjustment_cad": local_total,
        "local_adjustment_fraction": local_fraction,
        "unadjusted_net_revenue": float(total["net_scenario"])
        - adjustment
        - local_total,
        "calibrated_net_revenue": float(total["net_scenario"]),
        "calibrated_profit_drop": float(total["profit_drop"]),
        "published_profit_drop": published_drop,
        "deviation_pct": (
            (float(total["profit_drop"]) / published_drop - 1.0) * 100.0
            if published_drop
            else 0.0
        ),
    }
    result = {
        "params": asdict(params),
        "totals": total,
        "tsas": sorted(tsa_rows, key=lambda item: item["profit_drop"], reverse=True),
        "regions": regions,
        "districts": districts,
        "route_costs": route_costs,
        "ladder": ladder,
        "bau_summary": bau_summary,
        "scenario_summary": scen_summary,
        "runtime_ms": round((time.perf_counter() - start) * 1000.0, 1),
        "route_matrix": route_matrix_meta(),
        "cached": False,
    }
    _CACHE[key] = result
    if len(_CACHE) > 64:
        _CACHE.pop(next(iter(_CACHE)))
    return result


def meta() -> dict[str, Any]:
    """Return defaults, selectable mills, classes, and saved scenarios."""
    global _META_CACHE
    if _META_CACHE is not None:
        return _META_CACHE
    facilities = _load_facilities().copy()
    top = (
        facilities.sort_values("capacity_m3_y", ascending=False)
        .head(12)[
            [
                "facility_id",
                "facility",
                "facility_class",
                "capacity_m3_y",
                "bc_company",
                "bc_locality",
            ]
        ]
        .to_dict(orient="records")
    )
    calibration = (
        json.loads(LADDER_CALIBRATION.read_text())
        if LADDER_CALIBRATION.is_file()
        else None
    )
    _META_CACHE = {
        "defaults": DEFAULTS,
        "planning_aac_m3": PLANNING_AAC,
        "classes": ["SAW", "PLY", "OSB", "PAP"],
        "top_mills": top,
        "route_matrix": route_matrix_meta(),
        "ladder_calibration": calibration,
        "saved": list_saved(),
    }
    return _META_CACHE


def _saved_path() -> Path:
    SAVED.parent.mkdir(parents=True, exist_ok=True)
    return SAVED


def list_saved() -> list[dict[str, Any]]:
    path = _saved_path()
    if not path.is_file():
        return []
    try:
        payload = json.loads(path.read_text())
        return payload if isinstance(payload, list) else []
    except (OSError, json.JSONDecodeError):
        return []


def save_scenario(name: str, params: ScenarioParams, result: dict[str, Any]) -> dict[str, Any]:
    """Persist a scenario summary and return its record."""
    record = {
        "id": uuid.uuid4().hex[:12],
        "name": name.strip() or "Untitled scenario",
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "params": asdict(params),
        "totals": result["totals"],
    }
    records = list_saved()
    records.append(record)
    _saved_path().write_text(json.dumps(records[-50:], indent=2) + "\n")
    return record


def compare_saved(scenario_ids: list[str]) -> list[dict[str, Any]]:
    """Return saved scenarios in the requested order, up to three."""
    if len(scenario_ids) > 3:
        raise ValueError("compare at most three saved scenarios")
    records = {item.get("id"): item for item in list_saved()}
    return [records[item] for item in scenario_ids if item in records]


def delete_saved(scenario_id: str) -> bool:
    existing = list_saved()
    records = [item for item in existing if item.get("id") != scenario_id]
    _saved_path().write_text(json.dumps(records, indent=2) + "\n")
    return len(records) < len(existing)


def format_params(payload: dict[str, Any]) -> ScenarioParams:
    """Build a typed parameter object from an API payload.

    ``road_multiplier`` is the legacy combined road control.  When the new
    build/maintain controls are absent it sets both, so older payloads keep
    their behaviour.
    """
    road = float(payload.get("road_multiplier", DEFAULTS["road_multiplier"]))
    return ScenarioParams(
        harvest_pct=float(payload.get("harvest_pct", DEFAULTS["harvest_pct"])),
        bid_share=float(payload.get("bid_share", DEFAULTS["bid_share"])),
        cost_share=float(payload.get("cost_share", DEFAULTS["cost_share"])),
        capacity_multiplier=float(
            payload.get("capacity_multiplier", DEFAULTS["capacity_multiplier"])
        ),
        haul_multiplier=float(payload.get("haul_multiplier", DEFAULTS["haul_multiplier"])),
        build_multiplier=float(payload.get("build_multiplier", road)),
        maintain_multiplier=float(payload.get("maintain_multiplier", road)),
        road_multiplier=road,
        marginal_supply=bool(payload.get("marginal_supply", DEFAULTS["marginal_supply"])),
        marginal_source=str(payload.get("marginal_source", DEFAULTS["marginal_source"])),
        closed_mills=tuple(payload.get("closed_mills") or ()),
        closed_classes=tuple(payload.get("closed_classes") or ()),
    )
