#!/usr/bin/env python3
"""Integrate a TSA BTC output CSV into a FEMIC curve bundle.

The build AU table's ``source_managed_local_au_id`` (21000/22000/23000) is the
feature_id in the BTC TSR output. This script replaces each AU's managed and
treated total curves with the BTC MVcon age series, leaving natural curves and
species proportions untouched.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

AGES = list(range(0, 351, 10))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instance-root", type=Path, required=True)
    parser.add_argument("--btc-output", type=Path, required=True)
    parser.add_argument("--bundle", default="data/model_input_bundle")
    parser.add_argument("--out", default="data/model_input_bundle_btc")
    args = parser.parse_args()

    root = args.instance_root.resolve()
    source = root / args.bundle
    target = root / args.out
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(source, target)

    au = pd.read_csv(target / "au_table.csv")
    points = pd.read_csv(target / "curve_points_table.csv")
    btc = pd.read_csv(args.btc_output)
    btc = btc.set_index("feature_id")

    replaced = 0
    missing = []
    for row in au.itertuples(index=False):
        raw_id = getattr(row, "source_managed_local_au_id")
        if pd.isna(raw_id):
            missing.append(f"au-{row.au_id}-no-managed-id")
            continue
        feature_id = int(raw_id)
        if feature_id not in btc.index:
            missing.append(feature_id)
            continue
        source_row = btc.loc[feature_id]
        values = []
        for age in AGES:
            column = f"MVcon_{age}"
            values.append(float(source_row[column]) if column in source_row else np.nan)
        frame = pd.DataFrame({"curve_id": int(row.treated_curve_id), "x": AGES, "y": values})
        points = points[points["curve_id"] != int(row.treated_curve_id)]
        points = pd.concat([points, frame], ignore_index=True)
        replaced += 1

    points.to_csv(target / "curve_points_table.csv", index=False)
    au.to_csv(target / "au_table.csv", index=False)
    print(f"wrote {target} replaced_AUs={replaced} missing={len(missing)}")
    if missing:
        print("missing feature ids", sorted(set(missing))[:20])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
