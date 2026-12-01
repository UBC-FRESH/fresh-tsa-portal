#!/usr/bin/env python3
"""Restore the VRI age 1-29 THLB cohort into an AU-assigned checkpoint.

The legacy checkpoint filter keeps only PROJ_AGE_1 >= 30, dropping recent
harvests. Recent harvests are legally planted and belong in the managed
existing cohort. This script adds those stands and assigns each to the nearest
AU-assigned checkpoint7 stand's AU/stratum/SI level, preserving the build's own
spatial AU pattern.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely

VRI_COLUMNS = [
    "FEATURE_ID", "POLYGON_ID", "OPENING_IND", "OPENING_NUMBER", "HARVEST_DATE",
    "BCLCS_LEVEL_2", "NON_PRODUCTIVE_CD", "FOR_MGMT_LAND_BASE_IND", "POLYGON_AREA",
    "PROJ_AGE_1", "SPECIES_CD_1", "BEC_ZONE_CODE", "BEC_SUBZONE", "CFS_ECOZONE",
    "SITE_INDEX", "EST_SITE_INDEX", "BASAL_AREA", "LIVE_STAND_VOLUME_125",
]


def _geoms(frame: pd.DataFrame) -> np.ndarray:
    column = frame["geometry"].to_numpy()
    if len(column) and isinstance(column[0], (bytes, bytearray, memoryview)):
        return shapely.from_wkb(column)
    return np.asarray(column, dtype=object)


def _thlb_fraction(vri: gpd.GeoDataFrame, thlb: gpd.GeoDataFrame) -> np.ndarray:
    thlb_geoms = thlb.geometry.to_numpy()
    tree = shapely.STRtree(thlb_geoms)
    out = np.zeros(len(vri), dtype=float)
    for index, geom in enumerate(vri.geometry.to_numpy()):
        if geom.area <= 0:
            continue
        geom = shapely.make_valid(geom)
        overlap = 0.0
        for candidate in tree.query(geom):
            other = shapely.make_valid(thlb_geoms[candidate])
            overlap += geom.intersection(other).area
        out[index] = min(max(overlap / geom.area, 0.0), 1.0)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instance-root", type=Path, required=True)
    parser.add_argument("--checkpoint1", default="data/vri_vclr1p_checkpoint1.feather")
    parser.add_argument("--checkpoint7", default="data/vri_vclr1p_checkpoint7.feather")
    parser.add_argument("--thlb", type=Path, required=True)
    parser.add_argument("--thlb-layer", required=True)
    parser.add_argument("--tsa-code", required=True)
    parser.add_argument("--out", default="data/vri_vclr1p_checkpoint7_young.feather")
    args = parser.parse_args()

    root = args.instance_root.resolve()
    raw = pd.read_feather(root / args.checkpoint1)
    base = pd.read_feather(root / args.checkpoint7)
    if "FEATURE_ID" not in raw.columns:
        raw = raw.reset_index()
    if "FEATURE_ID" not in base.columns:
        base = base.reset_index()
    if "au" not in base.columns:
        raise SystemExit("checkpoint7 must carry an au column")
    existing = set(pd.to_numeric(base["FEATURE_ID"], errors="coerce").dropna().astype(int))

    age = pd.to_numeric(raw["PROJ_AGE_1"], errors="coerce")
    productive = (
        (raw["BCLCS_LEVEL_2"] == "T")
        & raw["NON_PRODUCTIVE_CD"].isna()
        & (raw["FOR_MGMT_LAND_BASE_IND"] == "Y")
        & ~raw["BEC_ZONE_CODE"].astype(str).str.upper().isin(["BAFA", "IMA"])
    )
    young = raw.loc[productive & (age >= 1) & (age <= 29)].copy()
    young = young.loc[
        ~pd.to_numeric(young["FEATURE_ID"], errors="coerce").dropna().astype(int).isin(existing)
    ].copy()
    if young.empty:
        base.to_feather(root / args.out)
        print("no young stands to add")
        return 0

    thlb = gpd.read_file(args.thlb, layer=args.thlb_layer)
    thlb = thlb[pd.to_numeric(thlb["thlb_area_ha"], errors="coerce").fillna(0) > 0].copy()
    young_gdf = gpd.GeoDataFrame(
        young, geometry=_geoms(young), crs=base.crs if hasattr(base, "crs") else None
    )
    if young_gdf.crs is None:
        young_gdf = young_gdf.set_crs(3005)
    young_gdf["THLB_FRAC"] = _thlb_fraction(young_gdf, thlb)
    young_gdf = young_gdf.loc[young_gdf["THLB_FRAC"] > 0.01].copy()
    if young_gdf.empty:
        base.to_feather(root / args.out)
        print("no young THLB stands to add")
        return 0

    base_geoms = _geoms(base)
    tree = shapely.STRtree(base_geoms)
    input_index, tree_index = tree.query_nearest(young_gdf.geometry.to_numpy())
    nearest = np.full(len(young_gdf), -1, dtype=int)
    for source, target in zip(input_index, tree_index, strict=True):
        if nearest[source] < 0:
            nearest[source] = target

    rows = pd.DataFrame(index=range(len(young_gdf)))
    for column in base.columns:
        if column == "geometry":
            rows[column] = [shapely.to_wkb(geom) for geom in young_gdf.geometry.to_numpy()]
        elif column in young_gdf.columns:
            rows[column] = young_gdf[column].to_numpy()
        elif column in {"au", "stratum", "si_level"}:
            rows[column] = base[column].to_numpy()[nearest]
        else:
            rows[column] = np.nan
    rows["FEATURE_ID"] = young_gdf["FEATURE_ID"].astype(int).to_numpy()
    rows["tsa_code"] = args.tsa_code
    rows["au"] = base["au"].to_numpy()[nearest]
    rows["stratum"] = base["stratum"].to_numpy()[nearest]
    rows["si_level"] = base["si_level"].to_numpy()[nearest]
    rows["thlb_raw"] = (young_gdf["THLB_FRAC"] * 100.0).to_numpy()
    rows["POLYGON_AREA"] = pd.to_numeric(young_gdf["POLYGON_AREA"], errors="coerce").to_numpy()
    rows["FEATURE_AREA_SQM"] = young_gdf.geometry.area.to_numpy()
    rows["Shape_Area"] = young_gdf.geometry.area.to_numpy()
    combined = pd.concat([base, rows], ignore_index=True)
    combined = combined.set_index("FEATURE_ID")
    combined.index.name = "FEATURE_ID"
    combined.to_feather(root / args.out)
    print(
        f"added {len(rows):,} young stands, "
        f"{float(rows['POLYGON_AREA'].sum()):,.0f} ha gross, "
        f"{float((rows['thlb_raw'] / 100 * rows['POLYGON_AREA']).sum()):,.0f} ha THLB"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
