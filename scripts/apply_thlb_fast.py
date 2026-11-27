#!/usr/bin/env python3
"""Split FEMIC fragments into managed/unmanaged portions using the Proxy THLB.

The original ``clip_fragments.py`` performs two full polygon overlays and writes
a shapefile, which is prohibitively slow for TSA-scale fragment inventories. This
script rasterises the fragment IDs and the Proxy THLB factor onto a common grid,
then uses ``numpy.bincount`` to compute the area-weighted THLB fraction for every
fragment. The output is a tabular Parquet fragment inventory that WS4 can build
directly; no geometry overlay or shapefile rewrite is required.

Each input fragment produces one or two rows:

* ``IFM=managed`` with ``AREA_HA * fraction``
* ``IFM=unmanaged`` with ``AREA_HA * (1 - fraction)``

Rows receive new unique ``BLOCK`` ids so the two portions can be scheduled
independently.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.features import rasterize
from rasterio.transform import from_origin

DEFAULT_THLB = Path("data/source/thlb/thlb.gpkg")
MIN_AREA_HA = 0.001


def _grid(
    fragments: gpd.GeoDataFrame,
    thlb: gpd.GeoDataFrame,
    resolution: float,
) -> tuple[rasterio.Affine, int, int]:
    bounds = np.array(
        [
            fragments.total_bounds,
            thlb.total_bounds,
        ]
    )
    minx = float(bounds[:, 0].min())
    miny = float(bounds[:, 1].min())
    maxx = float(bounds[:, 2].max())
    maxy = float(bounds[:, 3].max())
    width = max(1, int(np.ceil((maxx - minx) / resolution)))
    height = max(1, int(np.ceil((maxy - miny) / resolution)))
    # Align the origin to the resolution so neighbouring TSA grids agree.
    minx = np.floor(minx / resolution) * resolution
    miny = np.floor(miny / resolution) * resolution
    return from_origin(minx, miny + height * resolution, resolution, resolution), height, width


def _fractions(
    fragments: gpd.GeoDataFrame,
    thlb: gpd.GeoDataFrame,
    resolution: float,
) -> np.ndarray:
    transform, height, width = _grid(fragments, thlb, resolution)
    fragment_raster = rasterize(
        ((geom, index) for index, geom in enumerate(fragments.geometry, start=1)),
        out_shape=(height, width),
        transform=transform,
        fill=0,
        dtype="int32",
        all_touched=True,
    )
    thlb_raster = rasterize(
        (
            (geom, float(fact))
            for geom, fact in zip(thlb.geometry, thlb["pthlb_fact"], strict=True)
        ),
        out_shape=(height, width),
        transform=transform,
        fill=0.0,
        dtype="float32",
        all_touched=True,
    )
    ids = fragment_raster.ravel()
    values = thlb_raster.ravel()
    mask = ids > 0
    if not mask.any():
        raise RuntimeError("fragment raster is empty")
    sums = np.bincount(ids[mask], weights=values[mask], minlength=len(fragments) + 1)
    counts = np.bincount(ids[mask], minlength=len(fragments) + 1)
    fractions = sums[1:] / np.maximum(counts[1:], 1)
    return np.clip(fractions, 0.0, 1.0)


def _split(
    fragments: gpd.GeoDataFrame,
    fractions: np.ndarray,
) -> pd.DataFrame:
    base = fragments.drop(columns="geometry").copy()
    if "AREA_HA" in base.columns:
        area = pd.to_numeric(base["AREA_HA"], errors="coerce")
    else:
        area = pd.Series(fragments.geometry.area / 10_000.0, index=base.index)
    base["AREA_HA"] = area.fillna(0.0).astype(float)
    base["THLB_FRAC"] = np.round(fractions, 6)
    total = base["AREA_HA"].to_numpy()

    managed = base.copy()
    managed["AREA_HA"] = total * fractions
    managed["IFM"] = "managed"
    unmanaged = base.copy()
    unmanaged["AREA_HA"] = total * (1.0 - fractions)
    unmanaged["IFM"] = "unmanaged"

    managed = managed[managed["AREA_HA"] >= MIN_AREA_HA]
    unmanaged = unmanaged[unmanaged["AREA_HA"] >= MIN_AREA_HA]
    result = pd.concat([managed, unmanaged], ignore_index=True)
    if result.empty:
        raise RuntimeError("no THLB split rows produced")
    result["BLOCK"] = np.arange(1, len(result) + 1, dtype=np.int64)
    result["FRAGMENT_I"] = np.arange(1, len(result) + 1, dtype=np.int64)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instance-root", type=Path, required=True)
    parser.add_argument("--thlb", type=Path, default=None)
    parser.add_argument("--resolution", type=float, default=20.0)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)

    root = args.instance_root.resolve()
    thlb_path = args.thlb or (root / DEFAULT_THLB)
    fragments_path = root / "output" / "patchworks" / "fragments" / "fragments.shp"
    if not fragments_path.exists():
        raise FileNotFoundError(fragments_path)
    if not thlb_path.exists():
        raise FileNotFoundError(thlb_path)

    fragments = gpd.read_file(fragments_path).to_crs("EPSG:3005")
    thlb = gpd.read_file(thlb_path, layer="thlb").to_crs("EPSG:3005")
    thlb = thlb[thlb["pthlb_fact"].fillna(0) > 0].copy()
    if thlb.empty:
        raise RuntimeError("THLB layer is empty")

    fractions = _fractions(fragments, thlb, args.resolution)
    result = _split(fragments, fractions)

    out = args.out or (
        root / "output" / "patchworks" / "fragments" / "fragments_thlb.parquet"
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    result.to_parquet(out, index=False)
    summary = {
        "fragments": len(fragments),
        "rows": len(result),
        "resolution_m": args.resolution,
        "area_ha": round(float(result["AREA_HA"].sum()), 2),
        "managed_ha": round(
            float(result.loc[result["IFM"] == "managed", "AREA_HA"].sum()), 2
        ),
        "unmanaged_ha": round(
            float(result.loc[result["IFM"] == "unmanaged", "AREA_HA"].sum()), 2
        ),
        "managed_fraction": round(
            float(result.loc[result["IFM"] == "managed", "AREA_HA"].sum())
            / float(result["AREA_HA"].sum()),
            4,
        ),
        "thlb_input_ha": round(
            float((thlb.geometry.area / 10_000.0 * thlb["pthlb_fact"]).sum()), 2
        ),
        "output": str(out),
    }
    out.with_suffix(".summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
