#!/usr/bin/env python3
"""Add the VRI age 1-29 THLB stands that the legacy checkpoint filter dropped.

The legacy FEMIC checkpoint2 filter keeps only ``PROJ_AGE_1 >= 30`` (and also
requires basal area >= 5 and live volume >= 1). That removes the young existing
managed cohort that the Golden TSR models on the 500-series curves. This script
reads the full 2025 VRI, keeps the productive conifer stands aged 1-29 inside the
official FAIB THLB, assigns them to the seven TSA 07 existing-managed AUs by
leading species, and appends them to the prepared checkpoint.

The young cohort carries no site-index level of its own, so every stand it adds
is given the middle level, and a missing ecozone is filled with 14. Both are
imputations, so both are counted in the summary the script writes.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import pyogrio
import shapely

# TSA 07 existing-managed AU assignment by leading species and BEC.
EM_AU = {
    "SX": 715006,
    "SW": 715006,
    "SE": 715005,
    "BL": 715005,
    "PL": 715005,
    "FDI": 715002,
    "FD": 715002,
    "PLI": 715007,
    "CW": 715003,
    "PW": 715003,
    "HW": 715004,
}
EM_STRATUM = {
    715001: "EM_FD_DRY",
    715002: "EM_FD_WET",
    715003: "EM_CW",
    715004: "EM_HW",
    715005: "EM_BS",
    715006: "EM_SX",
    715007: "EM_PLI",
}
VRI_COLUMNS = [
    "FEATURE_ID",
    "POLYGON_ID",
    "OPENING_IND",
    "OPENING_NUMBER",
    "HARVEST_DATE",
    "BCLCS_LEVEL_2",
    "NON_PRODUCTIVE_CD",
    "FOR_MGMT_LAND_BASE_IND",
    "POLYGON_AREA",
    "PROJ_AGE_1",
    "SPECIES_CD_1",
    "BEC_ZONE_CODE",
    "BEC_SUBZONE",
    "CFS_ECOZONE",
    "SITE_INDEX",
    "EST_SITE_INDEX",
    "BASAL_AREA",
    "LIVE_STAND_VOLUME_125",
]


def _checkpoint_bounds(frame: pd.DataFrame) -> tuple[float, float, float, float]:
    geoms = shapely.from_wkb(frame["geometry"].to_numpy())
    bounds = shapely.total_bounds(geoms)
    return tuple(float(v) for v in bounds)


def _thlb_fraction(vri: gpd.GeoDataFrame, thlb: gpd.GeoDataFrame) -> np.ndarray:
    thlb_geoms = thlb.geometry.to_numpy()
    tree = shapely.STRtree(thlb_geoms)
    out = np.zeros(len(vri), dtype=float)
    for index, geom in enumerate(vri.geometry.to_numpy()):
        area = geom.area
        if area <= 0:
            continue
        overlap = 0.0
        for candidate in tree.query(geom):
            overlap += geom.intersection(thlb_geoms[candidate]).area
        out[index] = min(max(overlap / area, 0.0), 1.0)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instance-root", type=Path, required=True)
    parser.add_argument("--checkpoint", default="data/vri_vclr1p_checkpoint7.feather")
    parser.add_argument("--vri", default="data/external/bc/vri/2025/VEG_COMP_LYR_R1_POLY_2025.gpkg")
    parser.add_argument(
        "--thlb",
        required=True,
        help="the FAIB THLB layer for the TSA, relative to the working directory "
        "like the overlay's --thlb",
    )
    parser.add_argument("--thlb-layer", default="tsa07_thlb")
    parser.add_argument("--out", default="data/vri_vclr1p_checkpoint7_em_young.feather")
    args = parser.parse_args()

    root = args.instance_root.resolve()
    checkpoint = pd.read_feather(root / args.checkpoint)
    if "FEATURE_ID" not in checkpoint.columns:
        checkpoint = checkpoint.reset_index()
    existing_ids = set(pd.to_numeric(checkpoint["FEATURE_ID"], errors="coerce").dropna().astype(int))
    bounds = _checkpoint_bounds(checkpoint)

    print(f"reading VRI within {bounds} ...")
    vri = pyogrio.read_dataframe(root / args.vri, bbox=bounds, columns=VRI_COLUMNS)
    vri = vri.to_crs(3005) if vri.crs and vri.crs.to_epsg() != 3005 else vri
    age = pd.to_numeric(vri["PROJ_AGE_1"], errors="coerce")
    productive = (
        (vri["BCLCS_LEVEL_2"] == "T")
        & vri["NON_PRODUCTIVE_CD"].isna()
        & (vri["FOR_MGMT_LAND_BASE_IND"] == "Y")
        & ~vri["BEC_ZONE_CODE"].astype(str).str.upper().isin(["BAFA", "IMA"])
    )
    young = vri.loc[productive & (age >= 1) & (age <= 29)].copy()
    young = young.loc[~young["FEATURE_ID"].astype(int).isin(existing_ids)].copy()
    print(f"candidate VRI age 1-29 polygons: {len(young):,} ({young.POLYGON_AREA.sum():,.0f} ha gross)")

    thlb = gpd.read_file(args.thlb, layer=args.thlb_layer)
    thlb = thlb[pd.to_numeric(thlb["thlb_area_ha"], errors="coerce").fillna(0) > 0].copy()
    young["THLB_FRAC"] = _thlb_fraction(young, thlb)
    young = young.loc[young["THLB_FRAC"] > 0.01].copy()

    species = young["SPECIES_CD_1"].astype(str).str.upper()
    young["AU"] = [EM_AU.get(value) for value in species]
    young = young.loc[young["AU"].notna()].copy()
    young["AU"] = young["AU"].astype(int)

    print(f"young THLB polygons added: {len(young):,}")
    print(f"young THLB area added:     {(young.POLYGON_AREA * young.THLB_FRAC).sum():,.1f} ha")
    print("area by AU:")
    print(
        young.assign(ha=young.POLYGON_AREA * young.THLB_FRAC)
        .groupby("AU")
        .ha.sum()
        .round(1)
        .to_string()
    )
    print("area by age:")
    bins = pd.cut(young["PROJ_AGE_1"], [0, 5, 10, 15, 20, 25, 30], labels=["1-5", "6-10", "11-15", "16-20", "21-25", "26-29"])
    print(
        young.assign(ha=young.POLYGON_AREA * young.THLB_FRAC)
        .groupby(bins, observed=True)
        .ha.sum()
        .round(0)
        .to_string()
    )

    rows = pd.DataFrame(index=range(len(young)))
    for column in checkpoint.columns:
        if column == "geometry":
            rows[column] = [shapely.to_wkb(geom) for geom in young.geometry.to_numpy()]
        elif column in young.columns:
            rows[column] = young[column].to_numpy()
        else:
            rows[column] = np.nan
    rows["FEATURE_ID"] = young["FEATURE_ID"].astype(int).to_numpy()
    rows["tsa_code"] = "07"
    rows["au"] = young["AU"].astype(int).to_numpy()
    rows["PROJ_AGE_1"] = pd.to_numeric(young["PROJ_AGE_1"], errors="coerce").to_numpy()
    rows["thlb_raw"] = (young["THLB_FRAC"] * 100.0).to_numpy()
    rows["POLYGON_AREA"] = pd.to_numeric(young["POLYGON_AREA"], errors="coerce").to_numpy()
    # The Patchworks exporter prefers FEATURE_AREA_SQM over POLYGON_AREA; without
    # this the young rows fall back to hectares * 0.0001 and are dropped as slivers.
    rows["FEATURE_AREA_SQM"] = young.geometry.area.to_numpy()
    rows["Shape_Area"] = young.geometry.area.to_numpy()
    rows["SPECIES_CD_1"] = young["SPECIES_CD_1"].to_numpy()
    rows["BEC_ZONE_CODE"] = young["BEC_ZONE_CODE"].to_numpy()
    rows["CFS_ECOZONE"] = pd.to_numeric(young["CFS_ECOZONE"], errors="coerce").fillna(14).astype("int16").to_numpy()
    rows["OPENING_IND"] = young["OPENING_IND"].to_numpy()
    rows["HARVEST_DATE"] = pd.to_datetime(young["HARVEST_DATE"], errors="coerce", utc=True).to_numpy()
    rows["stratum"] = young["AU"].map(EM_STRATUM).to_numpy()
    rows["si_level"] = "M"

    combined = pd.concat([checkpoint, rows], ignore_index=True)
    combined = combined.set_index("FEATURE_ID")
    combined.index.name = "FEATURE_ID"
    out = root / args.out
    combined.to_feather(out)

    empty_columns = [column for column in checkpoint.columns if rows[column].isna().all()]
    summary = {
        "stands_added": int(len(rows)),
        "thlb_area_added_ha": round(float((young.POLYGON_AREA * young.THLB_FRAC).sum()), 3),
        "imputed_si_level": {
            "value": "M",
            "features": int(len(rows)),
            "reason": "the young cohort carries no site-index level of its own",
        },
        "filled_eco_zone": {
            "value": 14,
            "features": int((young["CFS_ECOZONE"].isna()).sum()),
        },
        "columns_left_empty": empty_columns,
        "au_assignment": "leading species only; the BEC zone is not used",
        "output": str(out),
    }
    out.with_suffix(".summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))
    print(f"wrote {out} ({len(combined):,} stands)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
