#!/usr/bin/env python3
"""Calibrate the TSA 07 VRI age structure to the Golden TSR age-class table.

This is a diagnostic calibration, not a spatial harvest reconstruction.  It preserves
each polygon's species, site index, AU and THLB fraction, and preserves the current age
ordering (youngest polygons stay youngest), but maps the age distribution onto the
Golden TSR Table 29 distribution aged forward to the model start year.

The target is built from the published 2009 THLB age classes:

    0, 1-20, 21-40, 41-60, 61-80, 80-100, 101-120, 121-140, 141-250, 251+

aged forward ``--years-forward`` years, minus ``--harvest-ha`` from the operable
(80+) classes and plus the same area in the new 0..years-forward class.  The default
harvest area is the TSR base case: 513,000 m3/yr / 339 m3/ha * 16 years.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

# Golden TSA TSR4 Data Package, Table 29 (2009 THLB age distribution).
TSR_2009_BINS = (
    (0, 0, 5552),
    (1, 20, 13287),
    (21, 40, 39911),
    (41, 60, 4615),
    (61, 80, 10767),
    (80, 100, 17914),
    (101, 120, 10082),
    (121, 140, 8409),
    (141, 250, 17894),
    (251, 1000, 13099),
)


def target_distribution(years_forward: int, harvest_ha: float):
    """Return contiguous (lower, upper, area) target bins for the model start year."""
    shifted = [
        (lo + years_forward, min(hi + years_forward, 1000), area)
        for lo, hi, area in TSR_2009_BINS
    ]
    # Merge the aged single-year 0 class into the 1-20 class so the bins are contiguous.
    shifted[1] = (shifted[0][0], shifted[1][1], shifted[0][2] + shifted[1][2])
    shifted = shifted[1:]
    # Add the new regeneration class created by the harvest since 2009.
    shifted.insert(0, (0, years_forward, harvest_ha))
    # Remove the harvest area from the operable classes (80+), proportional to area.
    operable = [index for index, (lo, _hi, _area) in enumerate(shifted) if lo >= 80]
    operable_area = sum(shifted[index][2] for index in operable)
    if operable_area <= 0:
        raise ValueError("no operable target area to remove the harvest from")
    rows = []
    for index, (lo, hi, area) in enumerate(shifted):
        if index in operable:
            area -= harvest_ha * area / operable_area
        rows.append((float(lo), float(hi), float(area)))
    total = sum(area for _lo, _hi, area in rows)
    expected = sum(area for _lo, _hi, area in TSR_2009_BINS)
    if abs(total - expected) > 1.0:
        raise ValueError(f"target area changed: {total} vs {expected}")
    return rows


def quantile_ages(current: np.ndarray, weights: np.ndarray, target) -> np.ndarray:
    """Map current ages to the target distribution by cumulative area."""
    order = np.argsort(current, kind="stable")
    weights_sorted = weights[order]
    cumulative = np.cumsum(weights_sorted)
    polygon_mid = cumulative - weights_sorted / 2.0

    target_lo = np.array([lo for lo, _hi, _area in target], dtype=float)
    target_hi = np.array([min(hi, 350.0) for _lo, hi, _area in target], dtype=float)
    target_area = np.array([area for _lo, _hi, area in target], dtype=float)
    target_cum = np.cumsum(target_area)

    mapped_sorted = np.empty_like(polygon_mid)
    for index in range(len(target_area)):
        lower = 0.0 if index == 0 else target_cum[index - 1]
        upper = target_cum[index]
        mask = (polygon_mid >= lower) & (polygon_mid < upper)
        if not np.any(mask):
            continue
        fraction = (polygon_mid[mask] - lower) / max(target_area[index], 1e-9)
        mapped_sorted[mask] = target_lo[index] + fraction * (
            target_hi[index] - target_lo[index]
        )
    mapped_sorted[polygon_mid >= target_cum[-1]] = target_hi[-1]
    mapped = np.empty_like(mapped_sorted)
    mapped[order] = mapped_sorted
    return np.clip(np.rint(mapped).astype(int), 0, 350)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--years-forward", type=int, default=16)
    parser.add_argument("--harvest-ha", type=float, default=513_000 / 339 * 16)
    args = parser.parse_args()

    frame = pd.read_feather(args.input)
    area = pd.to_numeric(frame["POLYGON_AREA"], errors="coerce")
    area = area.fillna(pd.to_numeric(frame["Shape_Area"], errors="coerce") / 10_000.0)
    thlb = area * pd.to_numeric(frame["thlb_raw"], errors="coerce").fillna(0.0).clip(0, 1)
    thlb_mask = thlb > 0
    target = target_distribution(args.years_forward, args.harvest_ha)
    ages = pd.to_numeric(frame.loc[thlb_mask, "PROJ_AGE_1"], errors="coerce").fillna(0).to_numpy(float)
    frame.loc[thlb_mask, "PROJ_AGE_1"] = quantile_ages(ages, thlb[thlb_mask].to_numpy(float), target)
    frame.to_feather(args.output)

    check = pd.to_numeric(frame.loc[thlb_mask, "PROJ_AGE_1"], errors="coerce")
    print(f"wrote {args.output}")
    print(f"THLB area: {thlb[thlb_mask].sum():,.0f} ha")
    print(f"mean age: {np.average(check, weights=thlb[thlb_mask]):.1f} years")
    print("target bins:")
    for lo, hi, target_area in target:
        print(f"  {lo:>4.0f}-{hi:>4.0f}: {target_area:>10,.0f} ha")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
