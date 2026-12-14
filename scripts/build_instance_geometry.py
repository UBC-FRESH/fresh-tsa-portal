#!/usr/bin/env python3
"""Write the block centroids of a compiled dataset from the overlay's stand geometry.

The operational layer reads ``ws4/geometry/blocks.geojson`` as one Point per
block, in longitude and latitude, keyed by ``properties.block_id``. The overlay
writes the geometry of the stand each block came from, so the centroids can be
written from the same fragments the dataset was compiled from. A block without a
centroid is an error, not a warning: it is what left 30 of the 37 instances
unable to place their blocks.

Usage:
    python scripts/build_instance_geometry.py \\
        --stand-geometry full-builds/tsa-13/output/patchworks/fragments/fragments_faib_thlb.stand_geometry.parquet \\
        --dataset full-builds/tsa-13/ws4/build/compiled-tsr \\
        --out tsa-instances-consistent/tsa-13/ws4/geometry/blocks.geojson
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd
import shapely
from pyproj import Transformer


def main() -> int:
    """Write the centroid of every block's source stand."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stand-geometry", type=Path, required=True)
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--summary", type=Path, default=None)
    args = parser.parse_args()

    mapping = pd.read_parquet(args.stand_geometry)
    blocks = pd.read_parquet(args.dataset / "blocks.parquet", columns=["block_id"])
    block_ids = {int(value) for value in blocks["block_id"]}

    geometry = shapely.from_wkb(mapping["geometry_wkb"].to_numpy())
    centroids = shapely.centroid(geometry)
    transformer = Transformer.from_crs("EPSG:3005", "EPSG:4326", always_xy=True)
    longitude, latitude = transformer.transform(
        shapely.get_x(centroids), shapely.get_y(centroids)
    )

    features = []
    seen: set[int] = set()
    for block, x, y in zip(mapping["BLOCK"].to_numpy(), longitude, latitude, strict=True):
        block_id = int(block)
        if block_id in seen:
            continue
        seen.add(block_id)
        features.append(
            {
                "type": "Feature",
                "properties": {"block_id": block_id},
                "geometry": {"type": "Point", "coordinates": [float(x), float(y)]},
            }
        )

    missing = sorted(block_ids - seen)
    extra = sorted(seen - block_ids)
    payload = {
        "type": "FeatureCollection",
        "name": "block centroids",
        "crs": {"type": "name", "properties": {"name": "urn:ogc:def:crs:OGC:1.3:CRS84"}},
        "features": features,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload), encoding="utf-8")

    summary = {
        "dataset": str(args.dataset),
        "stand_geometry": str(args.stand_geometry),
        "dataset_blocks": len(block_ids),
        "features": len(features),
        "blocks_without_a_centroid": len(missing),
        "centroids_without_a_block": len(extra),
        "output": str(args.out),
    }
    summary_path = args.summary or args.out.with_suffix(".summary.json")
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    if missing:
        raise SystemExit(
            f"{len(missing)} dataset blocks have no centroid; the geometry and the "
            "dataset do not come from the same fragments"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
