#!/usr/bin/env python3
"""Replace a compiled dataset's bridge curves with the TSA 01 BTC bundle.

The instance AU table already uses the BTC bundle's 51 AU ids, but the curve
points were left as the bridge values. This script maps each managed track to
its BTC managed (baseline) or treated (post-CC) curve and rewrites the total
feature and product curves. Species curves and non-total accounts are untouched.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

import numpy as np
import pandas as pd


def _points(bundle: Path, curve_id: int) -> pd.DataFrame:
    points = pd.read_csv(bundle / "curve_points_table.csv")
    return points[points["curve_id"] == curve_id].sort_values("x")[["x", "y"]].reset_index(drop=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--btc-bundle", type=Path, required=True)
    args = parser.parse_args()

    if args.out.exists():
        shutil.rmtree(args.out)
    shutil.copytree(args.dataset, args.out)

    bundle_au = pd.read_csv(args.btc_bundle / "au_table.csv")
    by_au = {int(row.au_id): row for row in bundle_au.itertuples(index=False)}
    tracks = pd.read_parquet(args.out / "tracks.parquet")
    features = pd.read_parquet(args.out / "features.parquet")
    products = pd.read_parquet(args.out / "products.parquet")
    curves = pd.read_parquet(args.out / "curves.parquet")

    tracks["au"] = tracks["name"].str.extract(r"AU\((\d+)\)")[0]
    tracks["managed"] = tracks["name"].str.contains("IFM(managed)", regex=False)
    tracks["treated"] = tracks["name"].str.contains("SILV_STATE(cc_pl)", regex=False)

    feature_map = {
        int(track): {int(curve) for curve in curves}
        for track, curves in features[features["label"] == "feature.Yield.managed.Total"]
        .groupby("track_id")["curve_id"].apply(list).items()
    }
    product_map = {
        int(track): {int(curve) for curve in curves}
        for track, curves in products[
            (products["treatment"] == "CC")
            & (products["label"] == "product.HarvestedVolume.managed.Total.CC")
        ].groupby("track_id")["curve_id"].apply(list).items()
    }
    replaced: dict[int, int] = {}
    replacements: list[pd.DataFrame] = []
    points_cache: dict[int, pd.DataFrame] = {}
    for row in tracks[tracks["managed"]].itertuples(index=False):
        au = int(row.au)
        source = by_au.get(au)
        if source is None:
            continue
        target_id = int(source.treated_curve_id if row.treated else source.managed_curve_id)
        new_points = points_cache.get(target_id)
        if new_points is None:
            new_points = _points(args.btc_bundle, target_id)
            points_cache[target_id] = new_points
        if new_points.empty:
            continue
        for curve_id in feature_map.get(int(row.track_id), set()) | product_map.get(
            int(row.track_id), set()
        ):
            curve_id = int(curve_id)
            if curve_id in replaced:
                continue
            replacement = new_points.copy()
            replacement["curve_id"] = curve_id
            replacements.append(replacement)
            replaced[curve_id] = target_id
    if replaced:
        curves = curves[~curves["curve_id"].isin(replaced)]
        curves = pd.concat([curves, *replacements], ignore_index=True)

    target = args.out / "curves.parquet"
    if target.exists():
        target.chmod(0o644)
    curves.to_parquet(target, index=False)
    print(f"replaced {len(replaced)} curve ids on {args.out}")
    sample = sorted(replaced.items())[:8]
    for curve_id, btc_id in sample:
        points = curves[curves["curve_id"] == curve_id].sort_values("x")
        print(
            f"  curve {curve_id} <- BTC {btc_id}: "
            f"y100={float(np.interp(100, points.x, points.y)):.1f} "
            f"y200={float(np.interp(200, points.x, points.y)):.1f}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
