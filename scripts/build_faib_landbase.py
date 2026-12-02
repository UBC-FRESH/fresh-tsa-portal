#!/usr/bin/env python3
"""Build an AFLB/THLB FAIB overlay layer from the official block universe.

Some TSA THLB gdb layers carry `aflb_ha` columns that are entirely zero. The
official model universe already has the authoritative block area and THLB
share, so this writes a FAIB-compatible layer with `aflb_ha` and
`thlb_area_ha` per block for `apply_faib_thlb.py`.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import geopandas as gpd
import pandas as pd


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--universe", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--layer", required=True)
    args = parser.parse_args()

    universe = gpd.read_file(args.universe)
    area = pd.to_numeric(universe.get("AREA_HA"), errors="coerce")
    if area is None:
        area = universe.geometry.area / 10_000.0
    if "THLB_HA" in universe.columns:
        thlb = pd.to_numeric(universe["THLB_HA"], errors="coerce")
    else:
        thlb = area * pd.to_numeric(universe.get("THLB_FACT"), errors="coerce")
    layer = gpd.GeoDataFrame(
        {
            "aflb_ha": area,
            "thlb_area_ha": thlb,
            "geometry": universe.geometry,
        },
        crs=universe.crs,
    )
    layer = layer.loc[
        (layer["aflb_ha"] > 0)
        & layer.geometry.notna()
        & ~layer.geometry.is_empty
    ].copy()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    layer.to_file(args.out, layer=args.layer, driver="GPKG")
    print(
        f"wrote {args.out} layer={args.layer} rows={len(layer):,} "
        f"aflb_ha={layer['aflb_ha'].sum():,.1f} "
        f"thlb_area_ha={layer['thlb_area_ha'].sum():,.1f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
