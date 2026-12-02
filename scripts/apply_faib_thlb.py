#!/usr/bin/env python3
"""Apply a FAIB TSA THLB layer to FEMIC VRI fragments.

This is the official-layer counterpart to ``apply_thlb_fast.py``. It clips the
VRI stand universe to the FAIB AFLB footprint, then splits each stand into
managed/THLB and unmanaged/NTHLB area using the layer's ``thlb_area_ha`` and
``aflb_ha`` fields. Totals are calibrated to the published AFLB/THLB targets.

The output carries one managed row and one unmanaged row per stand. Because
``ws4 build`` applies ``RETENTION`` to every fragment, the managed row is
written with ``RETENTION = 0`` and the unmanaged row with ``RETENTION = 1``.
Writing the stand-level NTHLB share on both rows would apply retention twice
and move that share of the THLB into NTHLB.

The output is a tabular Parquet fragment inventory that ``ws4 build`` consumes
directly. No shapefile rewrite is required.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.features import rasterize
from rasterio.transform import from_origin

MIN_AREA_HA = 0.001


def _clean_geometry(frame: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Drop empty/NaN geometries that make grid bounds non-finite."""
    valid = frame.geometry.notna() & ~frame.geometry.is_empty
    frame = frame.loc[valid].copy()
    bounds = frame.geometry.bounds
    return frame.loc[bounds.notna().all(axis=1)].copy()


def _grid(fragments: gpd.GeoDataFrame, layer: gpd.GeoDataFrame, resolution: float):
    bounds = np.array([fragments.total_bounds, layer.total_bounds])
    minx = float(bounds[:, 0].min())
    miny = float(bounds[:, 1].min())
    maxx = float(bounds[:, 2].max())
    maxy = float(bounds[:, 3].max())
    width = max(1, int(np.ceil((maxx - minx) / resolution)))
    height = max(1, int(np.ceil((maxy - miny) / resolution)))
    minx = np.floor(minx / resolution) * resolution
    miny = np.floor(miny / resolution) * resolution
    return from_origin(minx, miny + height * resolution, resolution, resolution), height, width


def _fractions(
    fragments: gpd.GeoDataFrame,
    layer: gpd.GeoDataFrame,
    resolution: float,
) -> tuple[np.ndarray, np.ndarray]:
    transform, height, width = _grid(fragments, layer, resolution)
    fragment_raster = rasterize(
        ((geom, index) for index, geom in enumerate(fragments.geometry, start=1)),
        out_shape=(height, width),
        transform=transform,
        fill=0,
        dtype="int32",
        all_touched=True,
    )
    aflb_mask = rasterize(
        ((geom, 1.0) for geom in layer.geometry),
        out_shape=(height, width),
        transform=transform,
        fill=0.0,
        dtype="float32",
        all_touched=True,
    )
    thlb_raster = rasterize(
        (
            (geom, float(fact))
            for geom, fact in zip(
                layer.geometry,
                layer["THLB_FACT"].to_numpy(float),
                strict=True,
            )
        ),
        out_shape=(height, width),
        transform=transform,
        fill=0.0,
        dtype="float32",
        all_touched=True,
    )
    ids = fragment_raster.ravel()
    mask = ids > 0
    if not mask.any():
        raise RuntimeError("fragment raster is empty")
    count = np.bincount(ids[mask], minlength=len(fragments) + 1)
    aflb = np.bincount(ids[mask], weights=aflb_mask.ravel()[mask], minlength=len(fragments) + 1)
    thlb = np.bincount(ids[mask], weights=thlb_raster.ravel()[mask], minlength=len(fragments) + 1)
    count = np.maximum(count[1:], 1)
    return np.clip(aflb[1:] / count, 0.0, 1.0), np.clip(thlb[1:] / count, 0.0, 1.0)


def _split(
    fragments: gpd.GeoDataFrame,
    aflb_fraction: np.ndarray,
    thlb_fraction: np.ndarray,
    *,
    target_aflb_ha: float,
    target_thlb_ha: float,
) -> tuple[pd.DataFrame, dict[str, float]]:
    base = fragments.drop(columns="geometry").copy()
    if "AREA_HA" in base.columns:
        area = pd.to_numeric(base["AREA_HA"], errors="coerce")
    else:
        area = pd.Series(fragments.geometry.area / 10_000.0, index=base.index)
    area = area.fillna(0.0).to_numpy(float)
    raw_aflb = area * aflb_fraction
    raw_thlb = area * thlb_fraction
    raw_nthlb = np.maximum(raw_aflb - raw_thlb, 0.0)
    raw_aflb_total = float(raw_aflb.sum())
    raw_thlb_total = float(raw_thlb.sum())
    raw_nthlb_total = float(raw_nthlb.sum())
    if raw_aflb_total <= 0 or raw_thlb_total <= 0 or raw_nthlb_total <= 0:
        raise RuntimeError("rasterized AFLB/THLB totals are empty")
    aflb_scale = target_aflb_ha / raw_aflb_total
    thlb_scale = target_thlb_ha / raw_thlb_total
    nthlb_scale = (target_aflb_ha - target_thlb_ha) / raw_nthlb_total
    managed_area = raw_thlb * thlb_scale
    unmanaged_area = raw_nthlb * nthlb_scale
    base["AREA_HA_TOTAL"] = managed_area + unmanaged_area
    base["THLB_FRAC"] = np.divide(
        managed_area,
        base["AREA_HA_TOTAL"],
        out=np.zeros_like(managed_area),
        where=base["AREA_HA_TOTAL"] > 0,
    )

    # ``ws4 build`` interprets RETENTION on every fragment as the share of that
    # fragment's AREA_HA that becomes unmanaged. The managed and unmanaged rows
    # here are already split, so the managed row must have RETENTION 0 and the
    # unmanaged row RETENTION 1. Writing 1 - THLB_FRAC on both rows would apply
    # the retention a second time and move that share of the THLB to NTHLB.
    managed = base.copy()
    managed["AREA_HA"] = managed_area
    managed["IFM"] = "managed"
    managed["RETENTION"] = 0.0
    unmanaged = base.copy()
    unmanaged["AREA_HA"] = unmanaged_area
    unmanaged["IFM"] = "unmanaged"
    unmanaged["RETENTION"] = 1.0
    managed = managed[managed["AREA_HA"] >= MIN_AREA_HA]
    unmanaged = unmanaged[unmanaged["AREA_HA"] >= MIN_AREA_HA]
    result = pd.concat([managed, unmanaged], ignore_index=True)
    result["BLOCK"] = np.arange(1, len(result) + 1, dtype=np.int64)
    result["FRAGMENT_I"] = np.arange(1, len(result) + 1, dtype=np.int64)
    result = result.drop(columns=["AREA_HA_TOTAL"], errors="ignore")
    summary = {
        "raw_aflb_ha": round(raw_aflb_total, 3),
        "raw_thlb_ha": round(raw_thlb_total, 3),
        "raw_nthlb_ha": round(raw_nthlb_total, 3),
        "aflb_scale": round(aflb_scale, 9),
        "thlb_scale": round(thlb_scale, 9),
        "nthlb_scale": round(nthlb_scale, 9),
    }
    return result, summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instance-root", type=Path, required=True)
    parser.add_argument("--thlb", type=Path, required=True)
    parser.add_argument("--thlb-layer", default=None)
    parser.add_argument("--fragments", type=Path, default=None)
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--resolution", type=float, default=20.0)
    parser.add_argument("--target-aflb-ha", type=float, required=True)
    parser.add_argument("--target-thlb-ha", type=float, required=True)
    args = parser.parse_args(argv)

    root = args.instance_root.resolve()
    fragments_path = args.fragments or (
        root / "output" / "patchworks" / "fragments" / "fragments.shp"
    )
    if str(fragments_path).lower().endswith(".feather"):
        fragments = gpd.read_feather(fragments_path)
    else:
        fragments = gpd.read_file(fragments_path)
    fragments = fragments.to_crs("EPSG:3005")
    layers = gpd.list_layers(args.thlb)
    layer_name = args.thlb_layer or str(layers.iloc[0]["name"])
    layer = gpd.read_file(args.thlb, layer=layer_name).to_crs("EPSG:3005")
    fragments = _clean_geometry(fragments)
    layer = _clean_geometry(layer)
    if fragments.empty:
        raise SystemExit("FAIB fragments footprint is empty")
    if "aflb_ha" not in layer or "thlb_area_ha" not in layer:
        raise SystemExit("FAIB layer must contain aflb_ha and thlb_area_ha")
    layer["THLB_FACT"] = (
        pd.to_numeric(layer["thlb_area_ha"], errors="coerce").fillna(0.0)
        / pd.to_numeric(layer["aflb_ha"], errors="coerce").replace(0.0, np.nan)
    ).fillna(0.0).clip(0.0, 1.0)
    layer = layer[pd.to_numeric(layer["aflb_ha"], errors="coerce").fillna(0.0) > 0].copy()
    if layer.empty:
        raise SystemExit("FAIB AFLB footprint is empty")

    aflb_fraction, thlb_fraction = _fractions(fragments, layer, args.resolution)
    result, scales = _split(
        fragments,
        aflb_fraction,
        thlb_fraction,
        target_aflb_ha=args.target_aflb_ha,
        target_thlb_ha=args.target_thlb_ha,
    )
    out = args.out or (
        root / "output" / "patchworks" / "fragments" / "fragments_faib_thlb.parquet"
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    if "F_AGE" in result.columns:
        result["F_AGE"] = pd.to_numeric(result["F_AGE"], errors="coerce").fillna(0)
    result.to_parquet(out, index=False)
    summary = {
        "fragments": len(fragments),
        "rows": len(result),
        "resolution_m": args.resolution,
        "aflb_ha": round(float(result["AREA_HA"].sum()), 3),
        "managed_ha": round(
            float(result.loc[result["IFM"] == "managed", "AREA_HA"].sum()), 3
        ),
        "unmanaged_ha": round(
            float(result.loc[result["IFM"] == "unmanaged", "AREA_HA"].sum()), 3
        ),
        "managed_fraction": round(
            float(result.loc[result["IFM"] == "managed", "AREA_HA"].sum())
            / float(result["AREA_HA"].sum()),
            6,
        ),
        "target_aflb_ha": args.target_aflb_ha,
        "target_thlb_ha": args.target_thlb_ha,
        **scales,
        "thlb_source": str(args.thlb),
        "thlb_layer": layer_name,
        "output": str(out),
    }
    out.with_suffix(".summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
