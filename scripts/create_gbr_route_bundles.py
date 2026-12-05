#!/usr/bin/env python3
"""Create route-only industrial bundles for TSA 46/47 (GBR North/South).

The GBR TSAs remain portfolio-only for AAC, but they have validated WS4
instances.  This script samples 40 first-period blocks from the instance
fragments and writes the minimum bundle inputs needed by the full-TSA road
builder.  It does not run an industrial LP.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INSTANCES = ROOT.parent / "tsa-instances-consistent"
OUT = ROOT / "scenarios/industrial"
SUPPLY = ROOT / "data/supply_chain/portfolio/tsa_supply.csv"


def _load_builder():
    spec = importlib.util.spec_from_file_location(
        "bundle_builder", ROOT / "scripts/build_all_tsa_supply_chain.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    builder = _load_builder()
    supply = pd.read_csv(SUPPLY, dtype={"tsa": str})
    supply["tsa"] = supply["tsa"].str.zfill(2)
    for code in ("46", "47"):
        instance = INSTANCES / f"tsa-{code}"
        metadata = json.loads((instance / "instance.json").read_text())
        run = instance / metadata["ws4"]["run"]
        schedule = pd.read_csv(run / "schedule.csv")
        ids = set(schedule.loc[schedule["offset"] == 0, "block_id"].astype(int))
        fragments = gpd.read_file(instance / "ws4/fragments.geojson").to_crs(3005)
        fragments["block_id"] = pd.to_numeric(
            fragments["block_id"], errors="coerce"
        )
        fragments = fragments.dropna(subset=["block_id"]).copy()
        fragments["block_id"] = fragments["block_id"].astype(int)
        fragments = fragments[fragments["block_id"].isin(ids)].copy()
        fragments["x"] = fragments.geometry.centroid.x
        fragments["y"] = fragments.geometry.centroid.y
        fragments["area_ha"] = pd.to_numeric(
            fragments["area_ha"], errors="coerce"
        ).fillna(1.0)
        fragments["volume_m3"] = fragments["area_ha"] * 10.0
        if len(fragments) > builder.MAX_BLOCKS:
            keep = np.linspace(
                0, len(fragments) - 1, builder.MAX_BLOCKS
            ).astype(int)
            fragments = fragments.iloc[keep].copy()
        blocks = fragments[["block_id", "area_ha", "volume_m3", "x", "y"]].copy()
        row = supply[supply["tsa"] == code].iloc[0]
        centre = (float(blocks["x"].mean()), float(blocks["y"].mean()))
        mills = builder._mills(centre, row)
        bundle = OUT / f"tsa-{code}"
        bundle.mkdir(parents=True, exist_ok=True)
        blocks.to_csv(bundle / "blocks.csv", index=False)
        mills.to_csv(bundle / "facilities.csv", index=False)
        summary = {
            "schema": "fresh.supply_chain.tsa_bundle.v1",
            "tsa": int(code),
            "name": str(row["name"]),
            "blocks": int(len(blocks)),
            "aac_m3_per_year": float(row["aac_m3_per_year"]),
            "mills": int(len(mills)),
            "network": "route-only GBR bundle",
        }
        (bundle / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
        print(json.dumps({"tsa": code, "blocks": len(blocks), "mills": len(mills)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
