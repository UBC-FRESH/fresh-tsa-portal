#!/usr/bin/env python3
"""Reassign the age 1-29 cohort to the TSA's own analysis units.

The first BTC rebuild added the young cohort by copying the nearest base
stand's AU. That is spatially convenient but wrong where the nearest stand is a
different species or SI class. This script keeps the same young polygons and
reassigns each one from the TSA's model universe:

    (BEC zone, leading species, SI class) -> AU

The lookup is learned from the model universe's own AU assignments: for each
BEC/species/level combination the median site index and modal AU are used, and a
young stand is assigned to the level whose median SI is closest. The AU table
then supplies the canonical stratum label and curve ids. Falls back to the
existing (nearest) AU only when the model universe has no BEC/species match.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

ALIASES = {
    "S": ["SX", "SW", "SE", "SB", "S"],
    "PLI": ["PL", "PLI"],
    "FDI": ["FD", "FDI"],
    "B": ["BL", "B"],
    "ACT": ["AT", "ACT"],
    "SE": ["SE", "SX"],
    "SW": ["SW", "SE", "SX"],
    "SB": ["SB", "SX", "SE"],
    "SX": ["SX", "SE"],
    "FD": ["FD", "FDI"],
    "PL": ["PL", "PLI"],
    "BL": ["BL", "B"],
    "AT": ["AT", "ACT"],
    "PY": ["PL", "PY"],
    "EP": ["EP"],
    "LW": ["LW"],
    "CW": ["CW"],
    "HW": ["HW"],
    "HM": ["HM"],
    "LA": ["LA"],
    "PA": ["PA"],
    "BG": ["BG"],
    "DR": ["DR"],
    "LT": ["LT"],
    "PW": ["PW"],
    "YC": ["YC"],
    "SS": ["SS"],
}


def _normalise(frame: pd.DataFrame) -> None:
    for column in ("BEC_ZONE_CODE", "SPECIES_CD_1"):
        frame[column] = frame[column].astype(str).str.upper().str.strip()


def _lookup(model_universe: pd.DataFrame) -> pd.DataFrame:
    mu = model_universe.copy()
    mu["SITE_INDEX"] = pd.to_numeric(mu["SITE_INDEX"], errors="coerce")
    _normalise(mu)
    mu = mu.loc[mu["SITE_INDEX"].notna()]
    grouped = (
        mu.groupby(["BEC_ZONE_CODE", "SPECIES_CD_1", "si_level"])
        .agg(
            n=("SITE_INDEX", "size"),
            median_si=("SITE_INDEX", "median"),
            au_id=("au_id", lambda values: Counter(values).most_common(1)[0][0]),
        )
        .reset_index()
    )
    return grouped


def _candidates(lookup: pd.DataFrame, bec: str, species: str) -> pd.DataFrame:
    candidates = lookup[(lookup["BEC_ZONE_CODE"] == bec) & (lookup["SPECIES_CD_1"] == species)]
    if not candidates.empty:
        return candidates
    for alias in ALIASES.get(species, [species]):
        candidates = lookup[(lookup["BEC_ZONE_CODE"] == bec) & (lookup["SPECIES_CD_1"] == alias)]
        if not candidates.empty:
            return candidates
    return candidates


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instance-root", type=Path, required=True)
    parser.add_argument("--model-universe", type=Path, required=True)
    parser.add_argument("--au-table", type=Path, required=True)
    parser.add_argument("--checkpoint", default="data/vri_vclr1p_checkpoint7_young.feather")
    parser.add_argument("--out", default="data/vri_vclr1p_checkpoint7_young_au.feather")
    parser.add_argument("--report", type=Path, default=None)
    args = parser.parse_args()

    root = args.instance_root.resolve()
    checkpoint = Path(args.checkpoint)
    output = Path(args.out)
    checkpoint_path = checkpoint if checkpoint.is_absolute() else root / checkpoint
    output_path = output if output.is_absolute() else root / output

    frame = pd.read_feather(checkpoint_path)
    if "FEATURE_ID" not in frame.columns:
        frame = frame.reset_index()
    frame["FEATURE_ID"] = pd.to_numeric(frame["FEATURE_ID"], errors="coerce").astype("Int64")
    age = pd.to_numeric(frame["PROJ_AGE_1"], errors="coerce")
    young_mask = age.between(1, 29)
    if not young_mask.any():
        frame.set_index("FEATURE_ID").to_feather(output_path)
        print("no young rows to reassign")
        return 0

    model_universe = pd.read_feather(args.model_universe)
    au = pd.read_csv(args.au_table)
    au_by_id = {int(row.au_id): row for row in au.itertuples(index=False)}
    lookup = _lookup(model_universe)

    young = frame.loc[young_mask].copy()
    _normalise(young)
    young["SITE_INDEX"] = pd.to_numeric(young["SITE_INDEX"], errors="coerce")

    assigned_au: list[object] = []
    matched = 0
    fallback = 0
    for row in young.itertuples(index=False):
        candidates = _candidates(lookup, row.BEC_ZONE_CODE, row.SPECIES_CD_1)
        if candidates.empty or pd.isna(row.SITE_INDEX):
            fallback += 1
            assigned_au.append(getattr(row, "au", np.nan))
            continue
        chosen = candidates.loc[(candidates["median_si"] - row.SITE_INDEX).abs().idxmin()]
        assigned_au.append(chosen.au_id)
        matched += 1

    young["AU_ASSIGNED"] = pd.to_numeric(pd.Series(assigned_au, index=young.index), errors="coerce")
    young["STRATUM_ASSIGNED"] = young["AU_ASSIGNED"].map(
        lambda value: au_by_id[int(value)].stratum_code if pd.notna(value) and int(value) in au_by_id else None
    )
    young["SI_LEVEL_ASSIGNED"] = young["AU_ASSIGNED"].map(
        lambda value: au_by_id[int(value)].si_level if pd.notna(value) and int(value) in au_by_id else None
    )
    frame.loc[young.index, "au"] = young["AU_ASSIGNED"]
    frame.loc[young.index, "stratum"] = young["STRATUM_ASSIGNED"]
    frame.loc[young.index, "si_level"] = young["SI_LEVEL_ASSIGNED"]
    if "curve1" in frame.columns:
        frame.loc[young.index, "curve1"] = young["AU_ASSIGNED"].map(
            lambda value: au_by_id[int(value)].untreated_curve_id if pd.notna(value) and int(value) in au_by_id else np.nan
        )
    if "curve2" in frame.columns:
        frame.loc[young.index, "curve2"] = young["AU_ASSIGNED"].map(
            lambda value: au_by_id[int(value)].managed_curve_id if pd.notna(value) and int(value) in au_by_id else np.nan
        )

    frame.set_index("FEATURE_ID").to_feather(output_path)
    result = {
        "checkpoint": str(checkpoint_path),
        "out": str(output_path),
        "young_rows": int(young_mask.sum()),
        "matched": matched,
        "fallback": fallback,
        "match_pct": round(100 * matched / int(young_mask.sum()), 2),
        "au_distinct": int(young["AU_ASSIGNED"].nunique()),
    }
    if args.report:
        args.report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
