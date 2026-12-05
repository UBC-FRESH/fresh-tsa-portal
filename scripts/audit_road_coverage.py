#!/usr/bin/env python3
"""Audit retained versus source DRA/FTEN road length for every TSA.

The uniform builder currently keeps only paved public DRA roads and active
Forest Service Road / Road Permit FTEN features.  This script measures how much
source road length that rule retains or excludes, by surface/class/status.

Outputs
-------
``data/supply_chain/portfolio/road_coverage_audit.csv``
``data/supply_chain/portfolio/road_coverage_audit.json``
"""

from __future__ import annotations

import json
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SUPPLY = ROOT / "data/supply_chain/portfolio/tsa_supply.csv"
BOUNDARIES = ROOT / "data/catalog/tsa_boundaries.geojson"
BUNDLES = ROOT / "scenarios/industrial"
OUT = ROOT / "data/supply_chain/portfolio"
PUBLIC_PAVED_CLASSES = {"highway", "arterial", "collector", "local", "service", "yield"}
RESOURCE_DRA_CLASSES = {"resource", "unclassified", "restricted", "recreation"}
INCLUDED_DRA_CLASSES = PUBLIC_PAVED_CLASSES | RESOURCE_DRA_CLASSES
EXCLUDED_SURFACES = {"decommissioned", "boat"}
TRUE_STATUS = {"ACTIVE", "PENDING"}


def _clip(frame: gpd.GeoDataFrame, boundary) -> gpd.GeoDataFrame:
    if frame.empty:
        return frame
    clipped = gpd.clip(frame, boundary)
    return clipped[clipped.geometry.notna() & ~clipped.geometry.is_empty].copy()


def _km(frame: gpd.GeoDataFrame) -> float:
    return float(frame.geometry.length.sum() / 1000.0) if len(frame) else 0.0


def main() -> int:
    supply = pd.read_csv(SUPPLY, dtype={"tsa": str})
    supply["tsa"] = supply["tsa"].str.zfill(2)
    boundaries = gpd.read_file(BOUNDARIES).to_crs(3005)
    rows = []
    for row in supply.itertuples(index=False):
        code = str(row.tsa).zfill(2)
        boundary = boundaries[
            boundaries["tsa_code"].astype(str).str.zfill(2) == code
        ].geometry.union_all()
        source = Path(f"/tmp/tsa{code}_road_source")
        dra = _clip(gpd.read_file(source / "dra_roads.gpkg").to_crs(3005), boundary)
        ften = _clip(gpd.read_file(source / "ften_roads.gpkg").to_crs(3005), boundary)
        dra_total = _km(dra)
        feature_road = dra["FEATURE_TYPE"].fillna("").str.lower().eq("road")
        dra_class = dra["ROAD_CLASS"].fillna("").str.lower()
        surface = dra["ROAD_SURFACE"].fillna("").str.lower()
        class_ok = dra_class.isin(INCLUDED_DRA_CLASSES)
        surface_ok = ~surface.isin(EXCLUDED_SURFACES)
        included_dra = dra[feature_road & class_ok & surface_ok]
        excluded_class = dra[feature_road & ~class_ok]
        excluded_surface = dra[feature_road & class_ok & ~surface_ok]
        ften_status = ften["LIFE_CYCLE_STATUS_CODE"].isin(TRUE_STATUS)
        ften_type = ften["FILE_TYPE_DESCRIPTION"].isin(["Forest Service Road", "Road Permit"])
        included_ften = ften[ften_status & ften_type]
        bundle = BUNDLES / f"tsa-{code}"
        segments_path = bundle / "road_network/segments.csv"
        if segments_path.is_file():
            segments = pd.read_csv(segments_path, low_memory=False)
            existing_km = (
                segments.loc[
                    segments["source_kind"].astype(str).str.startswith("existing"),
                    "length_m",
                ].sum()
                / 1000.0
            )
        else:
            existing_km = 0.0
        rows.append(
            {
                "tsa": code,
                "tsa_name": row.name,
                "dra_total_km": round(dra_total, 1),
                "dra_road_feature_km": round(_km(dra[feature_road]), 1),
                "dra_excluded_class_km": round(_km(excluded_class), 1),
                "dra_excluded_surface_km": round(_km(excluded_surface), 1),
                "dra_nonroad_km": round(_km(dra[~feature_road]), 1),
                "dra_included_km": round(_km(included_dra), 1),
                "ften_total_km": round(_km(ften), 1),
                "ften_active_status_km": round(_km(ften[ften_status]), 1),
                "ften_included_km": round(_km(included_ften), 1),
                "bundle_existing_km": round(existing_km, 1),
                "source_included_km": round(
                    _km(included_dra) + _km(included_ften), 1
                ),
                "retention_pct": round(
                    existing_km / ((_km(included_dra) + _km(included_ften)) or 1.0) * 100.0,
                    1,
                ),
            }
        )
        print(json.dumps(rows[-1]))
    frame = pd.DataFrame(rows)
    frame.to_csv(OUT / "road_coverage_audit.csv", index=False)
    payload = {
        "schema": "fresh.supply_chain.road_coverage_audit.v1",
        "tsas": int(len(frame)),
        "total_dra_km": round(float(frame["dra_total_km"].sum()), 1),
        "included_dra_km": round(float(frame["dra_included_km"].sum()), 1),
        "total_ften_km": round(float(frame["ften_total_km"].sum()), 1),
        "included_ften_km": round(float(frame["ften_included_km"].sum()), 1),
        "bundle_existing_km": round(float(frame["bundle_existing_km"].sum()), 1),
        "rule": (
            "DRA FEATURE_TYPE=road and ROAD_CLASS in highway/arterial/collector/"
            "local/service/yield/resource/unclassified/restricted/recreation, "
            "excluding decommissioned/boat surfaces; FTEN LIFE_CYCLE_STATUS_CODE "
            "in ACTIVE/PENDING and FILE_TYPE_DESCRIPTION in Forest Service "
            "Road/Road Permit."
        ),
    }
    (OUT / "road_coverage_audit.json").write_text(json.dumps(payload, indent=2) + "\n")
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
