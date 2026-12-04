#!/usr/bin/env python3
"""Build a potential-only 10 km lattice route fixture for one TSA.

This is the fallback for TSAs where the TSA-wide builder finds no DRA/FTEN
road.  The 40 blocks are demand/linkage points, not the road AOI.  It creates a connected 10 km lattice over the TSA boundary, one
potential access segment from each lattice component to the nearest mill, and a
block linkage table.  ``attach_real_tsa_roads.py --skip-lattice`` then adds the
block spurs and writes the WS4 route accounts.

Usage:
    python scripts/build_potential_fixture.py --tsa 08 --out /tmp/tsa08_potential
"""

from __future__ import annotations

import argparse
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
SPACING = 10_000.0
S = 5000.0
M = 2000.0
H = 0.16


def _components(n: int, edges: list[tuple[int, int]]) -> list[list[int]]:
    parent = list(range(n))

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for a, b in edges:
        union(a, b)
    groups: dict[int, list[int]] = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)
    return list(groups.values())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tsa", type=int, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    bundle = ROOT / "scenarios/industrial" / f"tsa-{args.tsa:02d}"
    boundary = gpd.read_file(ROOT / "data/catalog/tsa_boundaries.geojson").to_crs(3005)
    boundary = boundary[
        boundary["tsa_code"].astype(str).str.zfill(2) == f"{args.tsa:02d}"
    ]
    if boundary.empty:
        raise SystemExit(f"no boundary for TSA {args.tsa}")
    blocks = pd.read_csv(bundle / "blocks.csv")
    facilities = pd.read_csv(bundle / "facilities.csv").dropna(subset=["lat", "lon"])
    facilities = gpd.GeoDataFrame(
        facilities,
        geometry=gpd.points_from_xy(facilities["lon"], facilities["lat"]),
        crs="EPSG:4326",
    ).to_crs(3005)

    minx, miny, maxx, maxy = boundary.total_bounds
    xs = np.arange(minx, maxx + SPACING, SPACING)
    ys = np.arange(miny, maxy + SPACING, SPACING)
    grid = gpd.GeoDataFrame(
        {"gx": np.repeat(xs, len(ys)), "gy": np.tile(ys, len(xs))},
        geometry=gpd.points_from_xy(np.repeat(xs, len(ys)), np.tile(ys, len(xs))),
        crs=3005,
    )
    grid = grid[grid.within(boundary.geometry.union_all().buffer(5000))].copy()
    grid = grid.reset_index(drop=True)
    grid["vertex_id"] = np.arange(1, len(grid) + 1)
    lookup = {
        (round(row.gx, 3), round(row.gy, 3)): int(row.vertex_id)
        for row in grid.itertuples(index=False)
    }

    vertices = pd.DataFrame(
        {"vertex_id": grid.vertex_id, "X": grid.geometry.x, "Y": grid.geometry.y}
    )
    segments: list[dict] = []
    edge_pairs: list[tuple[int, int]] = []
    for row in grid.itertuples(index=False):
        here = int(row.vertex_id)
        for dx, dy in ((SPACING, 0.0), (0.0, SPACING)):
            other = lookup.get((round(row.gx + dx, 3), round(row.gy + dy, 3)))
            if other is None:
                continue
            segments.append(
                {
                    "segment_id": len(segments) + 1,
                    "from_vertex": here,
                    "to_vertex": other,
                    "length_m": SPACING,
                    "haul_cost": SPACING / 1000.0 * H,
                    "build_cost": SPACING / 1000.0 * S,
                    "maintain_cost": SPACING / 1000.0 * M,
                    "road_type": "potential_lattice",
                    "source_kind": "potential",
                }
            )
            edge_pairs.append((here - 1, other - 1))

    next_vertex = int(vertices.vertex_id.max()) + 1
    destinations: list[dict] = []
    facility_vertices: list[int] = []
    grid_xy = vertices[["X", "Y"]].to_numpy(float)
    grid_tree = cKDTree(grid_xy)
    for row in facilities.itertuples(index=False):
        vertex_id = next_vertex
        next_vertex += 1
        vertices = pd.concat(
            [
                vertices,
                pd.DataFrame(
                    [{"vertex_id": vertex_id, "X": row.geometry.x, "Y": row.geometry.y}]
                ),
            ],
            ignore_index=True,
        )
        distance, nearest = grid_tree.query([row.geometry.x, row.geometry.y])
        segments.append(
            {
                "segment_id": len(segments) + 1,
                "from_vertex": vertex_id,
                "to_vertex": int(vertices.iloc[int(nearest)]["vertex_id"]),
                "length_m": float(distance),
                "haul_cost": float(distance) / 1000.0 * H,
                "build_cost": float(distance) / 1000.0 * S,
                "maintain_cost": float(distance) / 1000.0 * M,
                "road_type": "potential_mill_access",
                "source_kind": "potential",
            }
        )
        facility_vertices.append(vertex_id)
        destinations.append(
            {"name": f"destination.mill_{row.facility}", "vertex_id": vertex_id}
        )

    # Bridge disconnected lattice components to the component that holds the
    # most mills, so every block can reach a processing destination.
    groups = _components(len(grid), edge_pairs)
    if len(groups) > 1:
        component_of = {}
        for index, group in enumerate(groups):
            for item in group:
                component_of[item] = index
        facility_xy = facilities.geometry.apply(lambda point: [point.x, point.y]).tolist()
        mill_components = [
            component_of[int(nearest)]
            for nearest in grid_tree.query(facility_xy)[1]
        ]
        main = max(set(mill_components), key=mill_components.count)
        main_xy = grid_xy[groups[main]]
        main_tree = cKDTree(main_xy)
        for index, group in enumerate(groups):
            if index == main:
                continue
            group_xy = grid_xy[group]
            distances, nearest_main = main_tree.query(group_xy)
            best = int(np.argmin(distances))
            from_vertex = int(vertices.iloc[group[best]]["vertex_id"])
            to_vertex = int(vertices.iloc[groups[main][int(nearest_main[best])]]["vertex_id"])
            segments.append(
                {
                    "segment_id": len(segments) + 1,
                    "from_vertex": from_vertex,
                    "to_vertex": to_vertex,
                    "length_m": float(distances[best]),
                    "haul_cost": float(distances[best]) / 1000.0 * H,
                    "build_cost": float(distances[best]) / 1000.0 * S,
                    "maintain_cost": float(distances[best]) / 1000.0 * M,
                    "road_type": "potential_lattice_bridge",
                    "source_kind": "potential",
                }
            )

    block_xy = blocks[["x", "y"]].to_numpy(float)
    distances, nearest = grid_tree.query(block_xy)
    linkages = pd.DataFrame(
        {
            "block_id": blocks["block_id"].astype(int),
            "vertex_id": [
                int(vertices.iloc[int(index)]["vertex_id"]) for index in nearest
            ],
            "link_distance_m": distances,
        }
    )

    fixture = args.out / "route_fixture"
    fixture.mkdir(parents=True, exist_ok=True)
    vertices.to_csv(fixture / "vertices.csv", index=False)
    pd.DataFrame(segments).to_csv(fixture / "segments.csv", index=False)
    pd.DataFrame(destinations).to_csv(fixture / "destinations.csv", index=False)
    linkages.to_csv(fixture / "linkages.csv", index=False)
    print(
        {
            "tsa": args.tsa,
            "grid_vertices": len(grid),
            "vertices": len(vertices),
            "segments": len(segments),
            "destinations": len(destinations),
            "components": len(groups),
            "blocks": len(linkages),
        }
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
