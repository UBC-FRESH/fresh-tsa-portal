#!/usr/bin/env python3
"""Annotate the 33 generic bundles with explicit road/linkage scope.

The 40 blocks per bundle are the demand and linkage sample; the road graph is
built over the TSA boundary.  This script makes that distinction explicit in
each ``summary.json`` and records the number of potential connectivity bridges.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BUNDLES = ROOT / "scenarios/industrial"


def main() -> int:
    updated = 0
    for path in sorted(BUNDLES.glob("tsa-[0-9][0-9]/summary.json")):
        summary = json.loads(path.read_text())
        source = str(summary.get("road_source", ""))
        if "DRA/FTEN" not in source and "potential-only" not in source:
            continue
        summary["road_scope"] = "TSA boundary"
        summary["linkage_scope"] = "40-block demand sample"
        bridges = path.parent / "road_network" / "bridges.csv"
        if bridges.is_file():
            try:
                summary["road_bridge_segments"] = int(len(pd.read_csv(bridges)))
            except pd.errors.EmptyDataError:
                summary["road_bridge_segments"] = 0
        else:
            summary["road_bridge_segments"] = 0
        path.write_text(json.dumps(summary, indent=2) + "\n")
        updated += 1
    print(json.dumps({"updated": updated}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
