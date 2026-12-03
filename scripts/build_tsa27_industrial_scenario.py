#!/usr/bin/env python3
"""Build the TSA 27 industrial-licensee scenario from the portal base case.

The scenario is a tactical-operational FHOPS bundle:

* the blocks are the TSA 27 blocks harvested in the first decade of the
  portal's validated base case (offset 0 of ``base_case_tsr``);
* the mills are the local CLEWs-archive facilities that snap to the TSA 27 DRA
  graph; their capacities and operating costs come from
  ``clews_bc_facility_specs.csv``, not from the old two-mill pilot;
* the products are sawlog and pulp, priced with the TSA 27 operational-pilot
  assumptions (explicit placeholders);
* every block gets a potential spur to its nearest DRA vertex, with a
  construction and maintenance charge;
* haul routes are shortest paths over the existing DRA graph, so costs run
  from block to mill rather than from a straight-line proxy.

Outputs are written under ``scenarios/industrial/tsa27``.  The min-cost and
max-profit objectives are run with FHOPS at solve time; the scenario itself
carries the demand, value, cost, road, and transport data they share.
"""

from __future__ import annotations

import argparse
import copy
import json
import math
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import yaml
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
from ws4.sim.engine import Simulator

ROOT = Path(__file__).resolve().parents[1]
INSTANCE = ROOT.parent / "tsa-instances-consistent/tsa-27"
DATASET = INSTANCE / "ws4/build/compiled-tsr"
SCHEDULE = INSTANCE / "ws4/runs/base_case_tsr/schedule.csv"
BLOCKS = INSTANCE / "ws4/geometry/blocks.geojson"
ROUTE = ROOT.parent / "femic/external/femic-tsa27-instance/runtime/operational_pilot/route_network"
FACILITIES = ROOT / "data/supply_chain/facilities/clews_bc_facility_specs.csv"
OUT = ROOT / "scenarios/industrial/tsa27"

# TSA 27 operational-pilot placeholders, kept explicit so a sensitivity run can
# replace one line at a time.
HARVEST_VARIABLE_PER_M3 = 68.0
HARVEST_FIXED_PER_BLOCK = 9500.0
SAWLOG_PRICE_PER_M3 = 95.0
PULP_PRICE_PER_M3 = 45.0
SPUR_BUILD_PER_KM = 5000.0
SPUR_MAINTAIN_PER_KM_PER_PERIOD = 2000.0
SPUR_HAUL_PER_M3_KM = 0.16
ROAD_CAPACITY_M3 = 100000.0
FLEET_CAPACITY_M3 = 600000.0
PERIODS = [
    ("2027-2028", "2027-01-01", "2028-12-31", 731, 17544, 1.00),
    ("2029-2030", "2029-01-01", "2030-12-31", 730, 17520, 0.94),
    ("2031-2032", "2031-01-01", "2032-12-31", 731, 17544, 0.88),
    ("2033-2034", "2033-01-01", "2034-12-31", 730, 17520, 0.83),
    ("2035-2036", "2035-01-01", "2036-12-31", 731, 17544, 0.78),
]
SAWLOG_SPECIES = {"CW", "FDI", "HW", "SE", "CE"}


def _block_products(sim: Simulator, block: int) -> tuple[float, float, float]:
    """Return total, sawlog, and pulp volume for a block's year-0 clear-cut.

    Parameters
    ----------
    sim : Simulator
        Compiled WS4 simulator.
    block : int
        Block identifier.

    Returns
    -------
    tuple of float
        Total, sawlog, and pulp volume in cubic metres.  The species split is
        normalised to the base case total so the sort mix cannot inflate supply.
    """
    products = sim.block_chain_products(block, (("CC", 0),))
    total = 0.0
    sawlog = 0.0
    species_total = 0.0
    for (_year, label), value in products.items():
        if not label.startswith("product.HarvestedVolume.managed.") or not label.endswith(".CC"):
            continue
        suffix = label.removeprefix("product.HarvestedVolume.managed.").removesuffix(".CC")
        if suffix == "Total":
            total += float(value)
            continue
        species_total += float(value)
        if suffix in SAWLOG_SPECIES:
            sawlog += float(value)
    if total <= 0.0:
        return 0.0, 0.0, 0.0
    share = sawlog / species_total if species_total > 0.0 else 0.0
    return total, total * share, total * (1.0 - share)


def _route_graph() -> tuple[np.ndarray, np.ndarray, pd.DataFrame, int]:
    """Load the DRA route graph and return symmetric length and haul matrices.

    Returns
    -------
    tuple
        Sparse length matrix, sparse haul-cost matrix, vertices table, and the
        matrix dimension.
    """
    vertices = pd.read_csv(ROUTE / "vertices.csv")
    segments = pd.read_csv(ROUTE / "segments.csv")
    size = int(max(vertices["vertex_id"].max(), segments["from_vertex"].max(), segments["to_vertex"].max())) + 1
    rows = np.r_[segments["from_vertex"].to_numpy(), segments["to_vertex"].to_numpy()]
    cols = np.r_[segments["to_vertex"].to_numpy(), segments["from_vertex"].to_numpy()]
    length = coo_matrix(
        (np.r_[segments["length_m"].to_numpy(), segments["length_m"].to_numpy()], (rows, cols)),
        shape=(size, size),
    ).tocsr()
    haul = coo_matrix(
        (np.r_[segments["haul_cost"].to_numpy(), segments["haul_cost"].to_numpy()], (rows, cols)),
        shape=(size, size),
    ).tocsr()
    return length, haul, vertices, size


def _local_facilities(blocks: gpd.GeoDataFrame, vertices: pd.DataFrame) -> gpd.GeoDataFrame:
    """Select CLEWs facilities that snap to the TSA 27 DRA graph.

    Parameters
    ----------
    blocks : geopandas.GeoDataFrame
        TSA 27 block geometry.
    vertices : pandas.DataFrame
        DRA vertices.

    Returns
    -------
    geopandas.GeoDataFrame
        Facilities with coordinates, capacity, and snap distance.
    """
    tree = cKDTree(vertices[["X", "Y"]].to_numpy())
    frame = pd.read_csv(FACILITIES).dropna(subset=["lat", "lon"]).copy()
    geometry = gpd.GeoDataFrame(
        frame,
        geometry=gpd.points_from_xy(frame["lon"], frame["lat"]),
        crs="EPSG:4326",
    ).to_crs(3005)
    centre = blocks.geometry.union_all().centroid
    geometry["distance_to_tsa_km"] = geometry.geometry.distance(centre) / 1000.0
    geometry["x"] = geometry.geometry.x
    geometry["y"] = geometry.geometry.y
    snap, _ = tree.query(geometry[["x", "y"]].to_numpy())
    geometry["snap_km"] = snap / 1000.0
    chosen = geometry[
        (geometry["distance_to_tsa_km"] <= 100.0)
        & (geometry["snap_km"] <= 5.0)
        & (geometry["facility_class"].isin(["SAW", "PLY", "PAP", "OSB"]))
    ].copy()
    return chosen.sort_values("distance_to_tsa_km")


def _allocate_demand(
    facilities: pd.DataFrame,
    total: dict[str, float],
    accessible: dict[tuple[str, str], float],
) -> pd.DataFrame:
    """Allocate product demand across facilities by accessible volume and capacity.

    Parameters
    ----------
    facilities : pandas.DataFrame
        Candidate facilities.
    total : dict of str to float
        Product volume to allocate in one period.
    accessible : dict of (str, str) to float
        Volume of each product in blocks that can route to each facility.

    Returns
    -------
    pandas.DataFrame
        One row per facility and product with minimum, target, maximum, value,
        and capacity.
    """
    rows: list[dict[str, object]] = []
    for product, volume in total.items():
        if product == "sawlog":
            accepted_classes = {"SAW", "PLY", "OSB"}
            value = SAWLOG_PRICE_PER_M3
        else:
            # Pulp is accepted by sawmills as a chip/pulp-log stream.
            accepted_classes = {"SAW", "PAP"}
            value = PULP_PRICE_PER_M3
        eligible = facilities[facilities["facility_class"].isin(accepted_classes)].copy()
        if eligible.empty:
            continue
        weights = []
        for _, facility in eligible.iterrows():
            facility_id = f"mill_{facility['facility']}"
            capacity = max(float(facility["log_infeed_m3_y"]), 1.0)
            reachable = max(float(accessible.get((facility_id, product), 0.0)), 0.0)
            weights.append(min(capacity, reachable))
        weights = pd.Series(weights, index=eligible.index, dtype=float)
        if weights.sum() <= 0.0:
            continue
        share = weights / weights.sum()
        for (_, facility), weight in zip(eligible.iterrows(), share):
            capacity = max(float(facility["log_infeed_m3_y"]), 1.0)
            facility_id = f"mill_{facility['facility']}"
            reachable = max(float(accessible.get((facility_id, product), 0.0)), 0.0)
            minimum = min(float(volume * weight), capacity, reachable)
            rows.append(
                {
                    "facility_id": facility_id,
                    "product_id": product,
                    "minimum_m3": minimum,
                    "target_m3": minimum,
                    "maximum_m3": capacity,
                    "value_per_m3": value,
                    "capacity_m3_y": capacity,
                }
            )
    return pd.DataFrame(rows)


def main() -> int:
    """Build the scenario and write the review tables.

    Returns
    -------
    int
        Process exit status.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument(
        "--max-blocks",
        type=int,
        default=40,
        help="Stratified pilot subset size (0 keeps every block).",
    )
    parser.add_argument(
        "--demand-fraction",
        type=float,
        default=0.5,
        help="Share of first-decade volume that must be delivered (0-1).",
    )
    args = parser.parse_args()
    if not 0.0 < args.demand_fraction <= 1.0:
        raise SystemExit("--demand-fraction must be in (0, 1]")
    out = args.out
    out.mkdir(parents=True, exist_ok=True)

    schedule = pd.read_csv(SCHEDULE)
    first_period = sorted(schedule.loc[schedule["offset"] == 0, "block_id"].astype(int).unique())
    geometry = gpd.read_file(BLOCKS).to_crs(3005)
    geometry["block_id"] = pd.to_numeric(geometry["block_id"], errors="coerce")
    geometry = geometry.dropna(subset=["block_id"]).copy()
    geometry["block_id"] = geometry["block_id"].astype(int)
    geometry = geometry[geometry["block_id"].isin(first_period)].copy()
    geometry["centroid"] = geometry.geometry.centroid
    geometry["x"] = geometry["centroid"].x
    geometry["y"] = geometry["centroid"].y
    if geometry.empty:
        raise SystemExit("no first-period blocks with geometry")

    sim = Simulator.from_dataset(DATASET)
    fragments = pd.read_parquet(DATASET / "fragments.parquet")
    area = fragments.groupby("block_id")["area_ha"].sum()
    volumes = []
    for block in geometry["block_id"]:
        total, sawlog, pulp = _block_products(sim, int(block))
        if total <= 0.0:
            continue
        volumes.append(
            {
                "block_id": int(block),
                "total_m3": total,
                "sawlog_m3": sawlog,
                "pulp_m3": pulp,
                "area_ha": float(area.get(block, 0.0)),
            }
        )
    volume_frame = pd.DataFrame(volumes)
    geometry = geometry.merge(volume_frame, on="block_id", how="inner")
    if args.max_blocks and len(geometry) > args.max_blocks:
        keep = np.linspace(0, len(geometry) - 1, args.max_blocks).astype(int)
        geometry = geometry.iloc[keep].copy()
    total = {
        "sawlog": float(geometry["sawlog_m3"].sum()),
        "pulp": float(geometry["pulp_m3"].sum()),
    }

    length, haul, vertices, _size = _route_graph()
    tree = cKDTree(vertices[["X", "Y"]].to_numpy())
    block_snap, block_vertex = tree.query(geometry[["x", "y"]].to_numpy())
    facilities = _local_facilities(geometry, vertices)
    if facilities.empty:
        raise SystemExit("no CLEWs facilities snapped to the TSA 27 DRA graph")
    facility_snap, facility_vertex = tree.query(facilities[["x", "y"]].to_numpy())
    facilities["snap_m"] = facility_snap
    facilities["vertex_id"] = facility_vertex.astype(int)

    source_vertices = facilities["vertex_id"].to_numpy()
    length_paths = dijkstra(length, indices=source_vertices)
    haul_paths = dijkstra(haul, indices=source_vertices)

    route_rows = []
    for index, row in geometry.reset_index(drop=True).iterrows():
        vertex = int(block_vertex[index])
        distances = length_paths[:, vertex]
        costs = haul_paths[:, vertex]
        order = np.argsort(distances)[: min(5, len(facilities))]
        for candidate in order:
            if not np.isfinite(distances[candidate]):
                continue
            facility = facilities.iloc[candidate]
            route_rows.append(
                {
                    "block_id": int(row["block_id"]),
                    "facility_id": f"mill_{facility['facility']}",
                    "facility_code": facility["facility"],
                    "distance_km": float(distances[candidate]) / 1000.0,
                    "dra_haul_cost_per_m3": float(costs[candidate]),
                    "spur_km": float(block_snap[index]) / 1000.0,
                }
            )
    routes = pd.DataFrame(route_rows)

    accessible: dict[tuple[str, str], float] = {}
    for _, facility in facilities.iterrows():
        facility_id = f"mill_{facility['facility']}"
        reachable_blocks = set(
            routes.loc[routes["facility_id"] == facility_id, "block_id"].astype(int)
        )
        reachable = geometry[geometry["block_id"].isin(reachable_blocks)]
        accessible[(facility_id, "sawlog")] = float(reachable["sawlog_m3"].sum())
        accessible[(facility_id, "pulp")] = float(reachable["pulp_m3"].sum())

    demand = _allocate_demand(
        facilities,
        {product: volume * args.demand_fraction / len(PERIODS) for product, volume in total.items()},
        accessible,
    )
    if demand.empty:
        raise SystemExit("no facility demand could be allocated")

    # Build the scenario document.
    periods = [
        {
            "period_id": period_id,
            "level": "year",
            "sequence": sequence,
            "start_date": start,
            "end_date": end,
            "duration_days": days,
            "available_hours": hours,
            "discount_factor": discount,
            "season_tags": ["year"],
        }
        for sequence, (period_id, start, end, days, hours, discount) in enumerate(PERIODS, start=1)
    ]
    products = [
        {"product_id": "sawlog", "species_group": "mixed_conifer", "grade": "sawlog"},
        {"product_id": "pulp", "species_group": "mixed_conifer", "grade": "pulp"},
    ]
    planning_units = []
    for row in geometry.itertuples(index=False):
        area_ha = max(float(row.area_ha), 1e-6)
        planning_units.append(
            {
                "block_id": f"B{int(row.block_id)}",
                "gross_area_ha": round(area_ha, 6),
                "operable_area_ha": round(area_ha, 6),
                "forest_class": "interior",
                "initial_state": "mature",
                "product_yields_m3_per_ha": {
                    "sawlog": round(float(row.sawlog_m3) / area_ha, 6),
                    "pulp": round(float(row.pulp_m3) / area_ha, 6),
                },
            }
        )
    harvest_options = []
    for period_id, *_ in PERIODS:
        for row in geometry.itertuples(index=False):
            harvest_options.append(
                {
                    "option_id": f"B{int(row.block_id)}__ground_fb_skid__{period_id}",
                    "block_id": f"B{int(row.block_id)}",
                    "system_id": "ground_fb_skid",
                    "period_id": period_id,
                    "eligible": True,
                    "min_area_ha": 0.0,
                    "max_area_ha": round(max(float(row.area_ha), 1e-6), 6),
                    "variable_cost_per_m3": HARVEST_VARIABLE_PER_M3,
                    "fixed_cost": HARVEST_FIXED_PER_BLOCK,
                    "productivity_m3_per_period": 1000000.0,
                }
            )
    fleet = [
        {
            "system_id": "ground_fb_skid",
            "period_id": period_id,
            "capacity_m3": FLEET_CAPACITY_M3,
            "capacity_hours": hours,
        }
        for (period_id, _start, _end, _days, hours, _discount) in PERIODS
    ]
    facility_rows = []
    facility_classes = facilities.set_index("facility")["facility_class"].to_dict()
    for facility_id, demands in demand.groupby("facility_id"):
        code = facility_id.removeprefix("mill_")
        facility_rows.append(
            {
                "facility_id": facility_id,
                "facility_type": str(facility_classes.get(code, "sawmill")).lower(),
                "accepted_products": sorted(demands["product_id"].unique().tolist()),
            }
        )
    demand_rows = []
    for period_id, *_ in PERIODS:
        for row in demand.itertuples(index=False):
            demand_rows.append(
                {
                    "facility_id": row.facility_id,
                    "product_id": row.product_id,
                    "period_id": period_id,
                    "minimum_m3": round(float(row.minimum_m3), 3),
                    "target_m3": round(float(row.target_m3), 3),
                    "maximum_m3": round(float(row.maximum_m3), 3),
                    "value_per_m3": round(float(row.value_per_m3), 3),
                }
            )
    transport_arcs = []
    accepted_by_facility = {
        facility_id: set(group["product_id"].unique())
        for facility_id, group in demand.groupby("facility_id")
    }
    for period_id, *_ in PERIODS:
        for row in routes.itertuples(index=False):
            # One arc per accepted product; the haul cost includes the DRA path
            # and the potential spur.  Build and maintenance stay in the road table.
            cost = float(row.dra_haul_cost_per_m3) + float(row.spur_km) * SPUR_HAUL_PER_M3_KM
            for product in accepted_by_facility.get(row.facility_id, set()):
                transport_arcs.append(
                    {
                        "arc_id": f"B{int(row.block_id)}__{row.facility_id}__{product}__{period_id}",
                        "origin_id": f"B{int(row.block_id)}",
                        "destination_id": row.facility_id,
                        "product_id": product,
                        "mode": "truck",
                        "period_id": period_id,
                        "cost_per_m3": round(cost, 4),
                        "capacity_m3": ROAD_CAPACITY_M3,
                    }
                )
    roads = []
    block_access = []
    for row in geometry.itertuples(index=False):
        spur_km = float(row.spur_km) if hasattr(row, "spur_km") else 0.0
        spur_km = float(
            routes.loc[routes["block_id"] == int(row.block_id), "spur_km"].iloc[0]
        ) if (routes["block_id"] == int(row.block_id)).any() else 0.0
        roads.append(
            {
                "road_id": f"spur_B{int(row.block_id)}",
                "build_cost": round(spur_km * SPUR_BUILD_PER_KM, 2),
                "maintenance_cost_per_period": round(
                    spur_km * SPUR_MAINTAIN_PER_KM_PER_PERIOD, 2
                ),
                "earliest_period_id": PERIODS[0][0],
                "capacity_m3_per_period": ROAD_CAPACITY_M3,
            }
        )
        block_access.append(
            {"block_id": f"B{int(row.block_id)}", "road_id": f"spur_B{int(row.block_id)}"}
        )
    scenario = {
        "name": "tsa27-industrial-base-case",
        "planning_level": "tactical_operational",
        "schema_version": "0.1.0",
        "specification_version": "0.1.0",
        "purpose": (
            "TSA 27 first-decade base-case blocks with CLEWs mill specifications, "
            "sawlog/pulp sorts, DRA haul routes, and potential spur roads. "
            "Prices and harvest rates are explicit placeholders."
        ),
        "units": {
            "area": "ha",
            "volume": "m3",
            "harvest_capacity": "m3_per_period",
            "transport_capacity": "m3_per_period",
            "cost": "CAD_2026",
            "value": "CAD_2026_per_m3",
            "discount_rate": "effective_annual_fraction",
            "distance": "km",
        },
        "periods": periods,
        "products": products,
        "planning_units": planning_units,
        "harvest_system_options": harvest_options,
        "fleet_capacity": fleet,
        "facilities": facility_rows,
        "facility_demand": demand_rows,
        "transport_arcs": transport_arcs,
        "roads": roads,
        "block_road_access": block_access,
    }
    (out / "scenario.yaml").write_text(yaml.safe_dump(scenario, sort_keys=False))

    min_cost = copy.deepcopy(scenario)
    min_cost["name"] = "tsa27-industrial-min-cost"
    min_cost["purpose"] = (
        "Meet the TSA 27 sawlog mill demand at minimum delivered cost. Pulp is "
        "an optional byproduct; its minimum is zero."
    )
    min_cost["facility_demand"] = [
        row for row in min_cost["facility_demand"] if row["product_id"] == "sawlog"
    ]
    (out / "scenario_min_cost.yaml").write_text(yaml.safe_dump(min_cost, sort_keys=False))

    max_profit = copy.deepcopy(scenario)
    max_profit["name"] = "tsa27-industrial-max-profit"
    max_profit["purpose"] = (
        "Maximise net revenue from sawlog and pulp after harvest, haul, road, "
        "and mill-gate value assumptions. No product minimum is forced."
    )
    max_profit["facility_demand"] = [
        {**row, "minimum_m3": 0.0, "target_m3": 0.0}
        for row in max_profit["facility_demand"]
    ]
    (out / "scenario_max_profit.yaml").write_text(
        yaml.safe_dump(max_profit, sort_keys=False)
    )
    routes.to_csv(out / "route_costs.csv", index=False)
    demand.to_csv(out / "facility_demand.csv", index=False)
    facilities.to_csv(out / "facility_specs.csv", index=False)
    pd.DataFrame(
        [
            {
                "assumption": "sawlog_price_per_m3",
                "value": SAWLOG_PRICE_PER_M3,
                "source": "TSA 27 operational-pilot placeholder",
            },
            {
                "assumption": "pulp_price_per_m3",
                "value": PULP_PRICE_PER_M3,
                "source": "TSA 27 operational-pilot placeholder",
            },
            {
                "assumption": "harvest_variable_per_m3",
                "value": HARVEST_VARIABLE_PER_M3,
                "source": "TSA 27 operational-pilot placeholder",
            },
            {
                "assumption": "harvest_fixed_per_block",
                "value": HARVEST_FIXED_PER_BLOCK,
                "source": "TSA 27 operational-pilot placeholder",
            },
            {
                "assumption": "spur_build_per_km",
                "value": SPUR_BUILD_PER_KM,
                "source": "TSA 23 c5 class_1 build coefficient",
            },
            {
                "assumption": "spur_maintain_per_km_per_period",
                "value": SPUR_MAINTAIN_PER_KM_PER_PERIOD,
                "source": "TSA 23 c5 class_1 maintenance coefficient",
            },
        ]
    ).to_csv(out / "cost_assumptions.csv", index=False)
    summary = {
        "schema": "fresh.supply_chain.scenario.v1",
        "tsa": 27,
        "blocks_in_base_case_first_period": len(first_period),
        "blocks_with_geometry_and_volume": int(len(geometry)),
        "pilot_block_cap": args.max_blocks,
        "sawlog_m3": round(total["sawlog"], 1),
        "pulp_m3": round(total["pulp"], 1),
        "facilities": int(len(facility_rows)),
        "routes": int(len(routes)),
        "transport_arcs": int(len(transport_arcs)),
        "periods": len(PERIODS),
        "facility_source": "CLEWs national facility archive, BC subset",
        "road_source": "TSA 27 DRA graph plus per-block potential spurs",
        "price_source": "TSA 27 operational-pilot placeholders",
        "demand_fraction": args.demand_fraction,
        "known_limit": (
            "21 first-period blocks have no portal geometry and are omitted; the "
            "CLEWs facility coordinates are a class/capacity proxy where the "
            "archive does not match a current BC MILL_ID."
        ),
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
