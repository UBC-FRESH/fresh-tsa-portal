#!/usr/bin/env python3
"""Rebuild block-to-mill routes from the real TSA road graphs.

For each industrial bundle with a real-road summary, this script:

1. loads ``road_network/{segments,vertices,linkages}.csv``;
2. connects each bundle facility to its nearest road vertex;
3. runs Dijkstra over the real graph from the facilities to the block spurs;
4. writes ``block_routes.csv`` in the schema used by the industrial LP;
5. records the method and real-graph/fallback pair counts in ``summary.json``.

The LP uses route-specific haul, potential build, and potential maintain costs.
Potential road costs are shared by the blocks that use each segment on their
route to a facility, so common lattice and bridge costs are not double counted
inside a bundle.

Usage:
    python scripts/rebuild_real_block_routes.py --tsas 01
    python scripts/rebuild_real_block_routes.py --all
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
BUNDLES = ROOT / "scenarios/industrial"
HAUL_POTENTIAL = 0.16
ROAD_BUILD_PER_KM = 5000.0
ROAD_MAINTAIN_PER_KM = 2000.0
CIRCUITY = 1.20


def _real_bundles() -> list[Path]:
    paths = []
    for path in sorted(BUNDLES.glob("tsa-[0-9][0-9]")):
        summary = path / "summary.json"
        if not summary.is_file():
            continue
        payload = json.loads(summary.read_text())
        source = str(payload.get("road_source", ""))
        if (
            "DRA/FTEN" in source
            or "potential-only" in source
            or payload.get("road_scope") == "TSA boundary"
        ):
            paths.append(path)
    return paths


def _xy(frame: pd.DataFrame) -> pd.DataFrame:
    if "X" in frame.columns and "Y" in frame.columns:
        return frame.rename(columns={"X": "x", "Y": "y"})
    return frame


def rebuild(path: Path) -> dict:
    network = path / "road_network"
    vertices = _xy(pd.read_csv(network / "vertices.csv"))
    segments = pd.read_csv(network / "segments.csv")
    linkages = pd.read_csv(network / "linkages.csv")
    blocks = pd.read_csv(path / "blocks.csv")
    facilities = pd.read_csv(path / "facilities.csv").dropna(subset=["lat", "lon"])
    if "x" not in facilities.columns or "y" not in facilities.columns:
        import geopandas as gpd

        geometry = gpd.GeoDataFrame(
            facilities,
            geometry=gpd.points_from_xy(facilities["lon"], facilities["lat"]),
            crs="EPSG:4326",
        ).to_crs(3005)
        facilities["x"] = geometry.geometry.x
        facilities["y"] = geometry.geometry.y

    size = int(vertices["vertex_id"].max()) + 1
    rows = np.r_[segments["from_vertex"].to_numpy(), segments["to_vertex"].to_numpy()]
    cols = np.r_[segments["to_vertex"].to_numpy(), segments["from_vertex"].to_numpy()]
    lengths = np.r_[segments["length_m"].to_numpy(), segments["length_m"].to_numpy()]
    tree = cKDTree(vertices[["x", "y"]].to_numpy(float))
    facility_vertices: dict[str, int] = {}
    conn_rows: list[int] = []
    conn_cols: list[int] = []
    conn_lengths: list[float] = []
    for row in facilities.itertuples(index=False):
        distance, nearest = tree.query([float(row.x), float(row.y)])
        vertex_id = size + len(facility_vertices)
        facility_vertices[str(row.facility)] = vertex_id
        conn_rows.extend([vertex_id, int(vertices.iloc[int(nearest)]["vertex_id"])])
        conn_cols.extend([int(vertices.iloc[int(nearest)]["vertex_id"]), vertex_id])
        conn_lengths.extend([float(distance), float(distance)])
    shape = (size + len(facilities), size + len(facilities))
    graph = coo_matrix(
        (
            np.r_[lengths, conn_lengths],
            (np.r_[rows, conn_rows], np.r_[cols, conn_cols]),
        ),
        shape=shape,
    ).tocsr()
    bridge_mask = segments.get(
        "road_type", pd.Series(index=segments.index, dtype=object)
    ).eq("potential_connectivity_bridge")
    real_rows = segments.loc[~bridge_mask]
    real_graph = coo_matrix(
        (
            np.r_[
                real_rows["from_vertex"].to_numpy(),
                real_rows["to_vertex"].to_numpy(),
                conn_lengths,
            ],
            (
                np.r_[
                    real_rows["from_vertex"].to_numpy(),
                    real_rows["to_vertex"].to_numpy(),
                    conn_rows,
                ],
                np.r_[
                    real_rows["to_vertex"].to_numpy(),
                    real_rows["from_vertex"].to_numpy(),
                    conn_cols,
                ],
            ),
        ),
        shape=shape,
    ).tocsr()
    facility_ids = list(facility_vertices.values())
    facility_names = list(facility_vertices)
    distances, predecessors = dijkstra(
        graph,
        indices=facility_ids,
        directed=False,
        return_predecessors=True,
    )
    real_distances = dijkstra(real_graph, indices=facility_ids, directed=False)
    # Edge lookup for path-cost accumulation.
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
        # Facility access connectors are potential roads.
        candidate = (
            float(length) / 1000.0 * HAUL_POTENTIAL,
            float(length) / 1000.0 * 5000.0,
            float(length) / 1000.0 * 2000.0,
            float(length),
            "potential",
            "potential_mill_access",
        )
        if key not in edge_costs or candidate[3] < edge_costs[key][3]:
            edge_costs[key] = candidate

    links = linkages.set_index("block_id")
    blocks = blocks.set_index("block_id")
    # First pass: recover each shortest path as an ordered list of graph edges.
    # Potential road costs are then shared by the blocks that use the same
    # segment on their route to the same facility, so the bundle does not charge
    # every block for the full cost of a common lattice or bridge segment.
    paths: dict[tuple[int, int], list[tuple[tuple[int, int], tuple]]] = {}
    for index in range(len(facility_names)):
        facility_vertex = int(facility_ids[index])
        for block_id, link in links.iterrows():
            current = int(link["vertex_id"])
            edges: list[tuple[tuple[int, int], tuple]] = []
            if np.isfinite(float(distances[index, current])):
                while current != facility_vertex:
                    previous = int(predecessors[index, current])
                    if previous < 0:
                        break
                    key = tuple(sorted((previous, current)))
                    edge = edge_costs.get(key)
                    if edge is None:
                        break
                    edges.append((key, edge))
                    current = previous
            paths[(index, int(block_id))] = edges
    usage: list[Counter] = []
    for index in range(len(facility_names)):
        counter: Counter = Counter()
        for block_id in links.index:
            counter.update(key for key, _edge in paths[(index, int(block_id))])
        usage.append(counter)

    # Reconciliation: for each facility, the union of potential edges used by
    # the 40 block paths should equal the sum of the allocated route costs.
    reconcile_build = 0.0
    reconcile_maintain = 0.0
    for index in range(len(facility_names)):
        seen: set[tuple[int, int]] = set()
        for block_id in links.index:
            for key, edge in paths[(index, int(block_id))]:
                if key in seen:
                    continue
                seen.add(key)
                if not edge[4].startswith("existing"):
                    reconcile_build += edge[1]
                    reconcile_maintain += edge[2]

    rows_out = []
    real_pairs = 0
    bridge_pairs = 0
    fallback_pairs = 0
    for block_id, link in links.iterrows():
        vertex_id = int(link["vertex_id"])
        block = blocks.loc[int(block_id)]
        volume = max(float(block.volume_m3), 1.0)
        for index, facility in enumerate(facility_names):
            distance_m = float(distances[index, vertex_id])
            real_m = float(real_distances[index, vertex_id])
            haul_cost = 0.0
            build_alloc = 0.0
            maintain_alloc = 0.0
            build_unshared = 0.0
            maintain_unshared = 0.0
            existing_m = potential_m = bridge_m = lattice_m = spur_m = 0.0
            segment_count = 0
            if np.isfinite(distance_m):
                if np.isfinite(real_m) and abs(real_m - distance_m) < 1e-6:
                    source = "real_graph"
                    real_pairs += 1
                else:
                    source = "real_graph_plus_bridge"
                    bridge_pairs += 1
                facility_vertex = int(facility_ids[index])
                edges = paths[(index, int(block_id))]
                segment_count = len(edges)
                for key, edge in edges:
                    (
                        e_haul,
                        e_build,
                        e_maintain,
                        e_length,
                        e_source,
                        e_type,
                    ) = edge
                    haul_cost += e_haul
                    if e_source.startswith("existing"):
                        existing_m += e_length
                    else:
                        potential_m += e_length
                        build_alloc += e_build / max(usage[index][key], 1)
                        maintain_alloc += e_maintain / max(usage[index][key], 1)
                        build_unshared += e_build
                        maintain_unshared += e_maintain
                    if "bridge" in e_type:
                        bridge_m += e_length
                    if "lattice" in e_type:
                        lattice_m += e_length
                    if "spur" in e_type:
                        spur_m += e_length
            else:
                source = "euclidean_fallback"
                fallback_pairs += 1
                distance_m = (
                    np.hypot(float(block.x) - float(facilities.iloc[index].x),
                             float(block.y) - float(facilities.iloc[index].y))
                    * CIRCUITY
                )
                haul_cost = distance_m / 1000.0 * HAUL_POTENTIAL
                build_alloc = distance_m / 1000.0 * ROAD_BUILD_PER_KM
                maintain_alloc = distance_m / 1000.0 * ROAD_MAINTAIN_PER_KM
                build_unshared = build_alloc
                maintain_unshared = maintain_alloc
                potential_m = distance_m
                segment_count = 0
            build_per_m3 = build_alloc / volume
            maintain_per_m3 = maintain_alloc / volume
            build_unshared_per_m3 = build_unshared / volume
            maintain_unshared_per_m3 = maintain_unshared / volume
            road_cost = build_per_m3 + maintain_per_m3
            unshared_road_cost = build_unshared_per_m3 + maintain_unshared_per_m3
            rows_out.append(
                {
                    "block_id": int(block_id),
                    "facility": facility,
                    "distance_km": distance_m / 1000.0,
                    "haul_cost_per_m3": haul_cost,
                    "build_cost_per_m3": build_per_m3,
                    "maintain_cost_per_m3": maintain_per_m3,
                    "road_cost_per_m3": road_cost,
                    "route_total_cost_per_m3": haul_cost + road_cost,
                    "route_cost_per_m3": haul_cost + road_cost,
                    "build_cost_unshared_per_m3": build_unshared_per_m3,
                    "maintain_cost_unshared_per_m3": maintain_unshared_per_m3,
                    "road_cost_unshared_per_m3": unshared_road_cost,
                    "shared_cost_factor": (
                        road_cost / unshared_road_cost if unshared_road_cost > 0 else 1.0
                    ),
                    "existing_km": existing_m / 1000.0,
                    "potential_km": potential_m / 1000.0,
                    "bridge_km": bridge_m / 1000.0,
                    "lattice_km": lattice_m / 1000.0,
                    "spur_km": spur_m / 1000.0,
                    "segment_count": segment_count,
                    "route_source": source,
                }
            )
    volume_by_block = blocks["volume_m3"].to_dict()
    allocated_build = sum(
        float(row["build_cost_per_m3"]) * float(volume_by_block[row["block_id"]])
        for row in rows_out
    )
    allocated_maintain = sum(
        float(row["maintain_cost_per_m3"]) * float(volume_by_block[row["block_id"]])
        for row in rows_out
    )
    del paths, usage
    routes = pd.DataFrame(rows_out)
    routes.to_csv(path / "block_routes.csv", index=False)

    summary_path = path / "summary.json"
    summary = json.loads(summary_path.read_text())
    summary["block_route_scope"] = "40-block demand sample over the TSA-wide road graph"
    source = str(summary.get("road_source", ""))
    if source.startswith("TSA 23 c5"):
        block_source = "TSA 23 c5 dedicated graph shortest paths"
    elif source.startswith("TSA 27 DRA"):
        block_source = "TSA 27 DRA dedicated graph shortest paths"
    elif source.startswith("real DRA/FTEN"):
        block_source = "real DRA/FTEN graph shortest paths"
    else:
        block_source = "real potential-only graph shortest paths"
    summary["block_routes_source"] = block_source
    summary["block_routes_method"] = (
        "Dijkstra shortest paths over road_network segments; haul is accumulated "
        "along each path. Potential build and maintain costs are apportioned "
        "across the blocks that use each segment on their route to the same "
        "facility, then divided by block volume. Existing roads carry haul only; "
        "facilities connect to the nearest vertex; Euclidean circuity fallback for "
        "unreachable pairs."
    )
    summary["block_route_cost_scope"] = (
        "Route-specific haul plus shared potential build/maintain per m3."
    )
    summary["block_route_cost_reconciliation"] = {
        "route_potential_build_cad": round(allocated_build, 3),
        "path_union_potential_build_cad": round(reconcile_build, 3),
        "potential_build_residual_cad": round(allocated_build - reconcile_build, 6),
        "route_potential_maintain_cad": round(allocated_maintain, 3),
        "path_union_potential_maintain_cad": round(reconcile_maintain, 3),
        "potential_maintain_residual_cad": round(allocated_maintain - reconcile_maintain, 6),
    }
    summary["block_route_pairs"] = int(len(routes))
    summary["block_route_graph_pairs"] = real_pairs + bridge_pairs
    summary["block_route_real_pairs"] = real_pairs
    summary["block_route_bridge_pairs"] = bridge_pairs
    summary["block_route_fallback_pairs"] = fallback_pairs
    summary_path.write_text(json.dumps(summary, indent=2) + "\n")
    return {
        "tsa": summary.get("tsa"),
        "blocks": int(routes["block_id"].nunique()),
        "facilities": int(routes["facility"].nunique()),
        "pairs": int(len(routes)),
        "graph_pairs": real_pairs + bridge_pairs,
        "real_pairs": real_pairs,
        "bridge_pairs": bridge_pairs,
        "fallback_pairs": fallback_pairs,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tsas", help="Comma-separated TSA codes.")
    parser.add_argument("--all", action="store_true", help="Rebuild all real bundles.")
    args = parser.parse_args()
    if args.tsas:
        wanted = {int(item) for item in args.tsas.split(",") if item.strip()}
        paths = [path for path in _real_bundles() if int(path.name.split("-")[1]) in wanted]
    else:
        paths = _real_bundles()
    results = []
    for path in paths:
        result = rebuild(path)
        results.append(result)
        print(json.dumps(result), flush=True)
    print(
        json.dumps(
            {
                "bundles": len(results),
                "pairs": sum(row["pairs"] for row in results),
                "graph_pairs": sum(row["graph_pairs"] for row in results),
                "real_pairs": sum(row["real_pairs"] for row in results),
                "bridge_pairs": sum(row["bridge_pairs"] for row in results),
                "fallback_pairs": sum(row["fallback_pairs"] for row in results),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
