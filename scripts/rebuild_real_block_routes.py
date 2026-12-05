#!/usr/bin/env python3
"""Rebuild block-to-mill routes from the real TSA road graphs.

For each industrial bundle with a real-road summary, this script:

1. loads ``road_network/{segments,vertices,linkages}.csv``;
2. connects each bundle facility to its nearest road vertex;
3. runs Dijkstra over the real graph from the facilities to the block spurs;
4. writes ``block_routes.csv`` in the schema used by the industrial LP;
5. records the method and real-graph/fallback pair counts in ``summary.json``.

The LP uses ``distance_km`` and the per-block spur length; the real graph
therefore replaces the generic lattice distances in the min-cost/max-profit
transport model.

Usage:
    python scripts/rebuild_real_block_routes.py --tsas 01
    python scripts/rebuild_real_block_routes.py --all
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
BUNDLES = ROOT / "scenarios/industrial"
HAUL_POTENTIAL = 0.16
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
    distances = dijkstra(graph, indices=facility_ids, directed=False)
    real_distances = dijkstra(real_graph, indices=facility_ids, directed=False)

    links = linkages.set_index("block_id")
    blocks = blocks.set_index("block_id")
    rows_out = []
    real_pairs = 0
    bridge_pairs = 0
    fallback_pairs = 0
    for block_id, link in links.iterrows():
        vertex_id = int(link["vertex_id"])
        block = blocks.loc[int(block_id)]
        for index, facility in enumerate(facility_names):
            distance_m = float(distances[index, vertex_id])
            real_m = float(real_distances[index, vertex_id])
            if np.isfinite(distance_m):
                if np.isfinite(real_m) and abs(real_m - distance_m) < 1e-6:
                    source = "real_graph"
                    real_pairs += 1
                else:
                    source = "real_graph_plus_bridge"
                    bridge_pairs += 1
            else:
                source = "euclidean_fallback"
                fallback_pairs += 1
                distance_m = (
                    np.hypot(float(block.x) - float(facilities.iloc[index].x),
                             float(block.y) - float(facilities.iloc[index].y))
                    * CIRCUITY
                )
            rows_out.append(
                {
                    "block_id": int(block_id),
                    "facility": facility,
                    "distance_km": distance_m / 1000.0,
                    "route_cost_per_m3": distance_m / 1000.0 * HAUL_POTENTIAL,
                    "route_source": source,
                }
            )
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
        "Dijkstra over road_network segments; facilities connected to the nearest "
        "vertex; Euclidean circuity fallback for unreachable pairs."
    )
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
