#!/usr/bin/env python3
"""Add the VRI age 1-29 stands the legacy checkpoint filter dropped.

The checkpoint keeps only stands aged 30 and older, because the FEMIC
strata, the analysis units and the yield curves are calibrated on the mature
resource. That filter is deliberate: young stands would add noise to the
stratum and curve bootstrap. It says nothing about the land base, which does
carry the recently harvested and regenerating stands.

This script puts them back. It reads the full 2025 VRI, keeps the productive
treed stands aged 1-29 inside the FAIB THLB, gives each stand the analysis unit
its BEC zone and leading species match in the bundle's AU table, at the middle
site-index level because the young cohort carries no site index of its own, and
appends them to the prepared checkpoint. The stratum matching uses the mapping
the checkpoint itself carries (``stratum`` to ``stratum_matched``), so a young
stand lands in the same analysis unit a mature stand of its species would.

Every imputation and every stand the mapping could not place is counted in the
summary the script writes.

Usage:
    python scripts/reconstruct_young_thlb.py --instance-root full-builds/tsa-11 \\
        --thlb spatial-thlb/tsa11/tsa11_thlb.gdb --thlb-layer tsa11_thlb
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
    """Return the share of each VRI polygon that lies inside the FAIB THLB layer."""

    # the VRI carries polygons whose rings cross; an intersection on one raises
    # TopologyException, so each polygon is made valid before it is cut
    thlb_geoms = shapely.make_valid(thlb.geometry.to_numpy())
    tree = shapely.STRtree(thlb_geoms)
    out = np.zeros(len(vri), dtype=float)
    geometry = shapely.make_valid(vri.geometry.to_numpy())
    for index, geom in enumerate(geometry):
        candidates = tree.query(geom, predicate="intersects")
        if len(candidates) == 0:
            continue
        area = geom.area
        if area <= 0:
            continue
        overlap = 0.0
        for candidate in candidates:
            try:
                overlap += geom.intersection(thlb_geoms[candidate]).area
            except shapely.errors.GEOSException:
                overlap += geom.buffer(0).intersection(thlb_geoms[candidate].buffer(0)).area
        out[index] = min(max(overlap / area, 0.0), 1.0)
    return out


def assign_analysis_units(
    young: pd.DataFrame,
    checkpoint: pd.DataFrame,
    au_table: pd.DataFrame,
    si_level: str = "M",
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Give each young stand the analysis unit of its BEC zone and leading species.

    The stratum key is the BEC zone and the leading species, the same key the
    checkpoint carries. The checkpoint's own mapping from ``stratum`` to
    ``stratum_matched`` resolves a species into the species combo the AU table
    was built on; the analysis unit is then the AU of that combo at ``si_level``.
    """

    mapping = (
        checkpoint.loc[checkpoint["stratum"].notna() & checkpoint["stratum_matched"].notna(),
                       ["stratum", "stratum_matched"]]
        .drop_duplicates()
        .set_index("stratum")["stratum_matched"]
        .to_dict()
    )
    lookup = au_table.set_index(["stratum_code", "si_level"])["au_id"].to_dict()
    zone_species = (
        young["BEC_ZONE_CODE"].astype(str).str.upper()
        + "_"
        + young["SPECIES_CD_1"].astype(str).str.upper()
    )
    matched = zone_species.map(mapping)
    # a species the checkpoint never matched can still be a combo of the same
    # BEC zone when the combo is the species itself
    unmatched = matched.isna()
    matched.loc[unmatched] = zone_species.loc[unmatched].where(
        zone_species.loc[unmatched].isin(set(au_table["stratum_code"]))
    )
    au = [lookup.get((stratum, si_level)) if pd.notna(stratum) else None for stratum in matched]
    young = young.copy()
    young["stratum_matched"] = matched.to_numpy()
    young["AU"] = au
    counts = {
        "stratum_unmatched": int(matched.isna().sum()),
        "au_missing": int(pd.isna(au).sum()),
    }
    return young, counts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instance-root", type=Path, required=True)
    parser.add_argument("--checkpoint", default="data/vri_vclr1p_checkpoint7.feather")
    parser.add_argument(
        "--vri", default="data/external/bc/vri/2025/VEG_COMP_LYR_R1_POLY_2025.gpkg"
    )
    parser.add_argument(
        "--thlb",
        required=True,
        help="the FAIB THLB layer for the TSA, relative to the working directory "
        "like the overlay's --thlb",
    )
    parser.add_argument("--thlb-layer", default=None)
    parser.add_argument("--bundle", default="data/model_input_bundle")
    parser.add_argument("--si-level", default="M")
    parser.add_argument("--out", default="data/vri_vclr1p_checkpoint7_young.feather")
    args = parser.parse_args(argv)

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

    thlb = gpd.read_file(args.thlb, layer=args.thlb_layer) if args.thlb_layer else gpd.read_file(args.thlb)
    thlb = thlb[pd.to_numeric(thlb["thlb_area_ha"], errors="coerce").fillna(0) > 0].copy()
    young["THLB_FRAC"] = _thlb_fraction(young, thlb)
    young = young.loc[young["THLB_FRAC"] > 0.01].copy()

    au_table = pd.read_csv(root / args.bundle / "au_table.csv")
    young, counts = assign_analysis_units(young, checkpoint, au_table, args.si_level)
    placed = young.loc[young["AU"].notna()].copy()
    placed["AU"] = placed["AU"].astype(int)

    print(f"young THLB polygons added: {len(placed):,}")
    print(f"young THLB area added:     {(placed.POLYGON_AREA * placed.THLB_FRAC).sum():,.1f} ha")
    print(f"stratum unmatched: {counts['stratum_unmatched']:,} | AU missing: {counts['au_missing']:,}")

    rows = pd.DataFrame(index=range(len(placed)))
    for column in checkpoint.columns:
        if column == "geometry":
            rows[column] = [shapely.to_wkb(geom) for geom in placed.geometry.to_numpy()]
        elif column in placed.columns:
            rows[column] = placed[column].to_numpy()
        else:
            rows[column] = np.nan
    rows["FEATURE_ID"] = placed["FEATURE_ID"].astype(int).to_numpy()
    rows["tsa_code"] = str(checkpoint["tsa_code"].iloc[0])
    rows["au"] = placed["AU"].to_numpy()
    rows["PROJ_AGE_1"] = pd.to_numeric(placed["PROJ_AGE_1"], errors="coerce").to_numpy()
    rows["thlb_raw"] = (placed["THLB_FRAC"] * 100.0).to_numpy()
    rows["POLYGON_AREA"] = pd.to_numeric(placed["POLYGON_AREA"], errors="coerce").to_numpy()
    # the Patchworks exporter prefers FEATURE_AREA_SQM over POLYGON_AREA; without
    # this the young rows fall back to hectares * 0.0001 and are dropped as slivers
    rows["FEATURE_AREA_SQM"] = placed.geometry.area.to_numpy()
    rows["Shape_Area"] = placed.geometry.area.to_numpy()
    rows["SPECIES_CD_1"] = placed["SPECIES_CD_1"].to_numpy()
    rows["BEC_ZONE_CODE"] = placed["BEC_ZONE_CODE"].to_numpy()
    ecozone = pd.to_numeric(placed["CFS_ECOZONE"], errors="coerce")
    rows["CFS_ECOZONE"] = ecozone.fillna(14).astype("int16").to_numpy()
    rows["OPENING_IND"] = placed["OPENING_IND"].to_numpy()
    rows["HARVEST_DATE"] = pd.to_datetime(placed["HARVEST_DATE"], errors="coerce", utc=True).to_numpy()
    rows["stratum"] = placed["stratum_matched"].to_numpy()
    rows["stratum_matched"] = placed["stratum_matched"].to_numpy()
    rows["si_level"] = args.si_level

    combined = pd.concat([checkpoint, rows], ignore_index=True)
    combined = combined.set_index("FEATURE_ID")
    combined.index.name = "FEATURE_ID"
    out = root / args.out
    combined.to_feather(out)

    empty_columns = [column for column in checkpoint.columns if rows[column].isna().all()]
    summary = {
        "stands_added": int(len(placed)),
        "thlb_area_added_ha": round(float((placed.POLYGON_AREA * placed.THLB_FRAC).sum()), 3),
        "imputed_si_level": {
            "value": args.si_level,
            "features": int(len(placed)),
            "reason": "the young cohort carries no site-index level of its own",
        },
        "filled_eco_zone": {
            "value": 14,
            "features": int(ecozone.isna().sum()),
        },
        "unplaced": counts,
        "au_assignment": "BEC zone and leading species through the checkpoint stratum map, at the imputed site-index level",
        "columns_left_empty": empty_columns,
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
