#!/usr/bin/env python3
"""Patch the TSA 08 FAIB THLB layer for the official-footprint overlay.

The TSA 08 layer has ``thlb_area_ha`` populated but ``aflb_ha`` set to zero for
all polygons.  The FAIB overlay needs both fields, so this script fills
``aflb_ha`` from the polygon area where it is missing and writes a local GPKG.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import geopandas as gpd
import pandas as pd

DEFAULT_THLB = Path("/srv/shared-data/gep/ws4/spatial-thlb/tsa08/tsa08_thlb.gdb")
DEFAULT_OUT = Path("data/tsa08_thlb_patched.gpkg")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--thlb", type=Path, default=DEFAULT_THLB)
    parser.add_argument("--layer", default="tsa08_thlb")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    frame = gpd.read_file(args.thlb, layer=args.layer)
    frame["aflb_ha"] = pd.to_numeric(frame["aflb_ha"], errors="coerce").fillna(0.0)
    frame["thlb_area_ha"] = pd.to_numeric(frame["thlb_area_ha"], errors="coerce").fillna(0.0)
    frame["area_ha"] = pd.to_numeric(frame["area_ha"], errors="coerce").fillna(
        frame.geometry.area / 10_000.0
    )
    mask = (frame["aflb_ha"] <= 0) & (frame["thlb_area_ha"] > 0)
    frame.loc[mask, "aflb_ha"] = frame.loc[mask, "area_ha"]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    frame.to_file(args.out, driver="GPKG", layer=args.layer)
    print(
        f"wrote {args.out} rows={len(frame)} "
        f"aflb_ha={frame.aflb_ha.sum():.1f} thlb_ha={frame.thlb_area_ha.sum():.1f} "
        f"patched={int(mask.sum())}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
