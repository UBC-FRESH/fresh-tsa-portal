#!/usr/bin/env python3
"""Build a WS4 route config and nonlinear targets for the TSA 27 pilot.

The route graph is the TSA 27 DRA network already assembled in
``femic-tsa27-instance``.  Each pilot block gets a potential spur to its nearest
DRA vertex; the six local CLEWs mills are destinations.  The resulting accounts
are wired into a target file with ``shape: non_linear`` and ``active: true`` so
the operational constraints can be used by ``ws4 optimize``.

Outputs
-------
``scenarios/industrial/tsa27/ws4_route/{segments,vertices,destinations,linkages}.csv``
``scenarios/industrial/tsa27/ws4_route/route.yaml``
``scenarios/industrial/tsa27/targets_ws4.yaml``
``scenarios/industrial/tsa27/pilot_schedule.csv``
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
SCENARIO = ROOT / "scenarios/industrial/tsa27/scenario.yaml"
ROUTE = ROOT.parent / "femic/external/femic-tsa27-instance/runtime/operational_pilot/route_network"
OUT = ROOT / "scenarios/industrial/tsa27"
HARVEST_COST = 68.0
WEIGHTED_PRICE = 0.70 * 95.0 + 0.30 * 45.0
SPUR_BUILD_PER_KM = 5000.0
SPUR_MAINTAIN_PER_KM = 2000.0
SPUR_HAUL_PER_KM = 0.16


def _vertices_segments() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load the DRA vertices and segments.

    Returns
    -------
    tuple of pandas.DataFrame
        Vertices and segments tables.
    """
    vertices = pd.read_csv(ROUTE / "vertices.csv")[["vertex_id", "X", "Y"]].copy()
    segments = pd.read_csv(ROUTE / "segments.csv")[
        ["segment_id", "from_vertex", "to_vertex", "length_m", "haul_cost", "build_cost", "maintain_cost"]
    ].copy()
    return vertices, segments


def main() -> int:
    """Build the route tables, route config, and target file.

    Returns
    -------
    int
        Process exit status.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    out = args.out
    route_dir = out / "ws4_route"
    route_dir.mkdir(parents=True, exist_ok=True)

    scenario = yaml.safe_load((out / "scenario.yaml").read_text())
    units = {row["block_id"]: row for row in scenario["planning_units"]}
    block_ids = [int(block_id.removeprefix("B")) for block_id in units]
    block_table = gpd.read_file(ROOT.parent / "tsa-instances-consistent/tsa-27/ws4/geometry/blocks.geojson").to_crs(3005)
    block_table["block_id"] = pd.to_numeric(block_table["block_id"], errors="coerce")
    block_table = block_table.dropna(subset=["block_id"]).copy()
    block_table["block_id"] = block_table["block_id"].astype(int)
    block_table = block_table[block_table["block_id"].isin(block_ids)].copy()
    block_table["x"] = block_table.geometry.centroid.x
    block_table["y"] = block_table.geometry.centroid.y
    if block_table.empty:
        raise SystemExit("no pilot block geometry")

    vertices, segments = _vertices_segments()
    tree = cKDTree(vertices[["X", "Y"]].to_numpy())
    snap_distance, snap_vertex = tree.query(block_table[["x", "y"]].to_numpy())

    next_vertex = int(vertices["vertex_id"].max()) + 1
    next_segment = int(segments["segment_id"].max()) + 1
    spur_rows = []
    linkage_rows = []
    for index, row in enumerate(block_table.itertuples(index=False)):
        vertex_id = next_vertex + index
        vertices = pd.concat(
            [
                vertices,
                pd.DataFrame([{"vertex_id": vertex_id, "X": row.x, "Y": row.y}]),
            ],
            ignore_index=True,
        )
        length_m = float(snap_distance[index])
        spur_rows.append(
            {
                "segment_id": next_segment + index,
                "from_vertex": vertex_id,
                "to_vertex": int(snap_vertex[index]),
                "length_m": length_m,
                "haul_cost": length_m / 1000.0 * SPUR_HAUL_PER_KM,
                "build_cost": length_m / 1000.0 * SPUR_BUILD_PER_KM,
                "maintain_cost": length_m / 1000.0 * SPUR_MAINTAIN_PER_KM,
                "road_type": "potential_spur",
                "source_kind": "potential",
            }
        )
        linkage_rows.append({"block_id": int(row.block_id), "vertex_id": vertex_id})
    segments = pd.concat([segments, pd.DataFrame(spur_rows)], ignore_index=True)

    facilities = pd.read_csv(out / "facility_specs.csv").dropna(subset=["lat", "lon"])
    facility_geometry = gpd.GeoDataFrame(
        facilities,
        geometry=gpd.points_from_xy(facilities["lon"], facilities["lat"]),
        crs="EPSG:4326",
    ).to_crs(3005)
    facility_tree = cKDTree(vertices[["X", "Y"]].to_numpy())
    facility_snap, facility_vertex = facility_tree.query(
        np.c_[facility_geometry.geometry.x, facility_geometry.geometry.y]
    )
    destinations = pd.DataFrame(
        {
            "name": [f"destination.mill_{code}" for code in facilities["facility"]],
            "vertex_id": facility_vertex.astype(int),
        }
    )

    pd.DataFrame(spur_rows).to_csv(route_dir / "spurs.csv", index=False)
    (route_dir / "route_manifest.json").write_text(
        json.dumps(
            {
                "existing_network": str(ROUTE.relative_to(ROOT.parent)),
                "existing_segments": int(len(segments) - len(spur_rows)),
                "existing_vertices": int(len(vertices) - len(spur_rows)),
                "potential_spurs": int(len(spur_rows)),
                "destinations": int(len(destinations)),
                "note": (
                    "segments.csv and vertices.csv are generated from the TSA 27 DRA "
                    "network plus the spurs.csv rows; the large tables are gitignored."
                ),
            },
            indent=2,
        )
        + "\n"
    )
    segments.to_csv(route_dir / "segments.csv", index=False)
    vertices.to_csv(route_dir / "vertices.csv", index=False)
    destinations.to_csv(route_dir / "destinations.csv", index=False)
    pd.DataFrame(linkage_rows).to_csv(route_dir / "linkages.csv", index=False)

    route_accounts = []
    duplicate_accounts = []
    for code in facilities["facility"]:
        mill = f"mill_{code}"
        for kind in ("build", "maintain", "haul"):
            route_accounts.append(
                {
                    "destination": f"destination.{mill}",
                    "kind": kind,
                    "account": f"route.{mill}.{kind}",
                }
            )
            duplicate_accounts.append(
                {"master": f"route.{mill}.{kind}", "target": f"route.Total.{kind}"}
            )
            duplicate_accounts.append(
                {"master": f"route.{mill}.{kind}", "target": "economic.cost", "factor": -1.0}
            )
        route_accounts.append(
            {
                "destination": f"destination.{mill}",
                "kind": "volume",
                "account": f"product.{mill}.Yield",
                "product": "product.HarvestedVolume.managed.Total.CC",
            }
        )
        duplicate_accounts.append(
            {
                "master": f"product.{mill}.Yield",
                "target": "economic.revenue",
                "factor": WEIGHTED_PRICE,
            }
        )
    duplicate_accounts += [
        {"master": "economic.revenue", "target": "economic.net"},
        {"master": "economic.cost", "target": "economic.net"},
        {
            "master": "product.HarvestedVolume.managed.Total.CC",
            "target": "economic.cost",
            "factor": -HARVEST_COST,
        },
    ]
    eligibility = pd.DataFrame(
        {
            "product": ["product.HarvestedVolume.managed.Total.CC"] * len(destinations),
            "destination": destinations["name"],
        }
    )
    eligibility.to_csv(route_dir / "eligibility.csv", index=False)
    route_config = {
        "route": {
            "segments": "segments.csv",
            "vertices": "vertices.csv",
            "destinations": "destinations.csv",
            "linkages": "linkages.csv",
            "eligibility": "eligibility.csv",
            "initial_roads": "all",
        },
        "route_accounts": route_accounts,
        "duplicate_accounts": duplicate_accounts,
    }
    (route_dir / "route.yaml").write_text(yaml.safe_dump(route_config, sort_keys=False))

    total_volume = sum(
        (row["product_yields_m3_per_ha"]["sawlog"] + row["product_yields_m3_per_ha"]["pulp"])
        * row["operable_area_ha"]
        for row in scenario["planning_units"]
    )
    block_volume = {
        int(row["block_id"].removeprefix("B")): (
            row["product_yields_m3_per_ha"]["sawlog"]
            + row["product_yields_m3_per_ha"]["pulp"]
        )
        * row["operable_area_ha"]
        for row in scenario["planning_units"]
    }
    routes = pd.read_csv(out / "route_costs.csv")
    accessible = {
        facility_id: sum(block_volume.get(int(block), 0.0) for block in group["block_id"].unique())
        for facility_id, group in routes.groupby("facility_id")
    }
    accessible_total = sum(accessible.values())
    total_sawlog = sum(
        row["product_yields_m3_per_ha"]["sawlog"] * row["operable_area_ha"]
        for row in scenario["planning_units"]
    )
    targets = []
    for period in range(1, 6):
        targets.append(
            {
                "account": "product.HarvestedVolume.managed.Total.CC",
                "period": period,
                "period_width": 2,
                "minimum": round(total_volume / 5.0, 3),
                "shape": "non_linear",
                "active": True,
                "min_weight": 1.0,
                "normalization": "auto",
                "priority": 1,
            }
        )
        targets.append(
            {
                "account": "economic.revenue",
                "period": period,
                "period_width": 2,
                "minimum": 7000000.0,
                "shape": "non_linear",
                "active": True,
                "min_weight": 1.0,
                "normalization": "auto",
                "priority": 2,
            }
        )
        targets.append(
            {
                "account": "economic.cost",
                "period": period,
                "period_width": 2,
                "minimum": -7000000.0,
                "shape": "non_linear",
                "active": True,
                "min_weight": 1.0,
                "normalization": "auto",
                "priority": 2,
            }
        )
        targets.append(
            {
                "account": "route.Total.build",
                "period": period,
                "period_width": 2,
                "maximum": 500000.0,
                "shape": "non_linear",
                "active": True,
                "max_weight": 1.0,
                "normalization": "auto",
                "priority": 2,
            }
        )
        targets.append(
            {
                "account": "route.Total.maintain",
                "period": period,
                "period_width": 2,
                "maximum": 100000.0,
                "shape": "non_linear",
                "active": True,
                "max_weight": 1.0,
                "normalization": "auto",
                "priority": 2,
            }
        )
        for facility in destinations["name"]:
            mill = facility.removeprefix("destination.")
            facility_id = mill
            allocation = (
                total_volume / 5.0 * accessible.get(facility_id, 0.0) / accessible_total
                if accessible_total > 0.0
                else 0.0
            )
            if allocation <= 0.0:
                continue
            targets.append(
                {
                    "account": f"product.{mill}.Yield",
                    "period": period,
                    "period_width": 2,
                    "minimum": round(allocation, 3),
                    "shape": "non_linear",
                    "active": True,
                    "min_weight": 1.0,
                    "normalization": "auto",
                    "priority": 1,
                }
            )
    (out / "targets_ws4.yaml").write_text(yaml.safe_dump({"targets": targets}, sort_keys=False))

    schedule = pd.DataFrame(
        {"block_id": sorted(block_ids), "treatment": "CC", "offset": 0}
    )
    schedule.to_csv(out / "pilot_schedule.csv", index=False)

    summary = {
        "route_segments": int(len(segments)),
        "spur_segments": int(len(spur_rows)),
        "vertices": int(len(vertices)),
        "destinations": int(len(destinations)),
        "linkages": int(len(linkage_rows)),
        "targets": int(len(targets)),
        "pilot_blocks": int(len(block_ids)),
        "pilot_volume_m3": round(float(total_volume), 1),
        "weighted_price_per_m3": WEIGHTED_PRICE,
    }
    (out / "ws4_route_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
