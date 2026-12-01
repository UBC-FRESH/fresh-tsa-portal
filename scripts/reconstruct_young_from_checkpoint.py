#!/usr/bin/env python3
"""Restore the age 1-29 cohort from a pre-filter checkpoint.

The legacy checkpoint2 filter drops ``PROJ_AGE_1 < 30``. Checkpoint1 retains
the full VRI. This script selects the productive young stands, assigns each one
the AU/stratum/si_level of the nearest prepared checkpoint stand, and appends
them to the prepared checkpoint.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import shapely

CONIFER = {
    "BL", "CW", "FD", "FDC", "FDI", "HM", "HW", "HWC", "HWI", "L", "LW",
    "PA", "PL", "PLC", "PLI", "PW", "PY", "S", "SB", "SE", "SN", "SS", "SW",
    "SX", "SXE", "SXL", "SXW", "YC",
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full-checkpoint", type=Path, required=True)
    parser.add_argument("--prepared-checkpoint", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    full = pd.read_feather(args.full_checkpoint)
    prepared = pd.read_feather(args.prepared_checkpoint)
    age = pd.to_numeric(full["PROJ_AGE_1"], errors="coerce")
    species = full["SPECIES_CD_1"].astype(str).str.upper()
    mask = (
        (age >= 1)
        & (age <= 29)
        & (full["BCLCS_LEVEL_2"] == "T")
        & full["NON_PRODUCTIVE_CD"].isna()
        & (full["FOR_MGMT_LAND_BASE_IND"] == "Y")
        & species.isin(CONIFER)
    )
    young = full.loc[mask].copy()
    print(f"young candidates: {len(young):,} ({young.POLYGON_AREA.sum():,.0f} ha)")

    prepared_geoms = shapely.from_wkb(prepared["geometry"].to_numpy())
    tree = shapely.STRtree(prepared_geoms)
    young_geoms = shapely.from_wkb(young["geometry"].to_numpy())
    nearest = tree.nearest(young_geoms)
    young["au"] = prepared["au"].to_numpy()[nearest]
    young["stratum"] = prepared["stratum"].to_numpy()[nearest]
    young["si_level"] = prepared["si_level"].to_numpy()[nearest]
    young["thlb_raw"] = 100.0
    young["FEATURE_AREA_SQM"] = shapely.area(young_geoms)
    young["POLYGON_AREA"] = young["FEATURE_AREA_SQM"] / 10_000.0

    rows = pd.DataFrame(index=range(len(young)))
    for column in prepared.columns:
        if column == "geometry":
            rows[column] = [shapely.to_wkb(geom) for geom in young_geoms]
        elif column in young.columns:
            rows[column] = young[column].to_numpy()
        else:
            rows[column] = np.nan
    for column in ("FEATURE_ID", "au", "stratum", "si_level", "thlb_raw", "FEATURE_AREA_SQM", "POLYGON_AREA"):
        if column in young.columns:
            rows[column] = young[column].to_numpy()
    if "tsa_code" in prepared.columns:
        rows["tsa_code"] = prepared["tsa_code"].mode().iloc[0]

    combined = pd.concat([prepared.reset_index(), rows], ignore_index=True)
    if "FEATURE_ID" in combined.columns:
        combined = combined.drop_duplicates("FEATURE_ID", keep="first")
        combined = combined.set_index("FEATURE_ID")
        combined.index.name = "FEATURE_ID"
    args.out.parent.mkdir(parents=True, exist_ok=True)
    combined.to_feather(args.out)
    print(f"wrote {args.out} rows={len(combined):,} added={len(rows):,}")
    print("added by AU:")
    print(rows.groupby("au").size().sort_values(ascending=False).head(12).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
