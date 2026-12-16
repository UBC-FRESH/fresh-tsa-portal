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
    """Drop empty or NaN geometries and repair the invalid ones.

    A ring that crosses raises TopologyException on the first intersection, so
    every polygon is made valid before it is cut.
    """

    valid = frame.geometry.notna() & ~frame.geometry.is_empty
    frame = frame.loc[valid].copy()
    bounds = frame.geometry.bounds
    frame = frame.loc[bounds.notna().all(axis=1)].copy()
    invalid = ~frame.geometry.is_valid
    if invalid.any():
        frame.loc[invalid, frame.geometry.name] = shapely.make_valid(
            frame.loc[invalid, frame.geometry.name].to_numpy()
        )
    return frame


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
        ``(aflb_ha, thlb_ha, pieces, layer_of_piece, inside_ha)`` per fragment,
        with the intersection pieces, the polygon each piece belongs to, and the
        area of each fragment that lies inside the layer.
    """

    geometry = fragments.geometry.to_numpy()
    # a layer polygon that is a multipolygon with hundreds of parts makes the
    # spatial predicate and the intersection crawl, so the layer is cut into its
    # single-part polygons first and every part keeps the index of its parent
    parts, parent = shapely.get_parts(layer.geometry.to_numpy(), return_index=True)
    tree = shapely.STRtree(parts)
    left, right = tree.query(geometry, predicate="intersects")
    pieces = shapely.area(shapely.intersection(geometry[left], parts[right])) / 10_000.0
    keep = pieces > 0
    left, right, pieces = left[keep], right[keep], pieces[keep]
    layer_of_piece = parent[right]

    covered_per_layer = np.bincount(layer_of_piece, weights=pieces, minlength=len(layer))
    share = pieces / np.maximum(covered_per_layer[layer_of_piece], 1e-12)
    aflb_ha = pd.to_numeric(layer["aflb_ha"], errors="coerce").fillna(0.0).to_numpy()
    thlb_ha = pd.to_numeric(layer["thlb_area_ha"], errors="coerce").fillna(0.0).to_numpy()

    fragment_aflb = np.bincount(
        left, weights=share * aflb_ha[layer_of_piece], minlength=len(fragments)
    )
    fragment_thlb = np.bincount(
        left, weights=share * thlb_ha[layer_of_piece], minlength=len(fragments)
    )
    inside = np.bincount(left, weights=pieces, minlength=len(fragments))
    return fragment_aflb, fragment_thlb, pieces, layer_of_piece, inside



def _calibrate(
    fragments: gpd.GeoDataFrame,
    fragment_aflb: np.ndarray,
    fragment_thlb: np.ndarray,
    inside: np.ndarray,
    target_aflb: float,
    target_thlb: float,
) -> tuple[np.ndarray, np.ndarray, dict[str, object]]:
    """Return the land base a calibrated overlay carries, and the factors.

    The land base is the stands themselves: a stand carries its own area, scaled
    down when the published AFLB is smaller than the stands the pipeline
    produced. No stand carries more than its own area.

    The layer keeps its own THLB inside it. When the published THLB is larger
    than what the layer hands over, the area the stands have outside the layer
    carries the difference, so the layer's pattern is untouched; when it is
    smaller, the layer's THLB is scaled to it. The spatial pattern is the
    layer's in both cases.
    """

    stand_area = fragments.geometry.area.to_numpy() / 10_000.0
    total_stand = float(stand_area.sum())
    if total_stand <= 0:
        raise SystemExit("the fragments have no area")
    aflb_scale = min(1.0, target_aflb / total_stand)
    aflb = stand_area * aflb_scale
    layer_thlb = np.minimum(fragment_thlb, aflb)
    total_layer = float(layer_thlb.sum())
    # the residual goes to the area outside the layer, and only to what the stand
    # still has after the layer's own share
    capacity = np.minimum(np.maximum(stand_area - inside, 0.0), aflb - layer_thlb)
    total_capacity = float(capacity.sum())
    if total_layer <= 0:
        raise SystemExit(
            "the layer hands no THLB to the stands inside it, so there is no "
            "spatial pattern to calibrate"
        )
    if target_thlb >= total_layer:
        residual = target_thlb - total_layer
        if total_capacity <= 0:
            raise SystemExit(
                "the stands have no capacity left to carry the published THLB"
            )
        fraction = residual / total_capacity
        if fraction > 1.0:
            raise SystemExit(
                f"the published THLB needs {fraction:.3f} of the capacity the stands "
                "have left, and a stand cannot carry more than its own area"
            )
        thlb = layer_thlb + capacity * fraction
        branch = "the area the stands have outside the layer carries the difference"
        factors: dict[str, object] = {
            "branch": branch,
            "outside_thlb_fraction": round(fraction, 6),
            "residual_thlb_ha": round(residual, 3),
        }
    else:
        scale = target_thlb / total_layer
        thlb = layer_thlb * scale
        factors = {
            "branch": "the layer's THLB is scaled down to the published THLB",
            "thlb_scale": round(scale, 6),
            "residual_thlb_ha": round(target_thlb - total_layer, 3),
        }
    factors.update(
        {
            "stand_area_ha": round(total_stand, 3),
            "aflb_scale": round(aflb_scale, 6),
            "layer_allocated_thlb_ha": round(float(fragment_thlb.sum()), 3),
            "layer_thlb_after_the_stand_cap_ha": round(total_layer, 3),
        }
    )
    return aflb, thlb, factors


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
    parser.add_argument(
        "--calibrate-to-targets",
        action="store_true",
        help=(
            "the layer does not cover the published land base: keep the layer's own "
            "area inside it and let the stands outside it carry the difference"
        ),
    )
    parser.add_argument(
        "--calibration-reason",
        default=None,
        help="why the layer does not cover the published land base; recorded in the summary",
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
    if not args.calibrate_to_targets:
        # the direct overlay allocates the layer's own AFLB, so a layer that
        # carries none cannot be allocated; the calibrated mode takes the land
        # base from the stands and needs only the layer's THLB
        layer = layer.loc[layer["aflb_ha"] > 0].reset_index(drop=True)
        if layer.empty:
            raise SystemExit(
                "the FAIB layer has no polygon with an AFLB area; pass "
                "--calibrate-to-targets when the layer carries no AFLB"
            )

    fragment_aflb, fragment_thlb, pieces, _layer_of_piece, _inside = _allocate(
        fragments, layer
    )
    layer_allocated_aflb = float(fragment_aflb.sum())
    layer_allocated_thlb = float(fragment_thlb.sum())
    # a stand cannot carry more than its own area, and the layer can hand a stand
    # more than that when its polygon is larger than the stands inside it. The
    # calibrated mode takes the land base from the stands, so it caps against
    # that; the direct mode caps the layer's own allocation.
    stand_area = fragments.geometry.area.to_numpy() / 10_000.0
    capped_aflb = 0.0
    capped_thlb = 0.0
    if not args.calibrate_to_targets:
        fragment_aflb = np.minimum(fragment_aflb, stand_area)
        fragment_thlb = np.minimum(fragment_thlb, fragment_aflb)
        capped_aflb = layer_allocated_aflb - float(fragment_aflb.sum())
        capped_thlb = layer_allocated_thlb - float(fragment_thlb.sum())
    calibration: dict[str, object] | None = None
    if args.calibrate_to_targets:
        if args.target_aflb_ha is None or args.target_thlb_ha is None:
            raise SystemExit(
                "--calibrate-to-targets needs --target-aflb-ha and --target-thlb-ha"
            )
        if not args.calibration_reason:
            raise SystemExit(
                "--calibrate-to-targets needs --calibration-reason: the summary has "
                "to say why the layer does not cover the published land base"
            )
        # the direct overlay would carry the layer's allocation capped at each
        # stand's own area; the calibrated mode is only for the case where that
        # misses the published land base
        direct_aflb = np.minimum(fragment_aflb, stand_area)
        direct_thlb = np.minimum(fragment_thlb, direct_aflb)
        deviations = []
        for name, target, allocated in (
            ("AFLB", args.target_aflb_ha, float(direct_aflb.sum())),
            ("THLB", args.target_thlb_ha, float(direct_thlb.sum())),
        ):
            deviation = 100.0 * abs(target - allocated) / target if target else 0.0
            deviations.append(deviation)
            if args.max_deviation_pct is not None and deviation > args.max_deviation_pct:
                deviations.append(float("inf"))
        if (
            args.max_deviation_pct is not None
            and len(deviations) == 2
            and max(deviations) <= args.max_deviation_pct
        ):
            raise SystemExit(
                f"the direct overlay already carries the published land base within "
                f"{args.max_deviation_pct} percent; use the direct overlay, not a "
                "calibrated one"
            )
        fragment_aflb, fragment_thlb, factors = _calibrate(
            fragments,
            fragment_aflb,
            fragment_thlb,
            _inside,
            args.target_aflb_ha,
            args.target_thlb_ha,
        )
        calibration = {
            "reason": args.calibration_reason,
            "source_vintage": {
                column: str(layer[column].iloc[0])
                for column in ("project_name", "tsr_report_year", "thlb_version_id")
                if column in layer.columns
            },
            "source_aflb_ha": round(float(layer["aflb_ha"].sum()), 3),
            "source_thlb_ha": round(float(layer["thlb_area_ha"].sum()), 3),
            "layer_allocated_aflb_ha": round(layer_allocated_aflb, 3),
            "layer_allocated_thlb_ha": round(layer_allocated_thlb, 3),
            "published_aflb_ha": args.target_aflb_ha,
            "published_thlb_ha": args.target_thlb_ha,
            **factors,
        }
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
        "method": (
            "stand_level_calibrated_official_thlb"
            if calibration
            else "exact area-weighted intersection of the FAIB polygons with the stand fragments"
        ),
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
        "layer_allocated_aflb_ha": round(layer_allocated_aflb, 3),
        "layer_allocated_thlb_ha": round(layer_allocated_thlb, 3),
        "capped_by_the_stand_area_aflb_ha": round(capped_aflb, 3),
        "capped_by_the_stand_area_thlb_ha": round(capped_thlb, 3),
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
    if calibration:
        summary["calibration"] = calibration
    summary_out = args.summary_out or out.with_suffix(".summary.json")
    summary_out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))

    if args.max_deviation_pct is not None and not calibration:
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
