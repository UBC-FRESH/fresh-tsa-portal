#!/usr/bin/env python3
"""Build a model-input bundle from the known-valid TSR/BTC yield curves.

The legacy TIPSY bridge is not used. Every managed curve installed into the
bundle comes from a validated BatchTIPSY/TSR source and is mapped to the
current lane's analysis units by ``au_id``. The current lane bundle supplies the
analysis-unit table and the VDYP natural curves that accompany them.

Source precedence for a TSA:

1. ``tsa-instances-consistent/<slug>/provenance/model_input_bundle_tsr``
2. ``tsa-instances-consistent/<slug>/provenance/model_input_bundle_btc``
3. ``fresh-tsa-portal/data/tsa01_btc_bundle_si156`` for TSA 01
4. the validated TSA 07 compiled-reconstructed curves for TSA 07
5. the lane's prepared ``data/model_input_bundle_btc`` (known-valid BatchTIPSY
   output already integrated for the current analysis units)
6. a previous compiled BTC dataset under the instance's ``ws4/build``

The stage writes ``data/model_input_bundle_tsr`` plus a provenance summary. It
fails when a current analysis unit has no known-valid treated curve or when a
curve is non-finite, degenerate, all zero, or carries the bridge's impossible
3,488 m3/ha value.

Usage:
    python scripts/build_known_curve_bundle.py --slug tsa-48
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

PORTAL = Path(__file__).resolve().parents[1]
WORKSPACE = PORTAL.parent
INSTANCES = WORKSPACE / "tsa-instances-consistent"
BUILDS = PORTAL / "full-builds"
BRIDGE_MAX_Y = 3488.0
MAX_ALLOWED_Y = 2800.0


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _curve_points(frame: pd.DataFrame, curve_id: int) -> np.ndarray | None:
    rows = frame[frame["curve_id"] == int(curve_id)].sort_values("x")
    if rows.empty:
        return None
    points = rows[["x", "y"]].to_numpy(dtype=float)
    if len(points) < 3 or not np.isfinite(points).all() or points[:, 1].max() <= 0:
        return None
    return points


def _bundle_curves(path: Path) -> dict[int, tuple[np.ndarray | None, np.ndarray | None]]:
    au = pd.read_csv(path / "au_table.csv")
    points = pd.read_csv(path / "curve_points_table.csv")
    curves: dict[int, tuple[np.ndarray | None, np.ndarray | None]] = {}
    for row in au.itertuples(index=False):
        curves[int(row.au_id)] = (
            _curve_points(points, int(row.untreated_curve_id)),
            _curve_points(points, int(row.treated_curve_id)),
        )
    return curves


def _compiled_curves(path: Path) -> dict[int, tuple[np.ndarray | None, np.ndarray | None]]:
    tracks = pd.read_parquet(path / "tracks.parquet")
    products = pd.read_parquet(path / "products.parquet")
    curves = pd.read_parquet(path / "curves.parquet")
    harvest = products[
        (products["treatment"] == "CC")
        & (products["label"] == "product.HarvestedVolume.managed.Total.CC")
    ]
    curve_of = {int(row.track_id): int(row.curve_id) for row in harvest.itertuples(index=False)}
    natural: dict[int, np.ndarray] = {}
    planted: dict[int, np.ndarray] = {}
    for row in tracks.itertuples(index=False):
        name = str(row.name)
        if "IFM(managed)" not in name:
            continue
        match = re.search(r"AU\((\d+)\).*ORIGIN\(([^)]+)\).*SILV_STATE\(([^)]+)\)", name)
        if match is None:
            continue
        au_id = int(match.group(1))
        origin, state = match.group(2), match.group(3)
        curve_id = curve_of.get(int(row.track_id))
        if curve_id is None:
            continue
        points = _curve_points(curves, curve_id)
        if points is None:
            continue
        if origin == "planted" and state == "cc_pl":
            planted.setdefault(au_id, points)
        elif origin == "natural" and state == "baseline":
            natural.setdefault(au_id, points)
    return {
        au_id: (natural.get(au_id), planted.get(au_id))
        for au_id in sorted(set(natural) | set(planted))
    }


def _display_path(path: Path) -> str:
    """Return the workspace-relative path using the logical portal name."""

    try:
        relative = path.resolve().relative_to(WORKSPACE.resolve())
    except ValueError:
        return str(path)
    if relative.parts and relative.parts[0] == PORTAL.name:
        return (Path("fresh-tsa-portal") / Path(*relative.parts[1:])).as_posix()
    return relative.as_posix()


def _source(slug: str, lane: Path) -> tuple[str, Path | str, dict[int, tuple[np.ndarray | None, np.ndarray | None]]]:
    provenance = INSTANCES / slug / "provenance"
    for name in ("model_input_bundle_tsr", "model_input_bundle_btc"):
        candidate = provenance / name
        if (candidate / "au_table.csv").is_file():
            return name, candidate, _bundle_curves(candidate)
    if slug == "tsa-01":
        candidate = PORTAL / "data" / "tsa01_btc_bundle_si156"
        if (candidate / "au_table.csv").is_file():
            return "tsa01_btc_bundle_si156", candidate, _bundle_curves(candidate)
    if slug == "tsa-07":
        candidate = INSTANCES / slug / "ws4/build/compiled-reconstructed"
        if (candidate / "tracks.parquet").is_file():
            return "compiled-reconstructed", candidate, _compiled_curves(candidate)
    candidate = lane / "data" / "model_input_bundle_btc"
    if (candidate / "au_table.csv").is_file():
        return "lane_model_input_bundle_btc", candidate, _bundle_curves(candidate)
    for name in ("compiled-btc", "compiled-reconstructed"):
        candidate = INSTANCES / slug / "ws4/build" / name
        if (candidate / "tracks.parquet").is_file():
            return name, candidate, _compiled_curves(candidate)
    raise SystemExit(f"{slug}: no known-valid TSR/BTC curve source exists")


def build(slug: str, lane: Path, out: Path | None = None, summary_path: Path | None = None) -> dict[str, object]:
    base = lane / "data" / "model_input_bundle"
    if not (base / "au_table.csv").is_file():
        raise SystemExit(f"{slug}: missing base model-input bundle at {base}")
    source_kind, source_path, source_curves = _source(slug, lane)
    base_au = pd.read_csv(base / "au_table.csv")
    base_points = pd.read_csv(base / "curve_points_table.csv")
    target = out or (lane / "data" / "model_input_bundle_tsr")

    replacements: dict[int, np.ndarray] = {}
    missing: list[int] = []
    for row in base_au.itertuples(index=False):
        au_id = int(row.au_id)
        if au_id not in source_curves:
            missing.append(au_id)
            continue
        natural, treated = source_curves[au_id]
        if treated is None:
            missing.append(au_id)
            continue
        if treated[:, 1].max() >= BRIDGE_MAX_Y:
            raise SystemExit(f"{slug}: AU {au_id} carries the forbidden bridge curve value")
        if treated[:, 1].max() > MAX_ALLOWED_Y:
            raise SystemExit(f"{slug}: AU {au_id} treated curve exceeds {MAX_ALLOWED_Y} m3/ha")
        if natural is not None:
            replacements[int(row.untreated_curve_id)] = natural
        replacements[int(row.treated_curve_id)] = treated
    if missing:
        raise SystemExit(
            f"{slug}: known-valid source {source_kind} does not cover analysis units {sorted(set(missing))}"
        )

    kept = base_points[~base_points["curve_id"].isin(replacements)].copy()
    new_rows = []
    for curve_id, points in sorted(replacements.items()):
        new_rows.append(
            pd.DataFrame(
                {
                    "curve_id": int(curve_id),
                    "x": points[:, 0],
                    "y": points[:, 1],
                }
            )
        )
    merged = pd.concat([kept[["curve_id", "x", "y"]], *new_rows], ignore_index=True)
    merged = merged.sort_values(["curve_id", "x"]).reset_index(drop=True)

    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True, exist_ok=True)
    shutil.copy2(base / "au_table.csv", target / "au_table.csv")
    shutil.copy2(base / "curve_table.csv", target / "curve_table.csv")
    merged.to_csv(target / "curve_points_table.csv", index=False)

    max_y = float(merged["y"].max())
    if max_y >= BRIDGE_MAX_Y:
        raise SystemExit(f"{slug}: output still carries a bridge curve value")

    payload = {
        "slug": slug,
        "source": {
            "kind": source_kind,
            "path": _display_path(source_path),
        },
        "analysis_units": int(len(base_au)),
        "replaced_curves": int(len(replacements)),
        "max_curve_y": round(max_y, 1),
        "target": _display_path(target),
        "curve_points_sha256": _sha256(target / "curve_points_table.csv"),
        "curve_source": {
            "type": "true_batch_tipsy",
            "bundle": f"fresh-tsa-portal/full-builds/{slug}/data/model_input_bundle_tsr",
            "known_valid_source": source_kind,
            "source_path": _display_path(source_path),
            "max_curve_y": round(max_y, 1),
        },
    }
    summary = summary_path or (lane / "data" / "model_input_bundle_tsr.summary.json")
    summary.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slug", required=True)
    parser.add_argument("--lane", type=Path, default=None)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)
    lane = args.lane or (BUILDS / args.slug)
    payload = build(args.slug, lane.resolve(), args.out.resolve() if args.out else None)
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
