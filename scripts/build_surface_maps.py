#!/usr/bin/env python3
"""Build complete, aggregated TSA land-base surfaces from all model blocks.

The portal no longer shows a random block sample. This script aggregates every
block in each model universe into fixed-degree grid cells and writes a small
GeoJSON surface for the per-TSA map. Cells carry AFLB area, THLB area, THLB
share and block count, so the map covers the whole TSA without pretending to
draw every block.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import pyogrio
from shapely.geometry import box

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE_ROOT = ROOT.parent
DEFAULT_INSTANCES_ROOT = ROOT.parent / "tsa-instances-consistent"
CELL_DEG = 0.05
CODES = [
    "01", "02", "03", "04", "05", "07", "08", "09", "10", "11", "12", "13",
    "14", "15", "16", "17", "18", "20", "22", "23", "24", "25", "26", "27",
    "29", "30", "31", "38", "39", "40", "41", "43", "44", "45", "48",
]


def _universe_path(source_root: Path, code: str) -> Path | None:
    candidates = sorted(
        (source_root / f"tsa{code}-tsr-instance" / "output").glob(
            f"tsa{code}_model_universe*.gpkg"
        )
    )
    if not candidates:
        return None
    official = [p for p in candidates if "official" in p.name]
    return (official or candidates)[0]


def build_one(source_root: Path, instances_root: Path, code: str, cell_deg: float) -> dict:
    source = _universe_path(source_root, code)
    if source is None:
        return {"tsa_code": code, "status": "skipped", "reason": "no model universe gpkg"}
    layer = pyogrio.list_layers(source)[0][0]
    blocks = pyogrio.read_dataframe(
        source, layer=layer, columns=["BLOCK", "AREA_HA", "THLB_HA"]
    )
    if blocks.crs is None:
        raise SystemExit(f"{source} has no CRS")
    if blocks.crs.to_epsg() != 3005:
        blocks = blocks.to_crs(3005)
    blocks["AREA_HA"] = pd.to_numeric(blocks["AREA_HA"], errors="coerce").fillna(0.0)
    blocks["THLB_HA"] = pd.to_numeric(blocks["THLB_HA"], errors="coerce").fillna(0.0)
    centroids = blocks.geometry.centroid.to_crs(4326)
    lon = np.floor(centroids.x.to_numpy() / cell_deg).astype("int64")
    lat = np.floor(centroids.y.to_numpy() / cell_deg).astype("int64")
    frame = pd.DataFrame(
        {
            "lon": lon,
            "lat": lat,
            "aflb_ha": blocks["AREA_HA"].to_numpy(dtype="float64"),
            "thlb_ha": blocks["THLB_HA"].to_numpy(dtype="float64"),
            "blocks": np.ones(len(blocks), dtype="int64"),
        }
    )
    agg = frame.groupby(["lon", "lat"], as_index=False).sum()
    agg["thlb_share"] = (
        agg["thlb_ha"] / agg["aflb_ha"].where(agg["aflb_ha"] > 0)
    ).fillna(0.0).clip(0.0, 1.0)
    geometry = [
        box(
            row.lon * cell_deg,
            row.lat * cell_deg,
            (row.lon + 1) * cell_deg,
            (row.lat + 1) * cell_deg,
        )
        for row in agg.itertuples(index=False)
    ]
    surface = gpd.GeoDataFrame(
        agg[["aflb_ha", "thlb_ha", "thlb_share", "blocks"]],
        geometry=geometry,
        crs="EPSG:4326",
    )
    out_dir = instances_root / f"tsa-{code}" / "ws4"
    out_dir.mkdir(parents=True, exist_ok=True)
    output = out_dir / "surface.geojson"
    surface.to_file(output, driver="GeoJSON")
    summary = {
        "tsa_code": code,
        "status": "ok",
        "source": str(source),
        "layer": layer,
        "cell_deg": cell_deg,
        "blocks": int(len(blocks)),
        "cells": int(len(surface)),
        "aflb_ha": round(float(surface["aflb_ha"].sum()), 3),
        "thlb_ha": round(float(surface["thlb_ha"].sum()), 3),
        "output": str(output),
        "bytes": output.stat().st_size,
    }
    (out_dir / "surface_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-root", type=Path, default=DEFAULT_SOURCE_ROOT)
    parser.add_argument("--instances-root", type=Path, default=DEFAULT_INSTANCES_ROOT)
    parser.add_argument("--cell-deg", type=float, default=CELL_DEG)
    parser.add_argument("--codes", nargs="*", default=CODES)
    args = parser.parse_args()
    results = []
    for code in args.codes:
        try:
            result = build_one(args.source_root, args.instances_root, code, args.cell_deg)
        except Exception as error:  # noqa: BLE001 - keep the batch going
            result = {"tsa_code": code, "status": "error", "reason": str(error)}
        results.append(result)
        print(json.dumps(result), flush=True)
    print(json.dumps({"built": sum(r["status"] == "ok" for r in results), "total": len(results)}))


if __name__ == "__main__":
    main()
