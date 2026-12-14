#!/usr/bin/env python3
"""Create block-point GeoJSON for every TSA with a model-universe polygon file."""

from __future__ import annotations

import json
from pathlib import Path

import geopandas as gpd
import pyogrio
from shapely.geometry import mapping

ROOT = Path(__file__).resolve().parents[2]
INSTANCES = ROOT / "tsa-instances-consistent"
SOURCE = ROOT


def universe(code: str) -> Path | None:
    candidates = sorted(
        (SOURCE / f"tsa{code}-tsr-instance" / "output").glob(
            f"tsa{code}_model_universe*.gpkg"
        )
    )
    if not candidates:
        return None
    official = [p for p in candidates if "official" in p.name]
    return (official or candidates)[0]


def main() -> None:
    for code in [
        "01", "02", "03", "04", "05", "07", "08", "09", "10", "11", "12",
        "13", "14", "15", "16", "17", "18", "20", "22", "23", "24", "25",
        "26", "27", "29", "30", "31", "38", "39", "40", "41", "43", "44",
        "45", "48",
    ]:
        out = INSTANCES / f"tsa-{code}" / "ws4" / "geometry" / "blocks.geojson"
        if out.exists() and out.stat().st_size > 1000:
            print(code, "exists", out.stat().st_size, flush=True)
            continue
        src = universe(code)
        if src is None:
            print(code, "no universe", flush=True)
            continue
        layer = pyogrio.list_layers(src)[0][0]
        frame = pyogrio.read_dataframe(src, layer=layer, columns=["BLOCK"])
        points = gpd.GeoDataFrame(
            {"block_id": frame["BLOCK"].astype(int)},
            geometry=frame.geometry.centroid.to_crs(4326),
            crs="EPSG:4326",
        )
        out.parent.mkdir(parents=True, exist_ok=True)
        points.to_file(out, driver="GeoJSON")
        print(code, "wrote", len(points), out.stat().st_size, flush=True)


if __name__ == "__main__":
    main()
