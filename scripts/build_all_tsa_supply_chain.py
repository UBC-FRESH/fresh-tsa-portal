#!/usr/bin/env python3
"""Build a supply-chain bundle and run the industrial LP for every validated TSA.

For each TSA the bundle contains:

* the first-period base-case blocks with geometry (stratified subset);
* the nearest CLEWs mills with capacity and product acceptance;
* a block-level strategic road network: a potential lattice, a zero-build
  existing backbone to the nearest mill, mill connectors, and per-block
  potential spurs;
* the shared sawlog/pulp sorts and prices;
* active nonlinear WS4 targets and a WS4 route config;
* min-cost and max-profit transport-LP results from block to mill.

The lattice is a strategic screening network, not a DRA reconstruction.  TSA 23
and TSA 27 retain their dedicated DRA/c5 scenarios; this batch fills the other
validated TSAs with a consistent block-level network.  If a bundle already has a
real DRA/FTEN or potential-only road summary, the builder preserves those road
files and uses the existing ``block_routes.csv`` route-specific haul, build, and
maintain costs for the transport LP.  Bundles without a real-road summary get
the strategic lattice.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import yaml
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
INSTANCES = ROOT.parent / "tsa-instances-consistent"
SUPPLY = ROOT / "data/supply_chain/portfolio/tsa_supply.csv"
FACILITIES = ROOT / "data/supply_chain/facilities/clews_bc_facility_specs.csv"
SORTS = ROOT / "data/supply_chain/sorts"
OUT = ROOT / "scenarios/industrial"
BATCH = ROOT / "data/supply_chain/portfolio/tsa_batch_summary.csv"

HARVEST_COST = 68.0
ROAD_BUILD_PER_KM = 5000.0
ROAD_MAINTAIN_PER_KM = 2000.0
HAUL_POTENTIAL = 0.16
HAUL_EXISTING = 0.06
SAWLOG_PRICE = 95.0
PULP_PRICE = 45.0
MAX_BLOCKS = 40
GRID_KM = 10.0
TARGET_FRACTION = 0.50


def _first_period(instance: Path) -> pd.DataFrame:
    """Return the first-period schedule rows with geometry.

    Parameters
    ----------
    instance : Path
        Instance directory.

    Returns
    -------
    pandas.DataFrame
        Block-level rows with centroid x/y, area, and allocated volume.
    """
    metadata = json.loads((instance / "instance.json").read_text())
    run = instance / metadata["ws4"]["run"]
    schedule = pd.read_csv(run / "schedule.csv")
    ids = set(schedule.loc[schedule["offset"] == 0, "block_id"].astype(int))
    geometry_path = instance / "ws4/geometry/blocks.geojson"
    if not geometry_path.is_file():
        return pd.DataFrame()
    geometry = gpd.read_file(geometry_path).to_crs(3005)
    geometry["block_id"] = pd.to_numeric(geometry["block_id"], errors="coerce")
    geometry = geometry.dropna(subset=["block_id"]).copy()
    geometry["block_id"] = geometry["block_id"].astype(int)
    geometry = geometry[geometry["block_id"].isin(ids)].copy()
    if geometry.empty:
        return pd.DataFrame()
    geometry["x"] = geometry.geometry.centroid.x
    geometry["y"] = geometry.geometry.centroid.y
    area = pd.read_parquet(instance / metadata["ws4"]["dataset"] / "fragments.parquet")
    area = area.groupby("block_id")["area_ha"].sum()
    geometry["area_ha"] = geometry["block_id"].map(area).fillna(0.0)
    geometry = geometry[geometry["area_ha"] > 0.0].copy()
    all_area = float(geometry["area_ha"].sum())
    if len(geometry) > MAX_BLOCKS:
        keep = np.linspace(0, len(geometry) - 1, MAX_BLOCKS).astype(int)
        geometry = geometry.iloc[keep].copy()
    profile = pd.read_csv(instance / "ws4/targets/base_case_profile.csv")
    total = float(profile["annual_m3"].iloc[:10].sum())
    # The sampled blocks are a representative sample expanded to the TSA's
    # first-period volume; the WS4 subset builder applies the same expansion.
    geometry["volume_m3"] = total * geometry["area_ha"] / geometry["area_ha"].sum() / 10.0
    return geometry.reset_index(drop=True)


def _mills(centre: tuple[float, float], supply_row: pd.Series) -> pd.DataFrame:
    """Select nearest CLEWs mills for a TSA.

    Parameters
    ----------
    centre : tuple of float
        TSA centroid in EPSG:3005.
    supply_row : pandas.Series
        TSA supply row with sawlog/pulp shares.

    Returns
    -------
    pandas.DataFrame
        Up to eight mills with x/y and capacity.
    """
    frame = pd.read_csv(FACILITIES).dropna(subset=["lat", "lon"]).copy()
    geometry = gpd.GeoDataFrame(
        frame,
        geometry=gpd.points_from_xy(frame["lon"], frame["lat"]),
        crs="EPSG:4326",
    ).to_crs(3005)
    frame["x"] = geometry.geometry.x
    frame["y"] = geometry.geometry.y
    frame["distance_km"] = np.hypot(frame["x"] - centre[0], frame["y"] - centre[1]) / 1000.0
    frame = frame[
        frame["facility_class"].isin(["SAW", "PLY", "OSB", "PAP"])
    ].copy()
    frame["capacity_m3"] = np.where(
        frame["facility_class"] == "PAP",
        frame["chip_infeed_bdmt_y"].clip(lower=0.0),
        frame["log_infeed_m3_y"].clip(lower=0.0),
    )
    nearby = frame[frame["distance_km"] <= 600.0]
    if nearby.empty:
        nearby = frame
    nearest = nearby.sort_values("distance_km").head(5)
    largest = nearby.sort_values("capacity_m3", ascending=False).head(5)
    selected = pd.concat([nearest, largest]).drop_duplicates("facility")
    target = float(supply_row["aac_m3_per_year"]) * TARGET_FRACTION
    remaining = nearby.drop(selected.index).sort_values("capacity_m3", ascending=False)
    for index, candidate in remaining.iterrows():
        if selected["capacity_m3"].sum() >= target * 1.10 or len(selected) >= 12:
            break
        selected = pd.concat([selected, candidate.to_frame().T])
    if selected.empty:
        selected = frame.sort_values("capacity_m3", ascending=False).head(3)
    return selected.reset_index(drop=True)


def _grid(
    blocks: pd.DataFrame, mills: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Build a strategic lattice with a zero-build backbone and block spurs.

    Parameters
    ----------
    blocks : pandas.DataFrame
        Selected blocks with x/y and volume.
    mills : pandas.DataFrame
        Selected mills with x/y.

    Returns
    -------
    tuple
        Vertices, segments, destinations, linkages, and route distances.
    """
    minx, maxx = float(blocks["x"].min()), float(blocks["x"].max())
    miny, maxy = float(blocks["y"].min()), float(blocks["y"].max())
    pad = 10000.0
    minx, maxx = minx - pad, maxx + pad
    miny, maxy = miny - pad, maxy + pad
    cols = max(2, int(np.ceil((maxx - minx) / (GRID_KM * 1000.0))) + 1)
    rows = max(2, int(np.ceil((maxy - miny) / (GRID_KM * 1000.0))) + 1)
    vertices = []
    for r in range(rows):
        for c in range(cols):
            vertices.append(
                {
                    "vertex_id": len(vertices),
                    "X": minx + c * (maxx - minx) / max(cols - 1, 1),
                    "Y": miny + r * (maxy - miny) / max(rows - 1, 1),
                }
            )
    vertices = pd.DataFrame(vertices)
    lookup = {(round(row.X, 3), round(row.Y, 3)): int(row.vertex_id) for row in vertices.itertuples()}
    segments = []
    for r in range(rows):
        for c in range(cols):
            here = r * cols + c
            for other in ((r, c + 1), (r + 1, c)):
                rr, cc = other
                if rr >= rows or cc >= cols:
                    continue
                there = rr * cols + cc
                a = vertices.iloc[here]
                b = vertices.iloc[there]
                length = float(np.hypot(a.X - b.X, a.Y - b.Y))
                segments.append(
                    {
                        "segment_id": len(segments),
                        "from_vertex": int(a.vertex_id),
                        "to_vertex": int(b.vertex_id),
                        "length_m": length,
                        "haul_cost": length / 1000.0 * HAUL_POTENTIAL,
                        "build_cost": length / 1000.0 * ROAD_BUILD_PER_KM,
                        "maintain_cost": length / 1000.0 * ROAD_MAINTAIN_PER_KM,
                        "road_type": "potential_lattice",
                        "source_kind": "potential",
                    }
                )
    segments = pd.DataFrame(segments)

    tree = cKDTree(vertices[["X", "Y"]].to_numpy())
    # Mill connectors.  The nearest mill gets a zero-build existing connector.
    destinations = []
    nearest_mill_vertex = None
    for index, mill in mills.iterrows():
        distance, vertex = tree.query([mill["x"], mill["y"]])
        vertex = int(vertex)
        next_vertex = int(vertices["vertex_id"].max()) + 1 + index
        vertices = pd.concat(
            [
                vertices,
                pd.DataFrame([{"vertex_id": next_vertex, "X": mill["x"], "Y": mill["y"]}]),
            ],
            ignore_index=True,
        )
        existing = index == 0
        segments = pd.concat(
            [
                segments,
                pd.DataFrame(
                    [
                        {
                            "segment_id": int(segments["segment_id"].max()) + 1,
                            "from_vertex": next_vertex,
                            "to_vertex": vertex,
                            "length_m": float(distance),
                            "haul_cost": float(distance) / 1000.0
                            * (HAUL_EXISTING if existing else HAUL_POTENTIAL),
                            "build_cost": 0.0 if existing else float(distance) / 1000.0 * ROAD_BUILD_PER_KM,
                            "maintain_cost": 0.0 if existing else float(distance) / 1000.0 * ROAD_MAINTAIN_PER_KM,
                            "road_type": "existing_backbone" if existing else "potential_mill_connector",
                            "source_kind": "existing" if existing else "potential",
                        }
                    ]
                ),
            ],
            ignore_index=True,
        )
        destinations.append(
            {"name": f"destination.mill_{mill['facility']}", "vertex_id": next_vertex}
        )
        if existing:
            nearest_mill_vertex = vertex
    destinations = pd.DataFrame(destinations)

    # Backbone: mark the shortest grid path from the TSA centroid to the nearest
    # mill as existing.  This is the strategic existing-road abstraction.
    centre = (float(blocks["x"].mean()), float(blocks["y"].mean()))
    _distance, centre_vertex = tree.query(centre)
    if nearest_mill_vertex is not None and centre_vertex is not None:
        grid = segments[segments["road_type"] == "potential_lattice"]
        size = int(vertices["vertex_id"].max()) + 1
        graph = coo_matrix(
            (
                np.r_[grid["length_m"].to_numpy(), grid["length_m"].to_numpy()],
                (
                    np.r_[grid["from_vertex"].to_numpy(), grid["to_vertex"].to_numpy()],
                    np.r_[grid["to_vertex"].to_numpy(), grid["from_vertex"].to_numpy()],
                ),
            ),
            shape=(size, size),
        ).tocsr()
        _dist, predecessors = dijkstra(
            graph, indices=int(centre_vertex), return_predecessors=True
        )
        node = int(nearest_mill_vertex)
        backbone_edges = set()
        while node != int(centre_vertex) and predecessors[node] >= 0:
            parent = int(predecessors[node])
            backbone_edges.add(frozenset((node, parent)))
            node = parent
        for index, segment in segments.iterrows():
            if segment["road_type"] != "potential_lattice":
                continue
            edge = frozenset((int(segment["from_vertex"]), int(segment["to_vertex"])))
            if edge in backbone_edges:
                segments.at[index, "build_cost"] = 0.0
                segments.at[index, "maintain_cost"] = 0.0
                segments.at[index, "haul_cost"] = (
                    float(segment["length_m"]) / 1000.0 * HAUL_EXISTING
                )
                segments.at[index, "road_type"] = "existing_backbone"
                segments.at[index, "source_kind"] = "existing"

    # Block spurs.
    linkages = []
    block_vertices = []
    for index, block in blocks.iterrows():
        distance, vertex = tree.query([block["x"], block["y"]])
        next_vertex = int(vertices["vertex_id"].max()) + 1
        vertices = pd.concat(
            [
                vertices,
                pd.DataFrame([{"vertex_id": next_vertex, "X": block["x"], "Y": block["y"]}]),
            ],
            ignore_index=True,
        )
        segments = pd.concat(
            [
                segments,
                pd.DataFrame(
                    [
                        {
                            "segment_id": int(segments["segment_id"].max()) + 1,
                            "from_vertex": next_vertex,
                            "to_vertex": int(vertex),
                            "length_m": float(distance),
                            "haul_cost": float(distance) / 1000.0 * HAUL_POTENTIAL,
                            "build_cost": float(distance) / 1000.0 * ROAD_BUILD_PER_KM,
                            "maintain_cost": float(distance) / 1000.0 * ROAD_MAINTAIN_PER_KM,
                            "road_type": "potential_spur",
                            "source_kind": "potential",
                        }
                    ]
                ),
            ],
            ignore_index=True,
        )
        linkages.append(
            {
                "block_id": int(block["block_id"]),
                "vertex_id": next_vertex,
                "spur_km": float(distance) / 1000.0,
            }
        )
        block_vertices.append(next_vertex)
    linkages = pd.DataFrame(linkages)

    # Route distances and haul costs from each mill to each block vertex.
    size = int(vertices["vertex_id"].max()) + 1
    rows_idx = np.r_[segments["from_vertex"].to_numpy(), segments["to_vertex"].to_numpy()]
    cols_idx = np.r_[segments["to_vertex"].to_numpy(), segments["from_vertex"].to_numpy()]
    length_graph = coo_matrix(
        (
            np.r_[segments["length_m"].to_numpy(), segments["length_m"].to_numpy()],
            (rows_idx, cols_idx),
        ),
        shape=(size, size),
    ).tocsr()
    cost_graph = coo_matrix(
        (
            np.r_[segments["haul_cost"].to_numpy(), segments["haul_cost"].to_numpy()],
            (rows_idx, cols_idx),
        ),
        shape=(size, size),
    ).tocsr()
    mill_vertices = destinations["vertex_id"].to_numpy()
    distance_paths = dijkstra(length_graph, indices=mill_vertices)
    cost_paths = dijkstra(cost_graph, indices=mill_vertices)
    route_rows = []
    for index, link in linkages.iterrows():
        for m, mill in destinations.iterrows():
            route_rows.append(
                {
                    "block_id": int(link["block_id"]),
                    "facility": mill["name"].removeprefix("destination.mill_"),
                    "distance_km": float(distance_paths[m, int(link["vertex_id"])]) / 1000.0,
                    "route_cost_per_m3": float(cost_paths[m, int(link["vertex_id"])]),
                }
            )
    routes = pd.DataFrame(route_rows)
    return vertices, segments, destinations, linkages, routes


def _solve_lp(
    blocks: pd.DataFrame,
    mills: pd.DataFrame,
    routes: pd.DataFrame,
    supply_row: pd.Series,
    mode: str,
) -> tuple[pd.DataFrame, dict[str, object]]:
    """Solve the block-to-mill transport LP.

    Parameters
    ----------
    blocks : pandas.DataFrame
        Blocks with volume.
    mills : pandas.DataFrame
        Mills with capacity.
    routes : pandas.DataFrame
        Block-to-mill distances and haul costs.
    supply_row : pandas.Series
        TSA supply row.
    mode : str
        ``min_cost`` or ``max_profit``.

    Returns
    -------
    tuple of pandas.DataFrame and dict
        Flow table and summary.
    """
    rows = []
    for block in blocks.itertuples(index=False):
        for mill in mills.itertuples(index=False):
            route = routes[
                (routes["block_id"] == int(block.block_id))
                & (routes["facility"] == mill.facility)
            ]
            if route.empty:
                continue
            distance = float(route["distance_km"].iloc[0])
            if not {
                "haul_cost_per_m3",
                "build_cost_per_m3",
                "maintain_cost_per_m3",
            } <= set(route.columns):
                raise ValueError(
                    "block_routes.csv is missing route-specific haul/build/"
                    "maintain cost columns; rebuild the bundle with "
                    "scripts/rebuild_real_block_routes.py"
                )
            haul = float(route["haul_cost_per_m3"].iloc[0])
            build = float(route["build_cost_per_m3"].iloc[0])
            maintain = float(route["maintain_cost_per_m3"].iloc[0])
            rows.append(
                {
                    "block_id": int(block.block_id),
                    "facility": mill.facility,
                    "distance_km": distance,
                    "haul_cost_per_m3": haul,
                    "build_cost_per_m3": build,
                    "maintain_cost_per_m3": maintain,
                    "road_cost_per_m3": build + maintain,
                    "cost": HARVEST_COST + haul + build + maintain,
                }
            )
    variables = pd.DataFrame(rows)
    if variables.empty:
        return pd.DataFrame(), {"mode": mode, "harvest_m3": 0.0}
    n = len(variables)
    price = (
        float(supply_row["sawlog_share"]) * SAWLOG_PRICE
        + float(supply_row["pulp_share"]) * PULP_PRICE
    )
    objective = variables["cost"].to_numpy() if mode == "min_cost" else -(price - variables["cost"].to_numpy())
    a_ub = []
    b_ub = []
    # Block supply.
    for block_id, group in variables.groupby("block_id"):
        row = np.zeros(n)
        row[group.index.to_numpy()] = 1.0
        a_ub.append(row)
        b_ub.append(float(blocks.loc[blocks["block_id"] == block_id, "volume_m3"].iloc[0]))
    # Mill capacity.
    for facility, group in variables.groupby("facility"):
        row = np.zeros(n)
        row[group.index.to_numpy()] = 1.0
        a_ub.append(row)
        mill = mills[mills["facility"] == facility].iloc[0]
        capacity = float(mill["log_infeed_m3_y"]) if mill["facility_class"] != "PAP" else float(mill["chip_infeed_bdmt_y"])
        b_ub.append(max(capacity, 1.0))
    annual_supply = float(blocks["volume_m3"].sum())
    target = float(supply_row["aac_m3_per_year"]) * TARGET_FRACTION
    a_eq = None
    b_eq = None
    if mode == "min_cost":
        a_eq = np.ones((1, n))
        b_eq = np.array([target])
    else:
        row = np.ones(n)
        a_ub.append(row)
        b_ub.append(float(supply_row["aac_m3_per_year"]))
    result = linprog(
        objective,
        A_ub=np.asarray(a_ub),
        b_ub=np.asarray(b_ub),
        A_eq=a_eq,
        b_eq=b_eq,
        bounds=[(0.0, None)] * n,
        method="highs",
    )
    if not result.success:
        return pd.DataFrame(), {"mode": mode, "status": result.message}
    variables["volume_m3"] = result.x
    variables = variables[variables["volume_m3"] > 1e-6].copy()
    variables["harvest_cost"] = variables["volume_m3"] * HARVEST_COST
    variables["haul_cost"] = variables["volume_m3"] * variables["haul_cost_per_m3"]
    variables["build_cost"] = variables["volume_m3"] * variables["build_cost_per_m3"]
    variables["maintain_cost"] = variables["volume_m3"] * variables["maintain_cost_per_m3"]
    variables["road_cost"] = variables["build_cost"] + variables["maintain_cost"]
    variables["revenue"] = variables["volume_m3"] * price
    variables["net"] = (
        variables["revenue"]
        - variables["harvest_cost"]
        - variables["haul_cost"]
        - variables["road_cost"]
    )
    summary = {
        "mode": mode,
        "status": result.message,
        "harvest_m3": round(float(variables["volume_m3"].sum()), 1),
        "harvest_pct_aac": round(
            float(variables["volume_m3"].sum()) / float(supply_row["aac_m3_per_year"]) * 100.0, 2
        ),
        "mills": int(variables["facility"].nunique()),
        "harvest_cost": round(float(variables["harvest_cost"].sum()), 1),
        "haul_cost": round(float(variables["haul_cost"].sum()), 1),
        "build_cost": round(float(variables["build_cost"].sum()), 1),
        "maintain_cost": round(float(variables["maintain_cost"].sum()), 1),
        "road_cost": round(float(variables["road_cost"].sum()), 1),
        "revenue": round(float(variables["revenue"].sum()), 1),
        "net": round(float(variables["net"].sum()), 1),
    }
    return variables, summary


def main() -> int:
    """Build all bundles and write the batch summary.

    Returns
    -------
    int
        Process exit status.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=0, help="Diagnostic TSA limit (0 = all).")
    args = parser.parse_args()
    supply = pd.read_csv(SUPPLY)
    rows = []
    bundles = 0
    for row in supply.itertuples(index=False):
        if row.slug in {"tsa-46", "tsa-47"}:
            continue
        instance = INSTANCES / row.slug
        if not (instance / "instance.json").exists():
            continue
        blocks = _first_period(instance)
        if blocks.empty:
            continue
        centre = (float(blocks["x"].mean()), float(blocks["y"].mean()))
        mills = _mills(centre, pd.Series(row._asdict()))
        bundle = OUT / row.slug
        old_summary: dict = {}
        if (bundle / "summary.json").is_file():
            try:
                old_summary = json.loads((bundle / "summary.json").read_text())
            except (OSError, json.JSONDecodeError):
                old_summary = {}
        preserve_roads = (
            str(old_summary.get("road_scope", "")) == "TSA boundary"
            or "DRA/FTEN" in str(old_summary.get("road_source", ""))
            or str(old_summary.get("road_source", "")).startswith(
                ("potential-only", "TSA 23 c5", "TSA 27 DRA")
            )
        )
        preserved: dict[Path, bytes] = {}
        real_routes = None
        real_linkages = None
        if preserve_roads:
            for name in (
                "vertices.csv",
                "segments.csv",
                "destinations.csv",
                "linkages.csv",
                "spurs.csv",
            ):
                path = bundle / "road_network" / name
                if path.is_file():
                    preserved[path] = path.read_bytes()
            if (bundle / "block_routes.csv").is_file():
                preserved[bundle / "block_routes.csv"] = (
                    bundle / "block_routes.csv"
                ).read_bytes()
                real_routes = pd.read_csv(bundle / "block_routes.csv")
            if (bundle / "road_network" / "linkages.csv").is_file():
                real_linkages = pd.read_csv(
                    bundle / "road_network" / "linkages.csv"
                )
        vertices, segments, destinations, linkages, routes = _grid(blocks, mills)
        if real_routes is not None:
            routes = real_routes
        # Add the potential-spur length per block from the linkage table.
        linkage_source = real_linkages if real_linkages is not None else linkages
        spur = linkage_source.set_index("block_id")["spur_km"].to_dict()
        blocks["spur_km"] = blocks["block_id"].map(spur).fillna(0.0)
        bundle.mkdir(parents=True, exist_ok=True)
        (bundle / "road_network").mkdir(exist_ok=True)
        vertices.to_csv(bundle / "road_network/vertices.csv", index=False)
        segments.to_csv(bundle / "road_network/segments.csv", index=False)
        destinations.to_csv(bundle / "road_network/destinations.csv", index=False)
        linkages.to_csv(bundle / "road_network/linkages.csv", index=False)
        routes.to_csv(bundle / "block_routes.csv", index=False)
        blocks[["block_id", "area_ha", "volume_m3", "x", "y"]].to_csv(
            bundle / "blocks.csv", index=False
        )
        mills.to_csv(bundle / "facilities.csv", index=False)
        has_route_costs = {
            "build_cost_per_m3",
            "maintain_cost_per_m3",
            "haul_cost_per_m3",
        } <= set(routes.columns)
        allocation_path = bundle / "road_network/route_cost_allocation.csv"
        if has_route_costs:
            volume_by_block = blocks.set_index("block_id")["volume_m3"].to_dict()
            allocation = routes[
                [
                    "block_id",
                    "facility",
                    "build_cost_per_m3",
                    "maintain_cost_per_m3",
                    "haul_cost_per_m3",
                ]
            ].copy()
            allocation["destination"] = "destination.mill_" + allocation["facility"].astype(str)
            allocation["volume_m3"] = allocation["block_id"].map(volume_by_block)
            allocation["build_cost_cad"] = (
                allocation["build_cost_per_m3"] * allocation["volume_m3"]
            )
            allocation["maintain_cost_cad"] = (
                allocation["maintain_cost_per_m3"] * allocation["volume_m3"]
            )
            allocation = allocation[
                [
                    "block_id",
                    "destination",
                    "volume_m3",
                    "build_cost_cad",
                    "maintain_cost_cad",
                    "haul_cost_per_m3",
                ]
            ]
            allocation.to_csv(allocation_path, index=False)
        route_accounts = []
        duplicate_accounts = []
        build_kind = "allocated_build" if has_route_costs else "build"
        maintain_kind = "allocated_maintain" if has_route_costs else "maintain"
        haul_kind = "allocated_haul" if has_route_costs else "haul"
        kind_map = {
            "build": build_kind,
            "maintain": maintain_kind,
            "haul": haul_kind,
        }
        for mill in mills.itertuples(index=False):
            destination = f"destination.mill_{mill.facility}"
            for kind in ("build", "maintain", "haul"):
                route_accounts.append(
                    {
                        "destination": destination,
                        "kind": kind_map[kind],
                        "account": f"route.mill_{mill.facility}.{kind}",
                    }
                )
                duplicate_accounts.append(
                    {
                        "master": f"route.mill_{mill.facility}.{kind}",
                        "target": f"route.Total.{kind}",
                    }
                )
                duplicate_accounts.append(
                    {
                        "master": f"route.mill_{mill.facility}.{kind}",
                        "target": "economic.cost",
                        "factor": -1.0,
                    }
                )
            route_accounts.append(
                {
                    "destination": destination,
                    "kind": "volume",
                    "account": f"product.mill_{mill.facility}.Yield",
                    "product": "product.HarvestedVolume.managed.Total.CC",
                }
            )
            duplicate_accounts.append(
                {
                    "master": f"product.mill_{mill.facility}.Yield",
                    "target": "economic.revenue",
                    "factor": 0.70 * SAWLOG_PRICE + 0.30 * PULP_PRICE,
                }
            )
        duplicate_accounts.append(
            {
                "master": "product.HarvestedVolume.managed.Total.CC",
                "target": "economic.cost",
                "factor": -HARVEST_COST,
            }
        )
        (bundle / "route.yaml").write_text(
            yaml.safe_dump(
                {
                    "route": {
                        "segments": "road_network/segments.csv",
                        "vertices": "road_network/vertices.csv",
                        "destinations": "road_network/destinations.csv",
                        "linkages": "road_network/linkages.csv",
                        "initial_roads": "all",
                        **(
                            {"cost_allocation": "road_network/route_cost_allocation.csv"}
                            if has_route_costs
                            else {}
                        ),
                    },
                    "route_accounts": route_accounts,
                    "duplicate_accounts": duplicate_accounts,
                },
                sort_keys=False,
            )
        )
        for path, data in preserved.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        summary = {
            "schema": "fresh.supply_chain.tsa_bundle.v1",
            "tsa": row.tsa,
            "name": row.name,
            "blocks": int(len(blocks)),
            "aac_m3_per_year": float(row.aac_m3_per_year),
            "mills": int(len(mills)),
            "segments": int(len(segments)),
            "existing_segments": int((segments["source_kind"] == "existing").sum()),
            "potential_segments": int((segments["source_kind"] == "potential").sum()),
            "network": "strategic lattice with existing backbone and potential spurs",
            "ws4_route_cost_allocation": (
                "road_network/route_cost_allocation.csv" if has_route_costs else None
            ),
            "ws4_route_cost_pairs": int(len(routes)) if has_route_costs else 0,
        }
        if preserve_roads:
            summary["road_destinations"] = old_summary.get("mills")
            for key in (
                "road_source",
                "network",
                "road_scope",
                "linkage_scope",
                "segments",
                "existing_segments",
                "potential_segments",
                "road_fixture",
                "road_bridge_segments",
                "block_routes_source",
                "block_routes_method",
                "block_route_scope",
                "block_route_cost_scope",
                "block_route_cost_reconciliation",
                "block_route_pairs",
                "block_route_graph_pairs",
                "block_route_real_pairs",
                "block_route_bridge_pairs",
                "block_route_fallback_pairs",
            ):
                if key in old_summary:
                    summary[key] = old_summary[key]
        min_flows, min_summary = _solve_lp(blocks, mills, routes, pd.Series(row._asdict()), "min_cost")
        max_flows, max_summary = _solve_lp(blocks, mills, routes, pd.Series(row._asdict()), "max_profit")
        min_flows.to_csv(bundle / "min_cost_flows.csv", index=False)
        max_flows.to_csv(bundle / "max_profit_flows.csv", index=False)
        annual_target = float(row.aac_m3_per_year) * TARGET_FRACTION
        mill_targets = (
            min_flows.groupby("facility")["volume_m3"].sum().to_dict()
            if not min_flows.empty
            else {}
        )
        targets = []
        annual_revenue = float(min_summary.get("revenue") or 0.0)
        annual_cost = (
            float(min_summary.get("harvest_cost") or 0.0)
            + float(min_summary.get("haul_cost") or 0.0)
            + float(min_summary.get("road_cost") or 0.0)
        )
        for period in range(1, 11):
            targets.append(
                {
                    "account": "product.HarvestedVolume.managed.Total.CC",
                    "period": period,
                    "period_width": 1,
                    "minimum": round(annual_target, 3),
                    "shape": "non_linear",
                    "active": True,
                    "normalization": "auto",
                    "priority": 1,
                }
            )
            targets.append(
                {
                    "account": "route.Total.build",
                    "period": period,
                    "period_width": 1,
                    "maximum": 50000000.0,
                    "shape": "non_linear",
                    "active": True,
                    "normalization": "auto",
                    "priority": 2,
                }
            )
            targets.append(
                {
                    "account": "route.Total.maintain",
                    "period": period,
                    "period_width": 1,
                    "maximum": 10000000.0,
                    "shape": "non_linear",
                    "active": True,
                    "normalization": "auto",
                    "priority": 2,
                }
            )
            targets.append(
                {
                    "account": "economic.revenue",
                    "period": period,
                    "period_width": 1,
                    "minimum": round(annual_revenue, 3),
                    "shape": "non_linear",
                    "active": True,
                    "normalization": "auto",
                    "priority": 2,
                }
            )
            targets.append(
                {
                    "account": "economic.cost",
                    "period": period,
                    "period_width": 1,
                    "minimum": round(-annual_cost, 3),
                    "shape": "non_linear",
                    "active": True,
                    "normalization": "auto",
                    "priority": 2,
                }
            )
            for facility, volume in mill_targets.items():
                targets.append(
                    {
                        "account": f"product.mill_{facility}.Yield",
                        "period": period,
                        "period_width": 1,
                        "minimum": round(float(volume), 3),
                        "shape": "non_linear",
                        "active": True,
                        "normalization": "auto",
                        "priority": 1,
                    }
                )
        (bundle / "targets_ws4.yaml").write_text(
            yaml.safe_dump({"targets": targets}, sort_keys=False)
        )
        summary["min_cost"] = min_summary
        summary["max_profit"] = max_summary
        (bundle / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
        rows.append(
            {
                "tsa": row.tsa,
                "slug": row.slug,
                "name": row.name,
                "aac_m3_per_year": row.aac_m3_per_year,
                "blocks": summary["blocks"],
                "mills": summary["mills"],
                "min_cost_harvest_m3": min_summary.get("harvest_m3"),
                "min_cost_net": min_summary.get("net"),
                "max_profit_harvest_m3": max_summary.get("harvest_m3"),
                "max_profit_net": max_summary.get("net"),
            }
        )
        bundles += 1
        if args.limit and bundles >= args.limit:
            break
    BATCH.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(BATCH, index=False)
    print(json.dumps({"bundles": bundles, "batch": str(BATCH)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
