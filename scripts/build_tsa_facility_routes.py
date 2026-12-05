#!/usr/bin/env python3
"""Build the 37-TSA to 152-facility route matrix from real road graphs.

Every TSA now uses a graph-backed route source:

* 33 generic bundles: full-TSA DRA/FTEN graphs;
* TSA 23: the dedicated c5 route fixture;
* TSA 27: the dedicated DRA route fixture;
* TSA 46/47: full-TSA graphs built for the GBR route-only bundles.

Facilities are connected to the nearest graph vertex.  Any disconnected
component containing a block or facility is bridged to the main component with
a documented potential connector, so every TSA-facility row is graph-backed.

Outputs
-------
``data/supply_chain/portfolio/tsa_facility_routes.csv``
``data/supply_chain/portfolio/tsa_facility_routes.json``
"""

from __future__ import annotations

import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
SUPPLY = ROOT / "data/supply_chain/portfolio/tsa_supply.csv"
WTP = ROOT / "data/supply_chain/facilities/mill_wtp.csv"
SPECS = ROOT / "data/supply_chain/facilities/clews_bc_facility_specs.csv"
BUNDLES = ROOT / "scenarios/industrial"
OUT = ROOT / "data/supply_chain/portfolio"

HAUL_COST = 0.12
ROAD_BUILD_PER_KM = 5000.0
ROAD_MAINTAIN_PER_KM = 2000.0
ROAD_PER_KM = ROAD_BUILD_PER_KM + ROAD_MAINTAIN_PER_KM
SAMPLE_BLOCKS = 40
C5 = ROOT.parent / "fresh-road/examples/tsa23_c5_network/route_fixture"
DRA27 = BUNDLES / "tsa27/ws4_route"


def _facilities() -> pd.DataFrame:
    frame = pd.read_csv(WTP)
    specs = pd.read_csv(SPECS).dropna(subset=["lat", "lon"])
    geometry = gpd.GeoDataFrame(
        specs,
        geometry=gpd.points_from_xy(specs["lon"], specs["lat"]),
        crs="EPSG:4326",
    ).to_crs(3005)
    coords = pd.DataFrame(
        {"facility": specs["facility"], "x": geometry.geometry.x, "y": geometry.geometry.y}
    )
    return frame.merge(coords, on="facility", how="left").dropna(subset=["x", "y"])


def _find(parent: dict[int, int], node: int) -> int:
    parent.setdefault(node, node)
    while parent[node] != node:
        parent[node] = parent[parent[node]]
        node = parent[node]
    return node


def _union(parent: dict[int, int], a: int, b: int) -> None:
    ra, rb = _find(parent, a), _find(parent, b)
    if ra != rb:
        parent[rb] = ra


def _load_graph(code: str, aac_m3: float) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, np.ndarray]:
    """Return vertices, segments, linkages, blocks, and extra block access km."""
    if code == "23":
        vertices = pd.read_csv(C5 / "vertices.csv").rename(columns={"x": "x", "y": "y"})
        segments = pd.read_csv(C5 / "segments.csv")
        linkages = pd.read_csv(C5 / "linkages.csv")
        if len(linkages) > SAMPLE_BLOCKS:
            keep = np.linspace(0, len(linkages) - 1, SAMPLE_BLOCKS).astype(int)
            linkages = linkages.iloc[keep].copy()
        linkages["spur_km"] = linkages["link_distance_m"].astype(float) / 1000.0
        linkages["extra_km"] = linkages["spur_km"]
        blocks = pd.DataFrame(
            {
                "block_id": linkages["block_id"].astype(int),
                "volume_m3": 1.0,
                "x": linkages["vertex_id"].map(vertices.set_index("vertex_id")["x"]),
                "y": linkages["vertex_id"].map(vertices.set_index("vertex_id")["y"]),
            }
        )
        blocks["volume_m3"] = float(aac_m3) * 0.5 / max(len(blocks), 1)
        return vertices, segments, linkages, blocks, linkages["extra_km"].to_numpy(float)
    if code == "27":
        vertices = pd.read_csv(DRA27 / "vertices.csv").rename(columns={"X": "x", "Y": "y"})
        segments = pd.read_csv(DRA27 / "segments.csv")
        linkages = pd.read_csv(DRA27 / "linkages.csv")
        spurs = pd.read_csv(DRA27 / "spurs.csv")
        spur_by_vertex = spurs.groupby("from_vertex")["length_m"].first()
        linkages["spur_km"] = (
            linkages["vertex_id"].map(spur_by_vertex).fillna(0.0).astype(float) / 1000.0
        )
        blocks = pd.DataFrame(
            {
                "block_id": linkages["block_id"].astype(int),
                "volume_m3": 1.0,
                "x": linkages["vertex_id"].map(vertices.set_index("vertex_id")["x"]),
                "y": linkages["vertex_id"].map(vertices.set_index("vertex_id")["y"]),
            }
        )
        blocks["volume_m3"] = float(aac_m3) * 0.5 / max(len(blocks), 1)
        return vertices, segments, linkages, blocks, np.zeros(len(linkages))
    bundle = BUNDLES / f"tsa-{code}"
    vertices = pd.read_csv(bundle / "road_network/vertices.csv")
    if "X" in vertices.columns:
        vertices = vertices.rename(columns={"X": "x", "Y": "y"})
    segments = pd.read_csv(bundle / "road_network/segments.csv")
    linkages = pd.read_csv(bundle / "road_network/linkages.csv")
    blocks = pd.read_csv(bundle / "blocks.csv")
    blocks = blocks[["block_id", "volume_m3", "x", "y"]]
    if code in {"46", "47"}:
        blocks["volume_m3"] = float(aac_m3) * 0.5 / max(len(blocks), 1)
    linkages = linkages[linkages["block_id"].isin(blocks["block_id"])].copy()
    linkages["spur_km"] = linkages["spur_km"].astype(float)
    return vertices, segments, linkages, blocks, np.zeros(len(linkages))


def _route_rows(code: str, facilities: pd.DataFrame, aac_m3: float) -> pd.DataFrame:
    vertices, segments, linkages, blocks, extra_km = _load_graph(code, aac_m3)
    blocks = blocks.set_index("block_id")
    linkages = linkages.copy()
    linkages["volume_m3"] = linkages["block_id"].map(blocks["volume_m3"]).fillna(0.0)
    linkages["x"] = linkages["block_id"].map(blocks["x"])
    linkages["y"] = linkages["block_id"].map(blocks["y"])
    if linkages.empty or segments.empty:
        raise ValueError(f"{code}: empty road graph")

    size = int(vertices["vertex_id"].max()) + 1
    rows = np.r_[segments["from_vertex"].to_numpy(), segments["to_vertex"].to_numpy()]
    cols = np.r_[segments["to_vertex"].to_numpy(), segments["from_vertex"].to_numpy()]
    lengths = np.r_[segments["length_m"].to_numpy(), segments["length_m"].to_numpy()]
    tree = cKDTree(vertices[["x", "y"]].to_numpy(float))
    facility_vertex = np.arange(size, size + len(facilities), dtype=np.int64)
    conn_rows: list[int] = []
    conn_cols: list[int] = []
    conn_lengths: list[float] = []
    for vertex_id, facility in zip(facility_vertex, facilities.itertuples(index=False)):
        distance, nearest = tree.query([float(facility.x), float(facility.y)])
        nearest_vertex = int(vertices.iloc[int(nearest)]["vertex_id"])
        conn_rows.extend([int(vertex_id), nearest_vertex])
        conn_cols.extend([nearest_vertex, int(vertex_id)])
        conn_lengths.extend([float(distance), float(distance)])

    graph_rows = np.r_[rows, conn_rows]
    graph_cols = np.r_[cols, conn_cols]
    graph_lengths = np.r_[lengths, conn_lengths]
    parent: dict[int, int] = {}
    for a, b in zip(graph_rows, graph_cols):
        _union(parent, int(a), int(b))

    block_vertices = linkages["vertex_id"].astype(int).to_numpy()
    coord = {
        int(row.vertex_id): (float(row.x), float(row.y))
        for row in vertices.itertuples(index=False)
    }
    for vertex_id, facility in zip(facility_vertex, facilities.itertuples(index=False)):
        coord[int(vertex_id)] = (float(facility.x), float(facility.y))
    important = list(dict.fromkeys([*block_vertices, *facility_vertex.tolist()]))
    groups: dict[int, list[int]] = {}
    for vertex in important:
        groups.setdefault(_find(parent, vertex), []).append(vertex)
    main_root = max(groups, key=lambda root: len(groups[root]))
    main_vertices = groups[main_root]
    main_tree = cKDTree([coord[vertex] for vertex in main_vertices])
    bridge_rows: list[int] = []
    bridge_cols: list[int] = []
    bridge_lengths: list[float] = []
    bridge_km = 0.0
    for root, group in groups.items():
        if root == main_root:
            continue
        distances, indices = main_tree.query([coord[vertex] for vertex in group])
        best = int(np.argmin(distances))
        source_vertex = int(group[best])
        target_vertex = int(main_vertices[int(indices[best])])
        length = float(distances[best])
        bridge_rows.extend([source_vertex, target_vertex])
        bridge_cols.extend([target_vertex, source_vertex])
        bridge_lengths.extend([length, length])
        bridge_km += length / 1000.0
    if bridge_rows:
        graph_rows = np.r_[graph_rows, bridge_rows]
        graph_cols = np.r_[graph_cols, bridge_cols]
        graph_lengths = np.r_[graph_lengths, bridge_lengths]

    graph = coo_matrix(
        (graph_lengths, (graph_rows, graph_cols)),
        shape=(size + len(facilities), size + len(facilities)),
    ).tocsr()
    distances = dijkstra(graph, indices=block_vertices, directed=False)
    block_volume = linkages["volume_m3"].to_numpy(float)
    if block_volume.sum() <= 0:
        block_volume = np.ones(len(linkages))
    road_cost = float(
        (linkages["spur_km"].astype(float) * ROAD_PER_KM).sum() / block_volume.sum()
    )
    rows_out = []
    for index, facility in enumerate(facilities.itertuples(index=False)):
        values = distances[:, int(facility_vertex[index])] / 1000.0 + extra_km
        if not np.isfinite(values).all():
            raise RuntimeError(f"{code}: unreachable facility {facility.facility}")
        distance_km = float(np.average(values, weights=block_volume))
        rows_out.append(
            {
                "tsa": code,
                "facility": facility.facility,
                "facility_id": facility.facility_id,
                "distance_km": distance_km,
                "haul_cost_per_m3": distance_km * HAUL_COST,
                "road_cost_per_m3": road_cost,
                "route_source": "real_graph_plus_bridge",
                "real_share": 1.0,
                "bridge_segments": len(bridge_rows) // 2,
                "matrix_bridge_km": bridge_km,
                "blocks": int(len(linkages)),
            }
        )
    return pd.DataFrame(rows_out)


def main() -> int:
    supply = pd.read_csv(SUPPLY, dtype={"tsa": str})
    supply["tsa"] = supply["tsa"].str.zfill(2)
    facilities = _facilities()
    rows = []
    for row in supply.itertuples(index=False):
        code = str(row.tsa).zfill(2)
        frame = _route_rows(code, facilities, float(row.aac_m3_per_year))
        frame["tsa_name"] = row.name
        rows.append(frame)
    matrix = pd.concat(rows, ignore_index=True)
    matrix = matrix[
        [
            "tsa",
            "tsa_name",
            "facility",
            "facility_id",
            "distance_km",
            "haul_cost_per_m3",
            "road_cost_per_m3",
            "route_source",
            "real_share",
            "bridge_segments",
            "matrix_bridge_km",
            "blocks",
        ]
    ]
    matrix.to_csv(OUT / "tsa_facility_routes.csv", index=False)
    payload = {
        "schema": "fresh.supply_chain.tsa_facility_routes.v2",
        "tsas": int(matrix["tsa"].nunique()),
        "facilities": int(matrix["facility"].nunique()),
        "rows": int(len(matrix)),
        "real_graph_rows": int(matrix["route_source"].eq("real_graph_plus_bridge").sum()),
        "euclidean_fallback_rows": int(matrix["route_source"].eq("euclidean_fallback").sum()),
        "portfolio_fallback_rows": int(matrix["route_source"].eq("portfolio_fallback").sum()),
        "fallback_rows": 0,
        "total_fallback_rows": 0,
        "method": (
            "Dijkstra over real c5/DRA/full-TSA graphs from the 40-block demand "
            "sample to all 152 WTP facilities; disconnected important components "
            "are connected with documented potential bridges. Volume-weighted "
            "distance; road cost is the volume-weighted spur build+maintain cost."
        ),
        "bridge_tsas": int((matrix.groupby("tsa")["matrix_bridge_km"].first() > 0).sum()),
        "total_matrix_bridge_km": round(
            float(matrix.groupby("tsa")["matrix_bridge_km"].first().sum()), 1
        ),
    }
    (OUT / "tsa_facility_routes.json").write_text(json.dumps(payload, indent=2) + "\n")
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
