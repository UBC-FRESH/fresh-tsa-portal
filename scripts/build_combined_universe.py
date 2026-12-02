#!/usr/bin/env python3
"""Combine the official block-level model universe with the corrected young cohort.

The polygon checkpoint used by the first rebuild does not carry the continuous
FAIB retention that the original model universe has. Exporting from it collapses
partial retention. This script starts from the official model universe (one row
per block, with geometry, THLB_FACT and RETENTION), takes the age 1-29 rows from
the corrected young checkpoint, and appends them with their own THLB retention.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely


def _geoms(frame: pd.DataFrame) -> np.ndarray:
    values = frame["geometry"].to_numpy()
    if len(values) and isinstance(values[0], (bytes, bytearray, memoryview)):
        return shapely.from_wkb(values)
    return np.asarray(values, dtype=object)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--universe", type=Path, required=True)
    parser.add_argument("--young-checkpoint", type=Path, required=True)
    parser.add_argument("--au-table", type=Path, required=True)
    parser.add_argument(
        "--age-source",
        type=Path,
        default=None,
        help="Existing compiled blocks.parquet used to fill base F_AGE by BLOCK/block_id.",
    )
    parser.add_argument(
        "--age-vri",
        type=Path,
        default=None,
        help="VRI checkpoint with FEATURE_ID/PROJ_AGE_1 joined via SOURCE_FEATURE_ID.",
    )
    parser.add_argument("--tsa-code", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    base = gpd.read_file(args.universe)
    if "FEATURE_ID" not in base.columns:
        base["FEATURE_ID"] = base["BLOCK"]
    if "au" not in base.columns:
        base["au"] = base["au_id"]
    base["tsa_code"] = args.tsa_code
    for column, default in (
        ("IFM", "managed"),
        ("ORIGIN", "natural"),
        ("SILV_STATE", "baseline"),
    ):
        if column not in base.columns:
            base[column] = default
        else:
            base[column] = base[column].fillna(default)
    if "F_AGE" not in base.columns:
        base["F_AGE"] = np.nan
    if "PROJ_AGE_1" not in base.columns:
        base["PROJ_AGE_1"] = np.nan
    base_age = pd.to_numeric(base["F_AGE"], errors="coerce")
    base_proj_age = pd.to_numeric(base["PROJ_AGE_1"], errors="coerce")
    if (
        args.age_vri is not None
        and args.age_vri.is_file()
        and "SOURCE_FEATURE_ID" in base.columns
    ):
        vri = pd.read_feather(args.age_vri)
        vri["FEATURE_ID"] = pd.to_numeric(vri["FEATURE_ID"], errors="coerce").astype(
            "Int64"
        )
        vri_age = (
            vri.dropna(subset=["FEATURE_ID"])
            .drop_duplicates("FEATURE_ID")
            .set_index("FEATURE_ID")["PROJ_AGE_1"]
        )
        source_id = pd.to_numeric(
            base["SOURCE_FEATURE_ID"], errors="coerce"
        ).astype("Int64")
        mapped_vri = source_id.map(vri_age)
        base_age = base_age.fillna(mapped_vri)
        base_proj_age = base_proj_age.fillna(mapped_vri)
    if args.age_source is not None and args.age_source.is_file():
        source = pd.read_parquet(args.age_source)
        age = source.groupby("block_id")["offset"].agg(
            lambda values: values.mode().iloc[0] if len(values.mode()) else np.nan
        )
        mapped = pd.to_numeric(base["BLOCK"], errors="coerce").map(age)
        base_age = base_age.fillna(mapped)
        base_proj_age = base_proj_age.fillna(mapped)
    base["F_AGE"] = base_age.fillna(0)
    base["PROJ_AGE_1"] = base_proj_age.fillna(0)

    young = pd.read_feather(args.young_checkpoint)
    if "FEATURE_ID" not in young.columns:
        young = young.reset_index()
    age = pd.to_numeric(young["PROJ_AGE_1"], errors="coerce")
    young = young.loc[age.between(1, 29)].copy()
    if young.empty:
        if args.out.suffix.lower() == ".feather":
            base.to_feather(args.out)
        else:
            base.to_file(args.out, layer=args.out.stem, driver="GPKG")
        print("no young rows")
        return 0

    au = pd.read_csv(args.au_table)
    au_by_id = {int(row.au_id): row for row in au.itertuples(index=False)}
    geoms = _geoms(young)
    young = gpd.GeoDataFrame(young, geometry=geoms, crs=base.crs)

    start = int(pd.to_numeric(base["BLOCK"], errors="coerce").max()) + 1
    rows = []
    for index, (_, row) in enumerate(young.iterrows()):
        au_id = int(row["au"])
        au_row = au_by_id[au_id]
        area = float(row.get("POLYGON_AREA") or 0.0)
        if not np.isfinite(area) or area <= 0:
            area = float(row.geometry.area) / 10_000.0
        fraction = float(row.get("thlb_raw") or 0.0) / 100.0
        fraction = min(max(fraction, 0.0), 1.0)
        opening = str(row.get("OPENING_IND") or "").upper()
        harvested = opening == "Y"
        rows.append(
            {
                "BLOCK": start + index,
                "FEATURE_ID": start + index,
                "BEC_ZONE_CODE": row.get("BEC_ZONE_CODE"),
                "SPECIES_CD_1": row.get("SPECIES_CD_1"),
                "SITE_INDEX": row.get("SITE_INDEX"),
                "PROJ_AGE_1": row.get("PROJ_AGE_1"),
                "stratum": au_row.stratum_code,
                "stratum_matched": au_row.stratum_code,
                "si_level": au_row.si_level,
                "au_id": au_id,
                "au": au_id,
                "untreated_curve_id": au_row.untreated_curve_id,
                "treated_curve_id": au_row.treated_curve_id,
                "unmanaged_curve_id": au_row.unmanaged_curve_id,
                "managed_curve_id": au_row.managed_curve_id,
                "AREA_HA": area,
                "THLB_HA": area * fraction,
                "NTHLB_HA": area * (1.0 - fraction),
                "THLB_FACT": fraction,
                "RETENTION": 1.0 - fraction,
                "IFM": "managed",
                "ORIGIN": "planted" if harvested else "natural",
                "SILV_STATE": "cc_pl" if harvested else "baseline",
                "F_AGE": row.get("PROJ_AGE_1"),
                "tsa_code": args.tsa_code,
                "geometry": row.geometry,
            }
        )
    extra = gpd.GeoDataFrame(rows, geometry="geometry", crs=base.crs)
    combined = pd.concat([base, extra], ignore_index=True)
    combined = gpd.GeoDataFrame(combined, geometry="geometry", crs=base.crs)
    before = len(combined)
    combined["geometry"] = shapely.make_valid(combined.geometry.to_numpy())
    valid = combined.geometry.notna() & ~combined.geometry.is_empty
    combined = combined.loc[valid].copy()
    bounds = combined.geometry.bounds
    combined = combined.loc[bounds.notna().all(axis=1)].copy()
    dropped = before - len(combined)
    if dropped:
        print(f"dropped {dropped:,} rows with empty/NaN geometry")
    combined["AU"] = combined["au"]
    combined["TSA"] = combined["tsa_code"]
    if args.out.suffix.lower() == ".feather":
        combined.to_feather(args.out)
    else:
        combined.to_file(args.out, layer=args.out.stem, driver="GPKG")
    print(
        f"base {len(base):,} + young {len(extra):,} = {len(combined):,} rows; "
        f"young {float(extra.AREA_HA.sum()):,.0f} ha gross, "
        f"{float(extra.THLB_HA.sum()):,.0f} ha THLB"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
