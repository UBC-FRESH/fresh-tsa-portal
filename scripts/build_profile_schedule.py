#!/usr/bin/env python3
"""Build a target-paced seed schedule from a base-case harvest profile.

The seed follows the dataset's own treatment transitions: a stand harvested
under CC regrows on its ``new_track`` curve (the planted/future-managed curve),
not on its original natural curve. It also fits each period to the target band
instead of picking the largest eligible block first, which could overshoot the
period target by several times.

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


def _managed_state(dataset: Path):
    """Return block-level rows, yield lookup and CC transitions.

    Each block may own several managed track rows. The seed keeps one state per
    row (current track and years since last harvest) and sums the rows into a
    block volume, matching how the simulator treats a block-level CC treatment.
    """
    blocks = pd.read_parquet(dataset / "blocks.parquet")
    tracks = pd.read_parquet(dataset / "tracks.parquet")
    features = pd.read_parquet(dataset / "features.parquet")
    curves = pd.read_parquet(dataset / "curves.parquet")
    treatments = pd.read_parquet(dataset / "treatments.parquet")

    managed = tracks[tracks["name"].str.contains("IFM(managed)", regex=False)]
    managed_ids = set(managed["track_id"].astype(int))
    blocks = blocks[blocks["track_id"].isin(managed_ids)].copy()
    max_track = int(max(managed_ids)) if managed_ids else 0

    # The simulator's harvest account reads the product curve, which can differ
    # from the feature curve on treated tracks. Prefer the product curve and fall
    # back to the feature total only where no CC product curve exists.
    products = pd.read_parquet(dataset / "products.parquet")
    harvest_rows = products[
        (products["treatment"] == "CC")
        & (products["label"] == "product.HarvestedVolume.managed.Total.CC")
    ]
    lookup = np.zeros((max_track + 1, MAX_AGE + 1), dtype=float)
    ages = np.arange(MAX_AGE + 1)
    filled: set[int] = set()
    for row in harvest_rows.itertuples(index=False):
        points = curves[curves["curve_id"] == row.curve_id].sort_values("x")
        if points.empty:
            continue
        track = int(row.track_id)
        lookup[track] = np.interp(
            ages, points["x"].to_numpy(float), points["y"].to_numpy(float), left=0.0
        )
        filled.add(track)
    yield_rows = features[features["label"] == "feature.Yield.managed.Total"]
    for row in yield_rows.itertuples(index=False):
        track = int(row.track_id)
        if track in filled:
            continue
        points = curves[curves["curve_id"] == row.curve_id].sort_values("x")
        if points.empty:
            continue
        lookup[track] = np.interp(
            ages, points["x"].to_numpy(float), points["y"].to_numpy(float), left=0.0
        )

    transition = np.full(max_track + 1, -1, dtype=np.int64)
    begin = np.full(max_track + 1, MIN_AGE, dtype=np.int64)
    for row in treatments.itertuples(index=False):
        track = int(row.track_id)
        if track not in managed_ids or str(row.treatment) != "CC":
            continue
        if transition[track] < 0:
            transition[track] = int(row.new_track)
        begin[track] = int(row.begin)

    blocks = blocks[lookup[blocks["track_id"].to_numpy(int)].sum(axis=1) > 0].copy()
    blocks["age0"] = pd.to_numeric(blocks["offset"], errors="coerce").fillna(0).astype(int)
    blocks["area_ha"] = pd.to_numeric(blocks["area_ha"], errors="coerce").fillna(0.0)
    blocks = blocks.sort_values(["block_id", "track_id"]).reset_index(drop=True)
    block_ids, block_index = np.unique(blocks["block_id"].to_numpy(np.int64), return_inverse=True)
    return {
        "block_ids": block_ids,
        "row_block": block_index.astype(np.int64),
        "row_track": blocks["track_id"].to_numpy(np.int64),
        "row_area": blocks["area_ha"].to_numpy(float),
        "row_age0": blocks["age0"].to_numpy(np.int64),
        "lookup": lookup,
        "transition": transition,
        "begin": begin,
    }


def _period_targets(profile: pd.Series, period_years: int):
    annual = profile["annual_m3"].to_numpy(float)
    n_periods = int(np.ceil(len(annual) / period_years))
    targets = []
    for period in range(n_periods):
        segment = annual[period * period_years : (period + 1) * period_years]
        targets.append(float(segment.sum()))
    return targets, float(annual.sum())


def _choose_blocks(
    volumes: np.ndarray,
    eligible: np.ndarray,
    target: float,
    max_overshoot: float,
    priorities: np.ndarray | None = None,
):
    """Pick blocks to approach the target, minimising the worst overshoot.

    Blocks are tried in priority order while they fit under the band. When
    a single block is larger than the remaining need, the smallest block that
    still reaches the target is chosen rather than the largest one. Without
    explicit priorities the largest block is tried first.
    """
    chosen: list[int] = []
    total = 0.0
    cap = target * (1.0 + max_overshoot)
    if priorities is None:
        order = eligible[np.argsort(-volumes[eligible], kind="stable")]
    else:
        order = eligible[np.argsort(priorities[eligible], kind="stable")]
    for block in order:
        volume = float(volumes[block])
        if total + volume > cap:
            continue
        chosen.append(int(block))
        total += volume
        if total >= target:
            return chosen, total
    if total < target and order.size:
        remaining = np.setdiff1d(order, np.asarray(chosen, dtype=np.int64), assume_unique=False)
        if remaining.size:
            need = target - total
            candidates = remaining[volumes[remaining] >= need]
            if candidates.size:
                block = int(candidates[np.argmin(volumes[candidates])])
                chosen.append(block)
                total += float(volumes[block])
    return chosen, total


def _run(state, period_targets, period_years, max_overshoot=0.05):
    block_ids = state["block_ids"]
    row_block = state["row_block"]
    row_area = state["row_area"]
    lookup = state["lookup"]
    transition = state["transition"]
    begin = state["begin"]
    n_blocks = len(block_ids)

    current = state["row_track"].copy()
    last_harvest = -state["row_age0"].astype(float)
    schedule, achieved, standing_after = [], [], []
    for period, target in enumerate(period_targets):
        # A period is a ten-year accounting bin and a schedule may harvest at
        # any year inside it. Valuing the period at its middle year reflects
        # the growth a stand carries into the harvest instead of treating every
        # block as cut on the first day of the decade.
        year = period * period_years + period_years // 2
        row_ages = (year - last_harvest).astype(int)
        clip_ages = np.clip(row_ages, 0, MAX_AGE)
        row_volume = row_area * lookup[current, clip_ages]
        block_volume = np.bincount(row_block, weights=row_volume, minlength=n_blocks)
        margin = row_ages - begin[current]
        block_margin = np.full(n_blocks, np.iinfo(np.int64).max, dtype=np.int64)
        np.minimum.at(block_margin, row_block, margin)
        eligible = np.flatnonzero((block_volume > 0.0) & (block_margin >= 0))
        standing_before = float(block_volume.sum())
        if eligible.size == 0:
            achieved.append(0.0)
            standing_after.append(standing_before)
            continue
        # Harvest the stands that grow the least over the next period first:
        # the ratio of future to current volume is the future standing volume
        # given up for each cubic metre harvested now. Leaving the faster
        # growing stands protects the next periods' supply.
        future_age = np.clip(row_ages + period_years, 0, MAX_AGE)
        row_future = row_area * lookup[current, future_age]
        block_future = np.bincount(row_block, weights=row_future, minlength=n_blocks)
        priorities = np.divide(
            block_future,
            block_volume,
            out=np.full(n_blocks, np.inf, dtype=float),
            where=block_volume > 0.0,
        )
        chosen, total = _choose_blocks(
            block_volume, eligible, target, max_overshoot, priorities
        )
        if chosen:
            chosen_mask = np.isin(row_block, np.asarray(chosen, dtype=np.int64))
            last_harvest[chosen_mask] = float(year)
            next_track = transition[current[chosen_mask]]
            valid = next_track >= 0
            rows = np.flatnonzero(chosen_mask)
            current[rows[valid]] = next_track[valid]
        for block in chosen:
            schedule.append(
                {"block_id": int(block_ids[block]), "treatment": "CC", "offset": year}
            )
        achieved.append(total)
        ages_after = (year - last_harvest).astype(int)
        standing_after.append(
            float((row_area * lookup[current, np.clip(ages_after, 0, MAX_AGE)]).sum())
        )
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
    targets, profile_total = _period_targets(profile, args.period_years)
    state = _managed_state(args.dataset)
    if args.min_age != MIN_AGE:
        state["begin"] = np.maximum(state["begin"], args.min_age)
    schedule, achieved, standing = _run(
        state, targets, args.period_years, args.max_overshoot
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(schedule).to_csv(args.out, index=False)
    summary = {
        "dataset": str(args.dataset),
        "profile": str(args.profile),
        "period_years": args.period_years,
        "periods": len(targets),
        "profile_total_m3": round(profile_total, 3),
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
                key: summary[key]
                for key in (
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
