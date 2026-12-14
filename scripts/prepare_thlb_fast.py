#!/usr/bin/env python3
"""Extract Proxy THLB candidates for a TSA with GDAL's spatial filter.

The provincial Proxy THLB has 13.4 million polygons. Reading it with a bbox
through geopandas repeatedly takes many minutes. GDAL's C++ spatial filter
extracts the TSA window in seconds; the result is then written as a compact
GeoPackage for the raster-based THLB split.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import geopandas as gpd
from osgeo import gdal

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "catalog" / "tsa_catalog.json"
WORKSPACE = ROOT.parent
DEFAULT_GDB = (
    WORKSPACE
    / "fresh-community-forests"
    / "data"
    / "downloads"
    / "proxy_thlb"
    / "provincial_pthlb.gdb"
)
DEFAULT_LAYER = "provincial_pthlb"


def _tsa_man_unit(slug: str) -> str:
    payload = json.loads(CATALOG.read_text(encoding="utf-8"))
    for row in payload.get("tsas", []):
        if row.get("slug") == slug:
            return f"{row['tsa_name']} TSA"
    raise SystemExit(f"unknown slug in catalog: {slug}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instance-root", type=Path, required=True)
    parser.add_argument("--gdb", type=Path, default=DEFAULT_GDB)
    parser.add_argument("--layer", default=DEFAULT_LAYER)
    parser.add_argument("--man-unit", default=None)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)

    root = args.instance_root.resolve()
    slug = root.name
    man_unit = args.man_unit or _tsa_man_unit(slug)
    aoi_path = root / "data" / "source" / "aoi" / f"{slug}.gpkg"
    if not aoi_path.exists():
        raise FileNotFoundError(aoi_path)
    if not args.gdb.exists():
        raise FileNotFoundError(args.gdb)

    aoi = gpd.read_file(aoi_path, layer="aoi").to_crs("EPSG:3005")
    out = args.out or (root / "data" / "source" / "thlb" / "thlb.gpkg")
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name("thlb_bbox.gpkg")
    for path in (tmp, out):
        path.unlink(missing_ok=True)

    gdal.VectorTranslate(
        str(tmp),
        str(args.gdb),
        options=gdal.VectorTranslateOptions(
            format="GPKG",
            layers=[args.layer],
            layerName="thlb",
            spatFilter=tuple(aoi.total_bounds),
            layerCreationOptions=["SPATIAL_INDEX=YES"],
            transactionSize="unlimited",
        ),
    )
    if not tmp.exists():
        raise RuntimeError("GDAL THLB extraction failed")

    frame = gpd.read_file(tmp, layer="thlb").to_crs("EPSG:3005")
    frame = frame[frame["pthlb_fact"].fillna(0) > 0].copy()
    if "man_unit" in frame.columns:
        frame = frame[
            frame["man_unit"].astype(str).str.casefold() == man_unit.casefold()
        ].copy()
    frame = frame[["pthlb_fact", "man_unit", "geometry"]]
    if frame.empty:
        raise SystemExit(f"No THLB candidates for {man_unit} in {slug}")
    frame.to_file(out, layer="thlb", driver="GPKG")
    tmp.unlink(missing_ok=True)

    summary = {
        "slug": slug,
        "man_unit": man_unit,
        "candidates": len(frame),
        "window_area_ha": round(
            float((frame.geometry.area / 10_000.0 * frame["pthlb_fact"]).sum()), 2
        ),
        "man_units": sorted(frame["man_unit"].astype(str).unique())[:50],
        "output": str(out),
    }
    out.with_suffix(".summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
