#!/usr/bin/env python3
"""Build a volume-paced (oldest-first) 100-year schedule from a WS4 dataset.

WS4's metaheuristic optimiser is effective on small instances but its greedy
seed becomes very expensive at TSA scale (hundreds of thousands of blocks). This
script builds a deterministic even-flow schedule directly from the compiled
dataset:

1. resolve the managed tracks and their yield curves;
2. simulate the inventory in ten-year periods;
3. in each period, harvest the oldest eligible blocks until the period target
   is reached;
4. regrow harvested blocks and continue.

It can either use an explicit target or binary-search the highest flat harvest
level that can be sustained in every decade. The resulting CSV is a valid WS4
schedule and can also seed ``ws4 optimize`` when a shorter local search is
wanted.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

PERIOD_YEARS = 10
PERIODS = 10
MIN_AGE = 60
MAX_AGE = 1000


def _managed_blocks(
    dataset: Path,
) -> tuple[pd.DataFrame, np.ndarray, float]:
    blocks = pd.read_parquet(dataset / "blocks.parquet")
    total_area_ha = float(blocks["area_ha"].sum())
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
            ages,
            points["x"].to_numpy(dtype=float),
            points["y"].to_numpy(dtype=float),
            left=0.0,
        )
    blocks = blocks[lookup[blocks["track_id"].to_numpy(dtype=int)].sum(axis=1) > 0].copy()
    blocks["age0"] = pd.to_numeric(blocks["offset"], errors="coerce").fillna(0).astype(int)
    blocks["area_ha"] = pd.to_numeric(blocks["area_ha"], errors="coerce").fillna(0.0)
    return blocks, lookup, total_area_ha


def _volume(ages: np.ndarray, track_ids: np.ndarray, lookup: np.ndarray) -> np.ndarray:
    clipped = np.clip(np.asarray(ages, dtype=int), 0, MAX_AGE)
    return lookup[track_ids, clipped]


def _run(
    blocks: pd.DataFrame,
    lookup: np.ndarray,
    target_m3: float,
    min_age: int,
) -> tuple[list[dict[str, object]], list[float], list[float]]:
    block_ids = blocks["block_id"].to_numpy(dtype=np.int64)
    track_ids = blocks["track_id"].to_numpy(dtype=int)
    areas = blocks["area_ha"].to_numpy(dtype=float)
    last_harvest = -blocks["age0"].to_numpy(dtype=float)

    schedule: list[dict[str, object]] = []
    achieved: list[float] = []
    standing_after: list[float] = []
    for period in range(PERIODS):
        year = period * PERIOD_YEARS
        ages = (year - last_harvest).astype(int)
        standing_before = float(
            (areas * _volume(ages, track_ids, lookup)).sum()
        )
        eligible = np.flatnonzero(ages >= min_age)
        if eligible.size == 0:
            achieved.append(0.0)
            standing_after.append(standing_before)
            continue
        volume = areas[eligible] * _volume(ages[eligible], track_ids[eligible], lookup)
        # Oldest first; ties favour the larger block.
        order = np.lexsort((-volume, -ages[eligible]))
        chosen: list[int] = []
        total = 0.0
        for position in order:
            index = int(eligible[position])
            chosen.append(index)
            total += float(volume[position])
            if total >= target_m3:
                break
        last_harvest[chosen] = float(year)
        for index in chosen:
            schedule.append(
                {"block_id": int(block_ids[index]), "treatment": "CC", "offset": year}
            )
        achieved.append(total)
        ages_after = (year - last_harvest).astype(int)
        standing_after.append(
            float((areas * _volume(ages_after, track_ids, lookup)).sum())
        )
    return schedule, achieved, standing_after


def _feasible(
    achieved: list[float],
    standing_after: list[float],
    target_m3: float,
    initial_standing: float,
    inventory_floor: float,
) -> bool:
    if not all(value >= target_m3 * 0.99 for value in achieved):
        return False
    floor = inventory_floor * initial_standing
    return all(value >= floor for value in standing_after)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--target", type=float, default=None, help="Flat annual target, m3/yr")
    parser.add_argument("--aac", type=float, default=None, help="Current AAC, m3/yr")
    parser.add_argument("--min-age", type=int, default=MIN_AGE)
    parser.add_argument(
        "--inventory-floor",
        type=float,
        default=0.7,
        help="Minimum managed standing as a fraction of the initial inventory",
    )
    parser.add_argument(
        "--search-multiplier",
        type=float,
        default=4.0,
        help="Upper-bound multiplier on initial standing / 10 periods",
    )
    parser.add_argument("--summary", type=Path, default=None)
    args = parser.parse_args(argv)

    blocks, lookup, total_area_ha = _managed_blocks(args.dataset)
    if blocks.empty:
        raise SystemExit("no managed blocks with yield curves")
    track_ids = blocks["track_id"].to_numpy(dtype=int)
    areas = blocks["area_ha"].to_numpy(dtype=float)
    standing = float(
        (areas * _volume(blocks["age0"].to_numpy(dtype=int), track_ids, lookup)).sum()
    )
    max_flat = standing / PERIODS * args.search_multiplier

    low, high = 0.0, max_flat
    for _ in range(24):
        mid = (low + high) / 2.0
        _, achieved, standing_after = _run(blocks, lookup, mid, args.min_age)
        if _feasible(
            achieved,
            standing_after,
            mid,
            standing,
            args.inventory_floor,
        ):
            low = mid
        else:
            high = mid
    max_sustainable = low

    requested: float | None = None
    capped = False
    if args.target is not None:
        requested = float(args.target) * PERIOD_YEARS
    elif args.aac is not None:
        requested = float(args.aac) * PERIOD_YEARS
    if requested is None:
        target = max_sustainable * 0.98
    elif requested > max_sustainable * 1.05:
        target = max_sustainable * 0.98
        capped = True
    else:
        # Within model tolerance of the current AAC: schedule at the highest
        # feasible level rather than declaring the AAC infeasible.
        target = min(requested, max_sustainable * 0.98)
    schedule, achieved, standing_after = _run(
        blocks, lookup, target, args.min_age
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(schedule).to_csv(args.out, index=False)

    summary = {
        "dataset": str(args.dataset),
        "aac_m3_per_year": round(float(args.aac), 3) if args.aac is not None else None,
        "max_sustainable_m3_per_year": round(max_sustainable / PERIOD_YEARS, 3),
        "target_m3_per_year": round(target / PERIOD_YEARS, 3),
        "target_capped": capped,
        "achieved_m3_per_year": [round(value / PERIOD_YEARS, 3) for value in achieved],
        "achieved_total_m3": round(float(sum(achieved)), 3),
        "scheduled_blocks": len({row["block_id"] for row in schedule}),
        "min_age": args.min_age,
        "inventory_floor": args.inventory_floor,
        "initial_managed_standing_m3": round(standing, 3),
        "final_managed_standing_m3": round(standing_after[-1], 3)
        if standing_after
        else None,
        "min_managed_standing_m3": round(min(standing_after), 3)
        if standing_after
        else None,
        "managed_blocks": len(blocks),
        "area_ha": round(total_area_ha, 2),
        "managed_area_ha": round(float(areas.sum()), 2),
        "managed_fraction": round(float(areas.sum()) / total_area_ha, 4)
        if total_area_ha
        else None,
        "standing_m3": round(standing, 3),
        "feasible": _feasible(
            achieved, standing_after, target, standing, args.inventory_floor
        ),
    }
    summary_path = args.summary or args.out.with_suffix(".summary.json")
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
