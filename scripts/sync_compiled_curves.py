#!/usr/bin/env python3
"""Make a compiled dataset's managed yield curves equal its bundle's treated curves.

The compiled dataset is built from a Patchworks XML exported out of a model-input
bundle. When the bundle is rebuilt - for example after a corrected BatchTIPSY run
- the compiled curves have to follow it.

The curve rules come from ``fresh_tipsy.btc``: a curve is compared on its own age
grid with :func:`interpolate_curve`, and a curve that is not usable
(:func:`curve_is_usable`) is replaced outright rather than interpolated onto a
degenerate grid. The track-to-curve mapping is a dataset concern and stays here.

Usage:
    python scripts/sync_compiled_curves.py --codes 12 13 41 43
    python scripts/sync_compiled_curves.py --codes 30 --dataset ws4/build/compiled-btc \
        --bundle full-builds/tsa-30/data/model_input_bundle_btc/curve_points_table.csv
    python scripts/sync_compiled_curves.py --codes 12 --dry-run
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from fresh_tipsy.btc import (
    CurvePoint,
    bundle_points_by_curve,
    curve_is_usable,
    interpolate_curve,
    read_curve_points,
)

ROOT = Path(__file__).resolve().parents[1]
INSTANCES = ROOT.parent / "tsa-instances-consistent"
YIELD_LABEL = "feature.Yield.managed.Total"
AU_PATTERN = re.compile(r"AU\((\d+)\)")


def _au_of_track(name: str) -> int | None:
    """Return the analysis unit a track name carries."""

    match = AU_PATTERN.search(str(name))
    return int(match.group(1)) if match else None


def _compiled_points(curves: pd.DataFrame, curve_id: int) -> list[CurvePoint]:
    """Return one compiled curve's points, sorted by age."""

    frame = curves[curves["curve_id"] == curve_id].sort_values("x")
    return [
        CurvePoint(curve_id=int(curve_id), x=float(row.x), y=float(row.y))
        for row in frame.itertuples(index=False)
    ]


def sync(
    code: str,
    dry_run: bool,
    dataset_rel: str = "ws4/build/compiled-tsr",
    bundle: Path | None = None,
    allow_full_rewrite: bool = False,
) -> dict[str, object]:
    """Rewrite the compiled curves that no longer equal the bundle's treated curves."""

    root = INSTANCES / f"tsa-{code}"
    dataset = root / dataset_rel
    curves = pd.read_parquet(dataset / "curves.parquet")
    features = pd.read_parquet(dataset / "features.parquet")
    tracks = pd.read_parquet(dataset / "tracks.parquet")
    au_table = pd.read_csv(
        (bundle.parent / "au_table.csv")
        if bundle is not None
        else (root / "provenance" / "model_input_bundle" / "au_table.csv")
    )
    bundle_points = bundle_points_by_curve(
        read_curve_points(
            bundle
            if bundle is not None
            else root / "provenance" / "model_input_bundle_tsr" / "curve_points_table.csv"
        )
    )

    au_of = {int(row.track_id): _au_of_track(row.name) for row in tracks.itertuples(index=False)}
    treated = {int(row.au_id): int(row.treated_curve_id) for row in au_table.itertuples(index=False)}
    yield_rows = features[features["label"] == YIELD_LABEL]

    def _is_planted(track_id: int) -> bool:
        name = str(tracks[tracks["track_id"] == track_id]["name"].iloc[0])
        return "ORIGIN(planted)" in name and "SILV_STATE(cc_pl)" in name

    matched = 0
    untouched = 0
    changed: list[dict[str, object]] = []
    for row in yield_rows.itertuples(index=False):
        au_id = au_of.get(int(row.track_id))
        if au_id is None or au_id not in treated:
            continue
        compiled = _compiled_points(curves, int(row.curve_id))
        expected_points = list(bundle_points.get(treated[au_id], ()))
        if not expected_points:
            raise ValueError(f"bundle has no treated curve {treated[au_id]} for AU {au_id}")
        ages = [point.x for point in compiled]
        expected = interpolate_curve(expected_points, ages)
        degenerate = not curve_is_usable(compiled)
        if not degenerate and np.allclose(
            [point.y for point in compiled], expected, equal_nan=True
        ):
            matched += 1
            continue
        if not _is_planted(int(row.track_id)):
            # A natural/baseline stand follows the untreated side of the model,
            # which the yield integration does not touch.
            untouched += 1
            continue
        changed.append(
            {
                "track_id": int(row.track_id),
                "au_id": int(au_id),
                "compiled_curve_id": int(row.curve_id),
                "bundle_curve_id": int(treated[au_id]),
                "compiled_points": len(compiled),
                "bundle_points": len(expected_points),
                "degenerate": bool(degenerate),
            }
        )
        replacement = pd.DataFrame(
            {
                "curve_id": int(row.curve_id),
                "x": [point.x for point in expected_points],
                "y": [point.y for point in expected_points],
            }
        )
        curves = curves[curves["curve_id"] != int(row.curve_id)]
        curves = pd.concat([curves, replacement], ignore_index=True)

    if not matched and not allow_full_rewrite:
        raise ValueError(f"{dataset}: no compiled curve matched its bundle curve; mapping is wrong")
    curves = curves.sort_values(["curve_id", "x"]).reset_index(drop=True)
    non_finite = int((~np.isfinite(curves["y"].to_numpy(dtype=float))).sum())
    if non_finite:
        raise ValueError(f"{dataset}: {non_finite} non-finite curve points after sync")

    if changed and not dry_run:
        curves.to_parquet(dataset / "curves.parquet", index=False)
        manifest_path = dataset / "manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        metadata = manifest.setdefault("metadata", {})
        history = metadata.setdefault("curve_sync", [])
        history.append(
            {
                "source": str(bundle)
                if bundle is not None
                else "provenance/model_input_bundle_tsr/curve_points_table.csv",
                "matched_tracks": matched,
                "rewritten": changed,
            }
        )
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return {
        "tsa": code,
        "dry_run": dry_run,
        "tracks": int(len(yield_rows)),
        "already_matched": matched,
        "natural_tracks_left_alone": untouched,
        "rewritten_curves": len({item["compiled_curve_id"] for item in changed}),
        "rewritten_tracks": len(changed),
        "non_finite_remaining": non_finite,
    }


def main() -> int:
    """Sync the compiled curves of the requested instances."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codes", nargs="+", required=True)
    parser.add_argument("--dataset", default="ws4/build/compiled-tsr")
    parser.add_argument("--bundle", type=Path, default=None)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--allow-full-rewrite",
        action="store_true",
        help="allow replacing every planted curve when the bundle changed wholesale",
    )
    args = parser.parse_args()
    for code in args.codes:
        print(
            json.dumps(
                sync(code.zfill(2), args.dry_run, args.dataset, args.bundle, args.allow_full_rewrite),
                indent=2,
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
