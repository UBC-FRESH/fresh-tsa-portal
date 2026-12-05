#!/usr/bin/env python3
"""Attach a real DRA/FTEN route fixture to a TSA industrial bundle.

The fixture is the ``route_fixture`` produced by the fresh-road c5 builder.  The
script adds one potential spur per bundle block, rewrites the linkages to the
block vertices, regenerates the WS4 route accounts for the real mill set, and
updates the bundle summary.

Usage:
    python scripts/attach_real_tsa_roads.py --tsa 22 --fixture /tmp/tsa22_c5
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import yaml
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
S = 5000.0
M = 2000.0
H = 0.16
PRICE = 0.70 * 95.0 + 0.30 * 45.0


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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tsa", type=int, required=True)
    parser.add_argument("--fixture", type=Path, required=True)
    parser.add_argument(
        "--skip-lattice",
        action="store_true",
        help="Use the fixture's own lattice instead of adding a 10 km lattice.",
    )
    parser.add_argument(
        "--skip-spurs",
        action="store_true",
        help="Keep the fixture block linkages and spur metadata instead of adding new block spurs.",
    )
    parser.add_argument(
        "--facility-destinations",
        action="store_true",
        help="Replace fixture destinations with the bundle's CLEWs facilities, "
        "connected to the nearest graph vertex.",
    )
    args = parser.parse_args()

    bundle = ROOT / "scenarios/industrial" / f"tsa-{args.tsa:02d}"
    out = bundle / "road_network"
    out.mkdir(parents=True, exist_ok=True)
    fixture = args.fixture / "route_fixture"
    blocks = pd.read_csv(bundle / "blocks.csv")
    vertices = pd.read_csv(fixture / "vertices.csv").rename(
        columns={"x": "X", "y": "Y"}
    )
    segments = pd.read_csv(fixture / "segments.csv")
    destinations = pd.read_csv(fixture / "destinations.csv")
    original_linkages = pd.read_csv(fixture / "linkages.csv")
    linkages = original_linkages.copy()
    original_spurs = (
        pd.read_csv(fixture / "spurs.csv") if (fixture / "spurs.csv").is_file() else None
    )

    next_vertex = int(vertices["vertex_id"].max()) + 1
    next_segment = int(segments["segment_id"].max()) + 1
    spur_rows = []
    new_links = []
    for i, row in (blocks.iterrows() if not args.skip_spurs else []):
        link = linkages[linkages["block_id"] == int(row.block_id)]
        if link.empty:
            continue
        distance_m = float(link.iloc[0]["link_distance_m"])
        vertex_id = next_vertex + i
        vertices = pd.concat(
            [
                vertices,
                pd.DataFrame([{"vertex_id": vertex_id, "X": row.x, "Y": row.y}]),
            ],
            ignore_index=True,
        )
        spur_rows.append(
            {
                "segment_id": next_segment + i,
                "from_vertex": vertex_id,
                "to_vertex": int(link.iloc[0]["vertex_id"]),
                "length_m": distance_m,
                "haul_cost": distance_m / 1000.0 * H,
                "build_cost": distance_m / 1000.0 * S,
                "maintain_cost": distance_m / 1000.0 * M,
                "road_type": "potential_spur",
                "source_kind": "potential",
            }
        )
        new_links.append(
            {
                "block_id": int(row.block_id),
                "vertex_id": vertex_id,
                "spur_km": distance_m / 1000.0,
            }
        )
    if spur_rows:
        segments = pd.concat([segments, pd.DataFrame(spur_rows)], ignore_index=True)
    if args.skip_spurs:
        linkages = original_linkages.copy()
    # Consistent 10 km potential lattice over the TSA boundary, connected to
    # the nearest real-road vertex within 10 km.  Potential-only fixtures
    # already carry their own lattice, so they set --skip-lattice.
    boundary = gpd.read_file(ROOT / "data/catalog/tsa_boundaries.geojson").to_crs(3005)
    boundary = boundary[
        boundary["tsa_code"].astype(str).str.zfill(2) == f"{args.tsa:02d}"
    ]
    if not args.skip_lattice and not boundary.empty:
        minx, miny, maxx, maxy = boundary.total_bounds
        spacing = 10000.0
        xs = np.arange(minx, maxx + spacing, spacing)
        ys = np.arange(miny, maxy + spacing, spacing)
        grid = gpd.GeoDataFrame(
            {"gx": np.repeat(xs, len(ys)), "gy": np.tile(ys, len(xs))},
            geometry=gpd.points_from_xy(np.repeat(xs, len(ys)), np.tile(ys, len(xs))),
            crs=3005,
        )
        grid = grid[grid.within(boundary.geometry.union_all().buffer(5000))].copy()
        existing_xy = vertices[["X", "Y"]].to_numpy(float)
        existing_tree = cKDTree(existing_xy)
        grid["vertex_id"] = np.arange(next_vertex + len(blocks) + 1, next_vertex + len(blocks) + 1 + len(grid))
        grid_vertices = pd.DataFrame(
            {"vertex_id": grid["vertex_id"], "X": grid.geometry.x, "Y": grid.geometry.y}
        )
        vertices = pd.concat([vertices, grid_vertices], ignore_index=True)
        lattice_rows = []
        lookup = {}
        for row in grid.itertuples(index=False):
            lookup[(round(row.gx, 3), round(row.gy, 3))] = int(row.vertex_id)
            distance, nearest = existing_tree.query([row.gx, row.gy])
            if distance <= 10000.0:
                lattice_rows.append(
                    {
                        "segment_id": next_segment + len(spur_rows) + len(lattice_rows),
                        "from_vertex": int(row.vertex_id),
                        "to_vertex": int(nearest),
                        "length_m": float(distance),
                        "haul_cost": float(distance) / 1000.0 * H,
                        "build_cost": float(distance) / 1000.0 * S,
                        "maintain_cost": float(distance) / 1000.0 * M,
                        "road_type": "potential_lattice_connector",
                        "source_kind": "potential",
                    }
                )
        for row in grid.itertuples(index=False):
            here = int(row.vertex_id)
            for dx, dy in ((spacing, 0.0), (0.0, spacing)):
                other = lookup.get((round(row.gx + dx, 3), round(row.gy + dy, 3)))
                if other is None:
                    continue
                lattice_rows.append(
                    {
                        "segment_id": next_segment + len(spur_rows) + len(lattice_rows),
                        "from_vertex": here,
                        "to_vertex": other,
                        "length_m": spacing,
                        "haul_cost": spacing / 1000.0 * H,
                        "build_cost": spacing / 1000.0 * S,
                        "maintain_cost": spacing / 1000.0 * M,
                        "road_type": "potential_lattice",
                        "source_kind": "potential",
                    }
                )
        if lattice_rows:
            segments = pd.concat([segments, pd.DataFrame(lattice_rows)], ignore_index=True)
            spur_rows.extend(lattice_rows)
    if args.facility_destinations:
        facilities = pd.read_csv(bundle / "facilities.csv").dropna(subset=["lat", "lon"])
        if "x" not in facilities.columns or "y" not in facilities.columns:
            facilities = gpd.GeoDataFrame(
                facilities,
                geometry=gpd.points_from_xy(facilities["lon"], facilities["lat"]),
                crs="EPSG:4326",
            ).to_crs(3005)
            facilities["x"] = facilities.geometry.x
            facilities["y"] = facilities.geometry.y
        tree = cKDTree(vertices[["X", "Y"]].to_numpy(float))
        next_vertex = int(vertices["vertex_id"].max()) + 1
        next_segment = int(segments["segment_id"].max()) + 1
        destination_rows = []
        connector_rows = []
        for i, facility in enumerate(facilities.itertuples(index=False)):
            vertex_id = next_vertex + i
            vertices = pd.concat(
                [
                    vertices,
                    pd.DataFrame(
                        [{"vertex_id": vertex_id, "X": facility.x, "Y": facility.y}]
                    ),
                ],
                ignore_index=True,
            )
            distance, nearest = tree.query([float(facility.x), float(facility.y)])
            connector_rows.append(
                {
                    "segment_id": next_segment + i,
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
            destination_rows.append(
                {
                    "name": f"destination.mill_{facility.facility}",
                    "vertex_id": vertex_id,
                }
            )
        if connector_rows:
            segments = pd.concat(
                [segments, pd.DataFrame(connector_rows)], ignore_index=True
            )
        destinations = pd.DataFrame(destination_rows)
    # Guarantee every block spur reaches at least one facility.  The real
    # DRA/FTEN graph is often fragmented; add a documented potential bridge
    # from the block's component to the nearest destination component.
    parent: dict[int, int] = {}
    for row in segments.itertuples(index=False):
        _union(parent, int(row.from_vertex), int(row.to_vertex))
    destination_roots = {
        _find(parent, int(vertex)) for vertex in destinations["vertex_id"]
    }
    block_vertices = (
        list(dict.fromkeys(int(vertex) for vertex in linkages["vertex_id"]))
        if len(linkages)
        else []
    )
    bridge_rows = []
    if destination_roots and block_vertices:
        vertex_xy = {
            int(row.vertex_id): (float(row.X), float(row.Y))
            for row in vertices.itertuples(index=False)
        }
        destination_vertices = [
            vertex for vertex in vertex_xy if _find(parent, vertex) in destination_roots
        ]
        tree = cKDTree([vertex_xy[vertex] for vertex in destination_vertices])
        next_bridge = int(segments["segment_id"].max()) + 1
        for vertex_id in block_vertices:
            if _find(parent, vertex_id) in destination_roots:
                continue
            x, y = vertex_xy.get(vertex_id, (0.0, 0.0))
            distance, index = tree.query([x, y])
            target = destination_vertices[int(index)]
            bridge_rows.append(
                {
                    "segment_id": next_bridge + len(bridge_rows),
                    "from_vertex": vertex_id,
                    "to_vertex": int(target),
                    "length_m": float(distance),
                    "haul_cost": float(distance) / 1000.0 * H,
                    "build_cost": float(distance) / 1000.0 * S,
                    "maintain_cost": float(distance) / 1000.0 * M,
                    "road_type": "potential_connectivity_bridge",
                    "source_kind": "potential",
                }
            )
            _union(parent, vertex_id, target)
    # If facilities sit in more than one component, bridge those components
    # into the largest destination component.  This keeps every facility
    # reachable from every block that already reached any destination.
    destination_roots = {
        _find(parent, int(vertex)) for vertex in destinations["vertex_id"]
    }
    if destination_roots and len(destination_roots) > 1:
        root_vertices: dict[int, list[int]] = {}
        for vertex in vertex_xy:
            root_vertices.setdefault(_find(parent, vertex), []).append(vertex)
        main_root = max(
            destination_roots, key=lambda root: len(root_vertices.get(root, []))
        )
        main_vertices = root_vertices[main_root]
        main_tree = cKDTree([vertex_xy[vertex] for vertex in main_vertices])
        next_bridge = int(segments["segment_id"].max()) + 1 + len(bridge_rows)
        for root in destination_roots:
            if root == main_root:
                continue
            vertices_in_root = root_vertices.get(root, [])
            if not vertices_in_root:
                continue
            distances, indices = main_tree.query(
                [vertex_xy[vertex] for vertex in vertices_in_root]
            )
            best = int(np.argmin(distances))
            source_vertex = vertices_in_root[best]
            target_vertex = main_vertices[int(indices[best])]
            bridge_rows.append(
                {
                    "segment_id": next_bridge + len(bridge_rows),
                    "from_vertex": int(source_vertex),
                    "to_vertex": int(target_vertex),
                    "length_m": float(distances[best]),
                    "haul_cost": float(distances[best]) / 1000.0 * H,
                    "build_cost": float(distances[best]) / 1000.0 * S,
                    "maintain_cost": float(distances[best]) / 1000.0 * M,
                    "road_type": "potential_destination_bridge",
                    "source_kind": "potential",
                }
            )
            _union(parent, source_vertex, target_vertex)
    if bridge_rows:
        segments = pd.concat([segments, pd.DataFrame(bridge_rows)], ignore_index=True)
    if not args.skip_spurs:
        linkages = pd.DataFrame(new_links)
    vertices.to_csv(out / "vertices.csv", index=False)
    segments.to_csv(out / "segments.csv", index=False)
    destinations.to_csv(out / "destinations.csv", index=False)
    linkages.to_csv(out / "linkages.csv", index=False)
    if args.skip_spurs and original_spurs is not None:
        original_spurs.to_csv(out / "spurs.csv", index=False)
    else:
        pd.DataFrame(spur_rows).to_csv(out / "spurs.csv", index=False)
    pd.DataFrame(bridge_rows).to_csv(out / "bridges.csv", index=False)

    route_accounts = []
    duplicate_accounts = []
    for name in destinations["name"]:
        for kind in ("build", "maintain", "haul"):
            route_accounts.append(
                {"destination": name, "kind": kind, "account": f"route.{name}.{kind}"}
            )
            duplicate_accounts.append(
                {"master": f"route.{name}.{kind}", "target": f"route.Total.{kind}"}
            )
            duplicate_accounts.append(
                {"master": f"route.{name}.{kind}", "target": "economic.cost", "factor": -1.0}
            )
        route_accounts.append(
            {
                "destination": name,
                "kind": "volume",
                "account": f"product.{name}.Yield",
                "product": "product.HarvestedVolume.managed.Total.CC",
            }
        )
        duplicate_accounts.append(
            {"master": f"product.{name}.Yield", "target": "economic.revenue", "factor": PRICE}
        )
    duplicate_accounts.append(
        {
            "master": "product.HarvestedVolume.managed.Total.CC",
            "target": "economic.cost",
            "factor": -68.0,
        }
    )
    route = {
        "route": {
            "segments": "road_network/segments.csv",
            "vertices": "road_network/vertices.csv",
            "destinations": "road_network/destinations.csv",
            "linkages": "road_network/linkages.csv",
            "initial_roads": "all",
        },
        "route_accounts": route_accounts,
        "duplicate_accounts": duplicate_accounts,
    }
    (bundle / "route.yaml").write_text(yaml.safe_dump(route, sort_keys=False))

    summary_path = bundle / "summary.json"
    summary = json.loads(summary_path.read_text())
    existing_segments = int(
        segments["source_kind"].astype(str).str.startswith("existing").sum()
    )
    summary["road_source"] = (
        "real DRA/FTEN graph + potential spurs/lattice"
        if existing_segments
        else "potential-only lattice (no DRA/FTEN inside the TSA AOI)"
    )
    summary["network"] = summary["road_source"]
    summary["segments"] = int(len(segments))
    summary["existing_segments"] = existing_segments
    summary["potential_segments"] = int((segments["source_kind"] == "potential").sum())
    summary["mills"] = int(destinations["name"].nunique())
    summary["road_fixture"] = str(fixture)
    summary_path.write_text(json.dumps(summary, indent=2) + "\n")
    print(
        json.dumps(
            {
                "tsa": args.tsa,
                "segments": len(segments),
                "existing": summary["existing_segments"],
                "potential": summary["potential_segments"],
                "destinations": len(destinations),
                "linkages": len(linkages),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
