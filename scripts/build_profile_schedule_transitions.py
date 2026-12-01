#!/usr/bin/env python3
"""Build a target-paced seed schedule that follows post-harvest track transitions.

The original ``build_profile_schedule.py`` holds each block on its initial yield
track for the whole horizon.  That underestimates second-rotation volume because a
harvested natural stand moves to a managed track.  This version keeps the current
track per block, uses the CC treatment's begin/end ages, and switches to the
treatment's ``new_track`` after each harvest, matching ``ws4 simulate``.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

MAX_AGE = 1000
PERIOD_YEARS = 10


def _load(dataset: Path):
    blocks = pd.read_parquet(dataset / "blocks.parquet")
    tracks = pd.read_parquet(dataset / "tracks.parquet")
    features = pd.read_parquet(dataset / "features.parquet")
    curves = pd.read_parquet(dataset / "curves.parquet")
    treatments = pd.read_parquet(dataset / "treatments.parquet")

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

    cc = treatments[treatments["treatment"].astype(str).str.upper() == "CC"].copy()
    cc["begin"] = pd.to_numeric(cc["begin"], errors="coerce").fillna(0).astype(int)
    cc["end"] = pd.to_numeric(cc["end"], errors="coerce").fillna(MAX_AGE).astype(int)
    cc["new_track"] = pd.to_numeric(cc["new_track"], errors="coerce")
    cc_by_track = {}
    for row in cc.itertuples(index=False):
        cc_by_track.setdefault(int(row.track_id), []).append(row)
    blocks = blocks[lookup[blocks["track_id"].to_numpy(int)].sum(axis=1) > 0].copy()
    blocks["age0"] = pd.to_numeric(blocks["offset"], errors="coerce").fillna(0).astype(int)
    blocks["area_ha"] = pd.to_numeric(blocks["area_ha"], errors="coerce").fillna(0.0)
    return blocks, lookup, cc_by_track


def _volume(ages, track_ids, lookup):
    return lookup[track_ids, np.clip(np.asarray(ages, dtype=int), 0, MAX_AGE)]


def _eligible_treatment(rows, age):
    for row in rows:
        if int(row.begin) <= age <= int(row.end):
            return row
    return None


def _run(blocks, lookup, cc_by_track, period_targets, period_years, max_overshoot=0.05):
    block_ids = blocks["block_id"].to_numpy(np.int64)
    track_ids = blocks["track_id"].to_numpy(int)
    areas = blocks["area_ha"].to_numpy(float)
    last_harvest = -blocks["age0"].to_numpy(float)
    current_track = track_ids.copy()
    schedule, achieved, standing_after = [], [], []

    for period, target in enumerate(period_targets):
        year = period * period_years
        ages = (year - last_harvest).astype(int)
        standing_before = float((areas * _volume(ages, current_track, lookup)).sum())

        eligible = []
        for index in range(len(block_ids)):
            if ages[index] < 0:
                continue
            rows = cc_by_track.get(int(current_track[index]))
            treatment = _eligible_treatment(rows, int(ages[index])) if rows else None
            if treatment is None:
                continue
            volume = float(areas[index] * _volume(np.array([ages[index]]), np.array([current_track[index]]), lookup)[0])
            if volume <= 0:
                continue
            eligible.append((index, volume, treatment))

        chosen, total = [], 0.0
        # Prefer the oldest, highest-volume eligible stands first; this mirrors the
        # original seed builder's ordering while respecting treatment eligibility.
        eligible.sort(key=lambda item: (-item[1], -ages[item[0]]))
        for index, block_volume, treatment in eligible:
            if total > 0 and total + block_volume > target * (1.0 + max_overshoot):
                continue
            chosen.append((index, treatment))
            total += block_volume
            if total >= target:
                break

        for index, treatment in chosen:
            schedule.append(
                {"block_id": int(block_ids[index]), "treatment": "CC", "offset": int(year)}
            )
            last_harvest[index] = float(year)
            new_track = treatment.new_track
            if pd.notna(new_track):
                current_track[index] = int(new_track)

        ages_after = (year - last_harvest).astype(int)
        standing_after.append(
            float((areas * _volume(ages_after, current_track, lookup)).sum())
        )
        achieved.append(total)

    return schedule, achieved, standing_after


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--profile", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--summary", type=Path, default=None)
    parser.add_argument("--period-years", type=int, default=PERIOD_YEARS)
    parser.add_argument("--max-overshoot", type=float, default=0.05)
    args = parser.parse_args()

    profile = pd.read_csv(args.profile).sort_values("offset")
    annual = profile["annual_m3"].to_numpy(float)
    n_periods = int(np.ceil(len(annual) / args.period_years))
    targets = [
        float(annual[p * args.period_years : (p + 1) * args.period_years].sum())
        for p in range(n_periods)
    ]
    blocks, lookup, cc_by_track = _load(args.dataset)
    schedule, achieved, standing = _run(
        blocks, lookup, cc_by_track, targets, args.period_years, args.max_overshoot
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
    print(
        json.dumps(
            {
                k: summary[k]
                for k in (
                    "periods",
                    "profile_total_m3",
                    "scheduled_total_m3",
                    "scheduled_blocks",
                    "feasible",
                )
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
