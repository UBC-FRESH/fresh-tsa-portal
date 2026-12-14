#!/usr/bin/env python3
"""Patch the TSA 08 FAIB THLB layer for the official-footprint overlay.

The TSA 08 layer has ``thlb_area_ha`` populated but ``aflb_ha`` set to zero for
all polygons.  The FAIB overlay needs both fields, so this script fills
``aflb_ha`` from the polygon area where it is missing and writes a local GPKG.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import geopandas as gpd
import pandas as pd

DEFAULT_OUT = Path("data/tsa08_thlb_patched.gpkg")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--thlb", type=Path, required=True, help="the FAIB THLB layer")
    parser.add_argument("--layer", default="tsa08_thlb")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    frame = gpd.read_file(args.thlb, layer=args.layer)
    frame["aflb_ha"] = pd.to_numeric(frame["aflb_ha"], errors="coerce").fillna(0.0)
    frame["thlb_area_ha"] = pd.to_numeric(frame["thlb_area_ha"], errors="coerce").fillna(0.0)
    area_missing = pd.to_numeric(frame["area_ha"], errors="coerce").isna()
    frame["area_ha"] = pd.to_numeric(frame["area_ha"], errors="coerce").fillna(
        frame.geometry.area / 10_000.0
    )
    mask = (frame["aflb_ha"] <= 0) & (frame["thlb_area_ha"] > 0)
    frame.loc[mask, "aflb_ha"] = frame.loc[mask, "area_ha"]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    frame.to_file(args.out, driver="GPKG", layer=args.layer)
    summary = {
        "source": str(args.thlb),
        "output": str(args.out),
        "rows": int(len(frame)),
        "aflb_ha": round(float(frame.aflb_ha.sum()), 3),
        "thlb_area_ha": round(float(frame.thlb_area_ha.sum()), 3),
        "filled_aflb_ha": {
            "polygons": int(mask.sum()),
            "rule": "aflb_ha is taken from the polygon area where the layer has none",
        },
        "filled_area_ha": {
            "polygons": int(area_missing.sum()),
            "rule": "area_ha is taken from the polygon geometry where the layer has none",
        },
    }
    args.out.with_suffix(".summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
