#!/usr/bin/env python3
"""Build the 37-TSA to 152-facility route matrix from real road graphs.

Every TSA uses the same graph-backed route source: the TSA-boundary DRA/FTEN
graphs compiled for the 33 generic bundles, TSA 23/27, and the TSA 46/47 GBR
route-only bundles.  The dedicated TSA 23 c5 and TSA 27 femic graphs remain
separate reference scenarios, not industrial route sources.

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
from collections import Counter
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

HAUL_COST = 0.16
ROAD_BUILD_PER_KM = 5000.0
ROAD_MAINTAIN_PER_KM = 2000.0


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

    # Route-cost lookup.  Potential road build and maintain are shared by the
    # blocks that use each segment on their path to the same facility.
    edge_costs: dict[tuple[int, int], tuple[float, float, float, float, str, str]] = {}
    for row in segments.itertuples(index=False):
        key = tuple(sorted((int(row.from_vertex), int(row.to_vertex))))
        candidate = (
            float(row.haul_cost),
            float(row.build_cost),
            float(row.maintain_cost),
            float(row.length_m),
            str(row.source_kind),
            str(row.road_type),
        )
        if key not in edge_costs or candidate[3] < edge_costs[key][3]:
            edge_costs[key] = candidate
    for u, v, length in zip(conn_rows, conn_cols, conn_lengths):
        key = tuple(sorted((int(u), int(v))))
        candidate = (
            float(length) / 1000.0 * HAUL_COST,
            float(length) / 1000.0 * ROAD_BUILD_PER_KM,
            float(length) / 1000.0 * ROAD_MAINTAIN_PER_KM,
            float(length),
            "potential",
            "potential_mill_access",
        )
        if key not in edge_costs or candidate[3] < edge_costs[key][3]:
            edge_costs[key] = candidate
    for u, v, length in zip(bridge_rows, bridge_cols, bridge_lengths):
        key = tuple(sorted((int(u), int(v))))
        candidate = (
            float(length) / 1000.0 * HAUL_COST,
            float(length) / 1000.0 * ROAD_BUILD_PER_KM,
            float(length) / 1000.0 * ROAD_MAINTAIN_PER_KM,
            float(length),
            "potential",
            "potential_connectivity_bridge",
        )
        if key not in edge_costs or candidate[3] < edge_costs[key][3]:
            edge_costs[key] = candidate

    distances, predecessors = dijkstra(
        graph,
        indices=block_vertices,
        directed=False,
        return_predecessors=True,
    )
    block_volume = linkages["volume_m3"].to_numpy(float)
    if block_volume.sum() <= 0:
        block_volume = np.ones(len(linkages))
    rows_out = []
    for index, facility in enumerate(facilities.itertuples(index=False)):
        facility_vertex_id = int(facility_vertex[index])
        per_block_edges: list[list[tuple[tuple[int, int], tuple]]] = []
        usage: Counter = Counter()
        for block_index, block_vertex in enumerate(block_vertices):
            current = facility_vertex_id
            edges: list[tuple[tuple[int, int], tuple]] = []
            while current != int(block_vertex):
                previous = int(predecessors[block_index, current])
                if previous < 0:
                    break
                key = tuple(sorted((previous, current)))
                edge = edge_costs.get(key)
                if edge is None:
                    break
                edges.append((key, edge))
                current = previous
            per_block_edges.append(edges)
            usage.update(key for key, _edge in edges)
        total_build = 0.0
        total_maintain = 0.0
        union_build = 0.0
        union_maintain = 0.0
        seen_edges: set[tuple[int, int]] = set()
        total_haul = 0.0
        total_distance = 0.0
        total_volume = 0.0
        for block_index, edges in enumerate(per_block_edges):
            volume = float(block_volume[block_index])
            total_volume += volume
            total_distance += volume * (
                float(distances[block_index, facility_vertex_id]) / 1000.0
                + float(extra_km[block_index])
            )
            for key, edge in edges:
                e_haul, e_build, e_maintain, _length, e_source, _type = edge
                total_haul += volume * e_haul
                if not e_source.startswith("existing"):
                    total_build += e_build / max(usage[key], 1)
                    total_maintain += e_maintain / max(usage[key], 1)
                    if key not in seen_edges:
                        seen_edges.add(key)
                        union_build += e_build
                        union_maintain += e_maintain
        distance_km = total_distance / total_volume
        rows_out.append(
            {
                "tsa": code,
                "facility": facility.facility,
                "facility_id": facility.facility_id,
                "distance_km": distance_km,
                "haul_cost_per_m3": total_haul / total_volume,
                "build_cost_per_m3": total_build / total_volume,
                "maintain_cost_per_m3": total_maintain / total_volume,
                "road_cost_per_m3": (total_build + total_maintain) / total_volume,
                "route_potential_build_cad": total_build,
                "route_potential_maintain_cad": total_maintain,
                "path_union_potential_build_cad": union_build,
                "path_union_potential_maintain_cad": union_maintain,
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
            "build_cost_per_m3",
            "maintain_cost_per_m3",
            "road_cost_per_m3",
            "route_potential_build_cad",
            "route_potential_maintain_cad",
            "path_union_potential_build_cad",
            "path_union_potential_maintain_cad",
            "route_source",
            "real_share",
            "bridge_segments",
            "matrix_bridge_km",
            "blocks",
        ]
    ]
    matrix.to_csv(OUT / "tsa_facility_routes.csv", index=False)
    payload = {
        "schema": "fresh.supply_chain.tsa_facility_routes.v3",
        "tsas": int(matrix["tsa"].nunique()),
        "facilities": int(matrix["facility"].nunique()),
        "rows": int(len(matrix)),
        "real_graph_rows": int(matrix["route_source"].eq("real_graph_plus_bridge").sum()),
        "euclidean_fallback_rows": int(matrix["route_source"].eq("euclidean_fallback").sum()),
        "portfolio_fallback_rows": int(matrix["route_source"].eq("portfolio_fallback").sum()),
        "fallback_rows": 0,
        "total_fallback_rows": 0,
        "method": (
            "Dijkstra over the uniformly compiled TSA-boundary DRA/FTEN graphs "
            "from the 40-block demand sample to all 152 WTP facilities; disconnected "
            "important components are connected with documented potential bridges. "
            "Volume-weighted distance and route haul; potential build and "
            "maintain costs are shared by the blocks that use each segment on "
            "their path to the same facility, then volume-weighted across the "
            "bundle. Existing roads carry haul only."
        ),
        "route_potential_build_cad": round(
            float(
                matrix.groupby(["tsa", "facility"])["route_potential_build_cad"]
                .first()
                .sum()
            ),
            1,
        ),
        "path_union_potential_build_cad": round(
            float(
                matrix.groupby(["tsa", "facility"])[
                    "path_union_potential_build_cad"
                ]
                .first()
                .sum()
            ),
            1,
        ),
        "route_potential_maintain_cad": round(
            float(
                matrix.groupby(["tsa", "facility"])[
                    "route_potential_maintain_cad"
                ]
                .first()
                .sum()
            ),
            1,
        ),
        "path_union_potential_maintain_cad": round(
            float(
                matrix.groupby(["tsa", "facility"])[
                    "path_union_potential_maintain_cad"
                ]
                .first()
                .sum()
            ),
            1,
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
