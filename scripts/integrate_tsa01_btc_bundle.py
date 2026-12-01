#!/usr/bin/env python3
"""Integrate generated TSA 01 BTC managed curves into a FEMIC curve bundle.

The bundle keeps its natural curves and AU structure. For each AU, the mapper
provides one existing-managed and one future-managed BTC feature. This script
adds both curves to the bundle and points ``managed_curve_id`` at the
existing-managed curve. The future curve is recorded in ``treated_curve_id``
for the post-harvest transition step.
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def _btc_curve(path: Path, feature_id: int) -> list[tuple[int, float]]:
    frame = pd.read_csv(path)
    row = frame[frame["feature_id"].astype(int) == int(feature_id)]
    if row.empty:
        return []
    record = row.iloc[0]
    points = []
    for column in frame.columns:
        if not str(column).startswith("MVcon_"):
            continue
        age = int(str(column).split("_", 1)[1])
        con = record.get(f"MVcon_{age}", 0.0)
        dec = record.get(f"MVdec_{age}", 0.0)
        if pd.isna(con) and pd.isna(dec):
            continue
        points.append((age, float(0.0 if pd.isna(con) else con) + float(0.0 if pd.isna(dec) else dec)))
    return sorted(points)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle-in", type=Path, required=True)
    parser.add_argument("--bundle-out", type=Path, required=True)
    parser.add_argument("--existing-output", type=Path, required=True)
    parser.add_argument("--future-output", type=Path, required=True)
    parser.add_argument("--mapping", type=Path, required=True)
    parser.add_argument("--existing-curve-base", type=int, default=130000)
    parser.add_argument("--future-curve-base", type=int, default=140000)
    args = parser.parse_args()

    if args.bundle_out.exists():
        shutil.rmtree(args.bundle_out)
    shutil.copytree(args.bundle_in, args.bundle_out)

    au = pd.read_csv(args.bundle_out / "au_table.csv")
    curve_table = pd.read_csv(args.bundle_out / "curve_table.csv")
    points = pd.read_csv(args.bundle_out / "curve_points_table.csv")
    mapping = json.loads(args.mapping.read_text(encoding="utf-8"))

    new_curve_rows = []
    new_point_rows = []
    integrated = 0
    fallbacks = []
    for index, row in au.iterrows():
        mapping_row = mapping.get(str(int(row.au_id)))
        if not mapping_row:
            continue
        existing_feature = mapping_row.get("existing_feature")
        future_feature = mapping_row.get("future_feature")
        if existing_feature is None:
            continue
        existing_curve = args.existing_curve_base + index
        future_curve = args.future_curve_base + index
        for curve_id, feature_id, output in (
            (existing_curve, existing_feature, args.existing_output),
            (future_curve, future_feature, args.future_output),
        ):
            if feature_id is None:
                continue
            curve_points = _btc_curve(output, int(feature_id))
            if not curve_points:
                fallbacks.append((int(row.au_id), str(row.stratum_code), str(row.si_level), int(feature_id), "existing" if curve_id == existing_curve else "future"))
                continue
            new_curve_rows.append(
                {
                    "Unnamed: 0": len(curve_table) + len(new_curve_rows),
                    "curve_id": curve_id,
                    "curve_type": "managed",
                }
            )
            for age, volume in curve_points:
                new_point_rows.append(
                    {
                        "Unnamed: 0": len(points) + len(new_point_rows),
                        "curve_id": curve_id,
                        "x": age,
                        "y": round(volume, 3),
                    }
                )
        if any(item[0] == int(row.au_id) and item[4] == "existing" for item in fallbacks):
            pass
        else:
            au.at[index, "managed_curve_id"] = existing_curve
        if any(item[0] == int(row.au_id) and item[4] == "future" for item in fallbacks):
            pass
        else:
            au.at[index, "treated_curve_id"] = future_curve
        integrated += 1

    curve_table = pd.concat([curve_table, pd.DataFrame(new_curve_rows)], ignore_index=True)
    points = pd.concat([points, pd.DataFrame(new_point_rows)], ignore_index=True)
    au.to_csv(args.bundle_out / "au_table.csv", index=False)
    curve_table.to_csv(args.bundle_out / "curve_table.csv", index=False)
    points.to_csv(args.bundle_out / "curve_points_table.csv", index=False)
    print(
        f"wrote {args.bundle_out} integrated_AUs={integrated} "
        f"curves_added={len(new_curve_rows)} points_added={len(new_point_rows)} "
        f"fallbacks={len(fallbacks)}"
    )
    for item in fallbacks:
        print("fallback", item)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
