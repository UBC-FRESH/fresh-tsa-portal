#!/usr/bin/env python3
"""Map a FAIB TSA THLB layer onto FEMIC VRI stand fragments.

The FAIB layer is an area-accounting layer: every polygon carries the AFLB and
THLB area it holds. The stand universe is the VRI fragments. This script maps
the layer onto the fragments by exact intersection — each polygon hands its
``aflb_ha`` and ``thlb_area_ha`` to the fragments that lie inside it, in
proportion to the area each fragment has there — and splits every fragment into
a managed row and an unmanaged row.

Nothing is scaled. The land base totals what the layer says, less whatever sits
in polygons that contain no fragment; the summary reports the totals against
the published targets, the share of the layer the fragments cover, and what the
fragments carry. A recipe that accepts a land base above or below a published
target has to say by how much, with ``--max-deviation-pct``.

Every output row keeps the source fragment it came from, and the stand geometry
is written beside it, so a block can be traced to its stand and the instance
geometry can be built from the same fragments. The script refuses to run on
fragments that carry no fragment id.

Usage:
    python scripts/apply_faib_thlb.py --instance-root full-builds/tsa-13 \\
        --thlb spatial-thlb/tsa13/tsa13_thlb.gdb --thlb-layer tsa13_thlb \\
        --fragments full-builds/tsa-13/output/patchworks/fragments/fragments.shp \\
        --out full-builds/tsa-13/output/patchworks/fragments/fragments_faib_thlb.parquet \\
        --target-aflb-ha 675024 --target-thlb-ha 168501
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely

MIN_AREA_HA = 0.001
ID_COLUMNS = ("FRAGMENT_I", "BLOCK", "fragment_id", "block_id")


def _clean_geometry(frame: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Drop empty or NaN geometries that make grid bounds non-finite."""

    valid = frame.geometry.notna() & ~frame.geometry.is_empty
    frame = frame.loc[valid].copy()
    bounds = frame.geometry.bounds
    return frame.loc[bounds.notna().all(axis=1)].copy()


def _source_ids(fragments: gpd.GeoDataFrame) -> pd.Series:
    """Return the fragment ids the input carries, or fail.

    The overlay splits every stand into a managed and an unmanaged row and gives
    each row a new block id. Without the source id a block cannot be traced back
    to its stand, and the instance geometry cannot be built from the same
    fragments.
    """

    for column in ID_COLUMNS:
        if column in fragments.columns:
            return pd.to_numeric(fragments[column], errors="coerce")
    raise SystemExit(
        "the fragments carry no fragment id "
        f"({' or '.join(ID_COLUMNS)}); the overlay refuses to renumber stands it "
        "cannot trace"
    )


def _allocate(
    fragments: gpd.GeoDataFrame, layer: gpd.GeoDataFrame
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Return each fragment's AFLB and THLB area, and the pieces behind them.

    Parameters
    ----------
    fragments : geopandas.GeoDataFrame
        The VRI stand fragments.
    layer : geopandas.GeoDataFrame
        The FAIB polygons, each with ``aflb_ha`` and ``thlb_area_ha``.

    Returns
    -------
    tuple
        ``(aflb_ha, thlb_ha, pieces, layer_of_piece)`` per fragment, with the
        intersection pieces and the polygon each piece belongs to.
    """

    geometry = fragments.geometry.to_numpy()
    layer_geometry = layer.geometry.to_numpy()
    tree = shapely.STRtree(layer_geometry)
    left, right = tree.query(geometry, predicate="intersects")
    pieces = shapely.area(shapely.intersection(geometry[left], layer_geometry[right])) / 10_000.0
    keep = pieces > 0
    left, right, pieces = left[keep], right[keep], pieces[keep]

    covered_per_layer = np.bincount(right, weights=pieces, minlength=len(layer))
    share = pieces / np.maximum(covered_per_layer[right], 1e-12)
    aflb_ha = pd.to_numeric(layer["aflb_ha"], errors="coerce").fillna(0.0).to_numpy()
    thlb_ha = pd.to_numeric(layer["thlb_area_ha"], errors="coerce").fillna(0.0).to_numpy()

    fragment_aflb = np.bincount(
        left, weights=share * aflb_ha[right], minlength=len(fragments)
    )
    fragment_thlb = np.bincount(
        left, weights=share * thlb_ha[right], minlength=len(fragments)
    )
    return fragment_aflb, fragment_thlb, pieces, right


def _split(
    fragments: gpd.GeoDataFrame,
    aflb: np.ndarray,
    thlb: np.ndarray,
) -> pd.DataFrame:
    """Return the managed and unmanaged rows, one pair per fragment."""

    base = fragments.drop(columns="geometry").copy()
    base["SOURCE_FRAGMENT"] = _source_ids(fragments).to_numpy()
    # the source ids are carried by SOURCE_FRAGMENT; the output gets its own
    # block ids, so the input's id columns must not be duplicated
    base = base.drop(columns=[column for column in ID_COLUMNS if column in base.columns])
    base["THLB_FRAC"] = np.divide(thlb, aflb, out=np.zeros_like(thlb), where=aflb > 0)

    managed = base.copy()
    managed["AREA_HA"] = thlb
    managed["IFM"] = "managed"
    managed["RETENTION"] = 0.0
    unmanaged = base.copy()
    unmanaged["AREA_HA"] = np.maximum(aflb - thlb, 0.0)
    unmanaged["IFM"] = "unmanaged"
    unmanaged["RETENTION"] = 1.0

    result = pd.concat([managed, unmanaged], ignore_index=True)
    result = result.loc[result["AREA_HA"] >= MIN_AREA_HA].reset_index(drop=True)
    result.insert(0, "BLOCK", np.arange(1, len(result) + 1, dtype=np.int64))
    return result


def _stand_geometry(result: pd.DataFrame, fragments: gpd.GeoDataFrame) -> pd.DataFrame:
    """Return one row per output block with its source stand's geometry as WKB."""

    source_ids = _source_ids(fragments)
    geometry_by_id = dict(zip(source_ids.tolist(), fragments.geometry.tolist(), strict=True))
    return pd.DataFrame(
        {
            "BLOCK": result["BLOCK"].to_numpy(),
            "SOURCE_FRAGMENT": result["SOURCE_FRAGMENT"].to_numpy(),
            "geometry_wkb": [
                shapely.to_wkb(geometry_by_id[value])
                if geometry_by_id.get(value) is not None
                else None
                for value in result["SOURCE_FRAGMENT"]
            ],
        }
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instance-root", type=Path, required=True)
    parser.add_argument("--thlb", type=Path, required=True)
    parser.add_argument("--thlb-layer", default=None)
    parser.add_argument("--fragments", type=Path, default=None)
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument(
        "--summary-out",
        type=Path,
        default=None,
        help="where the overlay summary is written; defaults to <out>.summary.json",
    )
    parser.add_argument(
        "--stand-geometry-out",
        type=Path,
        default=None,
        help="Parquet with one row per block and its source stand's geometry",
    )
    parser.add_argument(
        "--target-aflb-ha",
        type=float,
        default=None,
        help="the published AFLB, reported against what the fragments carry",
    )
    parser.add_argument(
        "--target-thlb-ha",
        type=float,
        default=None,
        help="the published THLB, reported against what the fragments carry",
    )
    parser.add_argument(
        "--max-deviation-pct",
        type=float,
        default=None,
        help="fail when the fragments carry more or less than this share of a target",
    )
    args = parser.parse_args(argv)

    root = args.instance_root.resolve()
    fragments_path = args.fragments or (
        root / "output" / "patchworks" / "fragments" / "fragments.shp"
    )
    fragments = (
        gpd.read_feather(fragments_path)
        if str(fragments_path).lower().endswith(".feather")
        else gpd.read_file(fragments_path)
    )
    fragments = fragments.to_crs("EPSG:3005")
    layers = gpd.list_layers(args.thlb)
    layer_name = args.thlb_layer or str(layers.iloc[0]["name"])
    layer = gpd.read_file(args.thlb, layer=layer_name).to_crs("EPSG:3005")
    fragments = _clean_geometry(fragments)
    layer = _clean_geometry(layer)
    if fragments.empty:
        raise SystemExit("the fragments are empty")
    for column in ("aflb_ha", "thlb_area_ha"):
        if column not in layer.columns:
            raise SystemExit(f"the FAIB layer has no {column} column")
    layer["aflb_ha"] = pd.to_numeric(layer["aflb_ha"], errors="coerce").fillna(0.0)
    layer["thlb_area_ha"] = pd.to_numeric(layer["thlb_area_ha"], errors="coerce").fillna(0.0)
    layer = layer.loc[layer["aflb_ha"] > 0].reset_index(drop=True)
    if layer.empty:
        raise SystemExit("the FAIB layer has no polygon with an AFLB area")

    fragment_aflb, fragment_thlb, pieces, _layer_of_piece = _allocate(fragments, layer)
    result = _split(fragments, fragment_aflb, fragment_thlb)

    out = args.out or (
        root / "output" / "patchworks" / "fragments" / "fragments_faib_thlb.parquet"
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    stand_geometry = _stand_geometry(result, fragments)
    geometry_out = args.stand_geometry_out or out.with_suffix(".stand_geometry.parquet")
    missing_source = int(stand_geometry["geometry_wkb"].isna().sum())
    if missing_source:
        raise SystemExit(
            f"{missing_source} blocks have no source stand geometry; the fragments "
            "and the geometry mapping disagree"
        )
    stand_geometry.to_parquet(geometry_out, index=False)
    result.to_parquet(out, index=False)

    layer_footprint = float(layer.geometry.area.sum() / 10_000.0)
    covered = float(pieces.sum())
    allocated_aflb = float(fragment_aflb.sum())
    allocated_thlb = float(fragment_thlb.sum())
    summary: dict[str, object] = {
        "method": "exact area-weighted intersection of the FAIB polygons with the stand fragments",
        "fragments": int(len(fragments)),
        "rows": int(len(result)),
        "thlb_source": str(args.thlb),
        "thlb_layer": layer_name,
        "faib_polygons": int(len(layer)),
        "intersection_pieces": int(len(pieces)),
        "layer_footprint_ha": round(layer_footprint, 3),
        "fragment_area_inside_the_layer_ha": round(covered, 3),
        "coverage_of_the_layer": round(covered / layer_footprint, 6) if layer_footprint else 0.0,
        "faib_aflb_ha": round(float(layer["aflb_ha"].sum()), 3),
        "faib_thlb_ha": round(float(layer["thlb_area_ha"].sum()), 3),
        "allocated_aflb_ha": round(allocated_aflb, 3),
        "allocated_thlb_ha": round(allocated_thlb, 3),
        "fragments_aflb_ha": round(float(result["AREA_HA"].sum()), 3),
        "fragments_managed_ha": round(
            float(result.loc[result["IFM"] == "managed", "AREA_HA"].sum()), 3
        ),
        "fragments_unmanaged_ha": round(
            float(result.loc[result["IFM"] == "unmanaged", "AREA_HA"].sum()), 3
        ),
        "fragments_with_no_thlb": int((fragment_thlb <= 0).sum()),
        "blocks_without_source_geometry": missing_source,
        "stand_geometry": str(geometry_out),
        "output": str(out),
    }
    for name, target, allocated in (
        ("aflb", args.target_aflb_ha, allocated_aflb),
        ("thlb", args.target_thlb_ha, allocated_thlb),
    ):
        if target is None:
            continue
        summary[f"target_{name}_ha"] = target
        summary[f"{name}_minus_target_ha"] = round(allocated - target, 3)
        summary[f"{name}_shortfall_pct"] = (
            round(100.0 * (target - allocated) / target, 4) if target else None
        )
    summary_out = args.summary_out or out.with_suffix(".summary.json")
    summary_out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))

    if args.max_deviation_pct is not None:
        for name in ("aflb", "thlb"):
            deviation = summary.get(f"{name}_shortfall_pct")
            if deviation is None or abs(deviation) <= args.max_deviation_pct:
                continue
            direction = "less" if deviation > 0 else "more"
            raise SystemExit(
                f"the fragments carry {abs(deviation):.2f} percent {direction} {name.upper()} "
                f"than the published target, over the declared "
                f"{args.max_deviation_pct} percent; the layer and the target disagree"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
