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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tsa", type=int, required=True)
    parser.add_argument("--fixture", type=Path, required=True)
    parser.add_argument(
        "--skip-lattice",
        action="store_true",
        help="Use the fixture's own lattice instead of adding a 10 km lattice.",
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
    linkages = pd.read_csv(fixture / "linkages.csv")

    next_vertex = int(vertices["vertex_id"].max()) + 1
    next_segment = int(segments["segment_id"].max()) + 1
    spur_rows = []
    new_links = []
    for i, row in blocks.iterrows():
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
    linkages = pd.DataFrame(new_links)
    vertices.to_csv(out / "vertices.csv", index=False)
    segments.to_csv(out / "segments.csv", index=False)
    destinations.to_csv(out / "destinations.csv", index=False)
    linkages.to_csv(out / "linkages.csv", index=False)
    pd.DataFrame(spur_rows).to_csv(out / "spurs.csv", index=False)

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
