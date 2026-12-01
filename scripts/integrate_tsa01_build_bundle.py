#!/usr/bin/env python3
"""Map the TSA 01 build's 33 coarse AUs onto the 51-AU BTC curve bundle.

The full build produces BEC x species AUs such as ``ICH_FDI``. The TSR Table 19
bundle produces finer AUs such as ``ICHmw_FDI+LW``. This script keeps the build
AU ids and natural curves, and replaces each managed curve with the BTC curve
from the closest matching stratum and the same SI level.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

import pandas as pd

STRATUM_MAP = {
    "ICH_FDI": "ICHmw_FDI+LW",
    "ESSF_BL": "ESSFwc_BL+SE",
    "ICH_HW": "ICHmw_HW+CW",
    "ESSF_SE": "ESSFwc_SE+BL",
    "ICH_LW": "ICHmw_LW+FDI",
    "ICH_PLI": "ICHmw_PLI+FDI",
    "ICH_CW": "ICHmw_FDI+CW",
    "ESSF_PLI": "ICHmw_PLI+FDI",
    "ICH_FD": "ICHmw_FDI+LW",
    "ICH_SE": "ESSFwc_SE+BL",
    "ESSF_FDI": "ICHmw_FDI+LW",
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-bundle", type=Path, required=True)
    parser.add_argument("--btc-bundle", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    if args.out.exists():
        shutil.rmtree(args.out)
    shutil.copytree(args.build_bundle, args.out)

    build_au = pd.read_csv(args.out / "au_table.csv")
    btc_au = pd.read_csv(args.btc_bundle / "au_table.csv")
    build_points = pd.read_csv(args.out / "curve_points_table.csv")
    btc_points = pd.read_csv(args.btc_bundle / "curve_points_table.csv")

    btc_by_key = {
        (str(row.stratum_code), str(row.si_level)): int(row.managed_curve_id)
        for row in btc_au.itertuples(index=False)
    }

    replaced = 0
    missing = []
    for index, row in build_au.iterrows():
        target_stratum = STRATUM_MAP.get(str(row.stratum_code))
        key = (target_stratum, str(row.si_level))
        source_curve = btc_by_key.get(key)
        if source_curve is None:
            missing.append((int(row.au_id), str(row.stratum_code), str(row.si_level)))
            continue
        source = btc_points[btc_points["curve_id"] == source_curve].sort_values("x")
        if source.empty:
            missing.append((int(row.au_id), str(row.stratum_code), str(row.si_level)))
            continue
        target_curve = int(row.managed_curve_id)
        # Drop the old managed curve points and write the BTC points.
        build_points = build_points[build_points["curve_id"] != target_curve]
        replacement = source.copy()
        replacement["curve_id"] = target_curve
        build_points = pd.concat([build_points, replacement], ignore_index=True)
        replaced += 1

    build_au.to_csv(args.out / "au_table.csv", index=False)
    build_points.to_csv(args.out / "curve_points_table.csv", index=False)
    print(f"wrote {args.out} replaced_AUs={replaced} missing={len(missing)}")
    for item in missing:
        print("missing", item)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
