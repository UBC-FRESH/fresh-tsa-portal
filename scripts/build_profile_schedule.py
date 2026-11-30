#!/usr/bin/env python3
"""Build a target-paced seed schedule from a base-case harvest profile.

Default accounting period is ten years; the horizon comes from the profile.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

MIN_AGE = 60
MAX_AGE = 1000
PERIOD_YEARS = 10


def _managed_blocks(dataset: Path):
    blocks = pd.read_parquet(dataset / "blocks.parquet")
    tracks = pd.read_parquet(dataset / "tracks.parquet")
    features = pd.read_parquet(dataset / "features.parquet")
    curves = pd.read_parquet(dataset / "curves.parquet")
    managed = tracks[tracks["name"].str.contains("IFM(managed)", regex=False)]
    managed_ids = set(managed["track_id"].astype(int))
    blocks = blocks[blocks["track_id"].isin(managed_ids)].copy()
    yield_rows = features[features["label"] == "feature.Yield.managed.Total"]
    max_track = int(max(managed_ids)) if managed_ids else 0
    lookup = np.zeros((max_track + 1, MAX_AGE + 1), dtype=float)
    ages = np.arange(MAX_AGE + 1)
    for row in yield_rows.itertuples(index=False):
        points = curves[curves["curve_id"] == row.curve_id].sort_values("x")
        if points.empty:
            continue
        lookup[int(row.track_id)] = np.interp(
            ages, points["x"].to_numpy(float), points["y"].to_numpy(float), left=0.0
        )
    blocks = blocks[lookup[blocks["track_id"].to_numpy(int)].sum(axis=1) > 0].copy()
    blocks["age0"] = pd.to_numeric(blocks["offset"], errors="coerce").fillna(0).astype(int)
    blocks["area_ha"] = pd.to_numeric(blocks["area_ha"], errors="coerce").fillna(0.0)
    return blocks, lookup


def _volume(ages, track_ids, lookup):
    return lookup[track_ids, np.clip(np.asarray(ages, dtype=int), 0, MAX_AGE)]


def _run(blocks, lookup, period_targets, period_years, min_age, max_overshoot=0.05):
    block_ids = blocks["block_id"].to_numpy(np.int64)
    track_ids = blocks["track_id"].to_numpy(int)
    areas = blocks["area_ha"].to_numpy(float)
    last_harvest = -blocks["age0"].to_numpy(float)
    schedule, achieved, standing_after = [], [], []
    for period, target in enumerate(period_targets):
        year = period * period_years
        ages = (year - last_harvest).astype(int)
        standing_before = float((areas * _volume(ages, track_ids, lookup)).sum())
        eligible = np.flatnonzero(ages >= min_age)
        if eligible.size == 0:
            achieved.append(0.0)
            standing_after.append(standing_before)
            continue
        volume = areas[eligible] * _volume(ages[eligible], track_ids[eligible], lookup)
        order = np.lexsort((-volume, -ages[eligible]))
        chosen, total = [], 0.0
        for position in order:
            index = int(eligible[position])
            block_volume = float(volume[position])
            if total > 0 and total + block_volume > target * (1.0 + max_overshoot):
                continue
            chosen.append(index)
            total += block_volume
            if total >= target:
                break
        last_harvest[chosen] = float(year)
        for index in chosen:
            schedule.append(
                {"block_id": int(block_ids[index]), "treatment": "CC", "offset": year}
            )
        achieved.append(total)
        ages_after = (year - last_harvest).astype(int)
        standing_after.append(float((areas * _volume(ages_after, track_ids, lookup)).sum()))
    return schedule, achieved, standing_after


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--profile", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--summary", type=Path, default=None)
    parser.add_argument("--period-years", type=int, default=PERIOD_YEARS)
    parser.add_argument("--min-age", type=int, default=MIN_AGE)
    parser.add_argument("--max-overshoot", type=float, default=0.05)
    args = parser.parse_args()
    profile = pd.read_csv(args.profile).sort_values("offset")
    annual = profile["annual_m3"].to_numpy(float)
    n_periods = int(np.ceil(len(annual) / args.period_years))
    targets = []
    for p in range(n_periods):
        seg = annual[p * args.period_years : (p + 1) * args.period_years]
        targets.append(float(seg.sum()))
    blocks, lookup = _managed_blocks(args.dataset)
    schedule, achieved, standing = _run(
        blocks, lookup, targets, args.period_years, args.min_age, args.max_overshoot
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(schedule).to_csv(args.out, index=False)
    summary = {
        "dataset": str(args.dataset),
        "profile": str(args.profile),
        "period_years": args.period_years,
        "periods": n_periods,
        "profile_total_m3": round(float(annual.sum()), 3),
        "scheduled_total_m3": round(float(sum(achieved)), 3),
        "scheduled_blocks": len({row["block_id"] for row in schedule}),
        "achieved_m3_per_year": [
            round(value / args.period_years, 3) for value in achieved
        ],
        "target_m3_per_year": [
            round(value / args.period_years, 3) for value in targets
        ],
        "min_managed_standing_m3": round(min(standing), 3) if standing else None,
        "final_managed_standing_m3": round(standing[-1], 3) if standing else None,
        "feasible": all(
            value >= target * 0.99 for value, target in zip(achieved, targets, strict=True)
        ),
    }
    summary_path = args.summary or args.out.with_suffix(".summary.json")
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ("periods", "profile_total_m3", "scheduled_total_m3", "scheduled_blocks", "feasible")}, indent=2))


if __name__ == "__main__":
    main()
