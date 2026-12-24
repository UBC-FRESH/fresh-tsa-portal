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

import model_contracts as contracts

PORTAL = Path(__file__).resolve().parents[1]
WORKSPACE = PORTAL.parent
INSTANCES = WORKSPACE / "tsa-instances-consistent"
BUILDS = PORTAL / "full-builds"
BRIDGE_MAX_Y = 3488.0
MAX_ALLOWED_Y = 2800.0
CONTRACTS = contracts.CONTRACTS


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


def _source(slug: str, contract: dict) -> tuple[str, Path | str, dict[int, tuple[np.ndarray | None, np.ndarray | None]]]:
    """Return the contract's canonical curve source; there is no fallback."""

    canonical = contract["canonical"]
    kind = str(canonical.get("curve_bundle_kind") or "")
    source_path = contracts.resolve_source_path(str(canonical.get("curve_bundle") or ""))
    if not source_path.exists():
        raise SystemExit(f"{slug}: contract curve source is missing: {source_path}")
    try:
        digest = contracts.source_digest(kind, source_path)
    except (FileNotFoundError, ValueError) as exc:
        raise SystemExit(f"{slug}: {exc}") from exc
    if digest != canonical.get("curve_bundle_sha256"):
        raise SystemExit(
            f"{slug}: contract curve source fingerprint changed; expected "
            f"{canonical.get('curve_bundle_sha256')}, got {digest}"
        )
    label = str(canonical.get("source_label") or source_path.name)
    if kind == "bundle":
        return label, source_path, _bundle_curves(source_path)
    if kind == "compiled_dataset":
        return label, source_path, _compiled_curves(source_path)
    raise SystemExit(f"{slug}: unsupported contract curve source kind {kind!r}")

def build(
    slug: str,
    lane: Path,
    out: Path | None = None,
    summary_path: Path | None = None,
    contracts_dir: Path | None = None,
) -> dict[str, object]:
    """Install the contract's known-valid curves without any fallback source."""

    try:
        contract = contracts.load_contract(slug, contracts_dir or CONTRACTS)
    except (FileNotFoundError, ValueError) as exc:
        raise SystemExit(str(exc)) from exc
    canonical = contract["canonical"]
    if contract.get("status") == "lane_generated_unverified":
        raise SystemExit(
            f"{slug}: contract curve source is a lane-generated BTC input not verified "
            "against the TSR regeneration assumptions; refusing to install it"
        )
    source_kind, source_path, source_curves = _source(slug, contract)
    source_label = str(canonical.get("source_label") or source_kind)
    target = out or (lane / "data" / "model_input_bundle_tsr")
    mode = str(contract.get("mode") or "merge_into_lane_base")
    expected_ids = sorted(int(value) for value in (canonical.get("analysis_unit_ids") or []))

    if mode == "canonical_bundle":
        if canonical.get("curve_bundle_kind") != "bundle":
            raise SystemExit(f"{slug}: canonical_bundle mode requires a bundle source")
        source_dir = Path(source_path)
        source_au = pd.read_csv(source_dir / "au_table.csv")
        ids = sorted(int(value) for value in source_au["au_id"])
        if len(ids) != int(canonical.get("analysis_units") or -1) or ids != expected_ids:
            raise SystemExit(f"{slug}: contract bundle analysis units do not match the contract")
        if target.exists():
            shutil.rmtree(target)
        target.mkdir(parents=True, exist_ok=True)
        for name in ("au_table.csv", "curve_table.csv", "curve_points_table.csv"):
            shutil.copy2(source_dir / name, target / name)
        merged = pd.read_csv(target / "curve_points_table.csv")
        max_y = float(merged["y"].max())
        if max_y >= BRIDGE_MAX_Y:
            raise SystemExit(f"{slug}: output still carries the forbidden high curve")
        analysis_units = len(ids)
        replaced_curves = int(2 * len(ids))
        base_au = source_au
    else:
        base = lane / "data" / "model_input_bundle"
        if not (base / "au_table.csv").is_file():
            raise SystemExit(f"{slug}: missing base model-input bundle at {base}")
        base_au = pd.read_csv(base / "au_table.csv")
        base_ids = sorted(int(value) for value in base_au["au_id"])
        if expected_ids and base_ids != expected_ids:
            raise SystemExit(
                f"{slug}: lane analysis units differ from the contract; refusing to substitute"
            )
        base_points = pd.read_csv(base / "curve_points_table.csv")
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
                f"{slug}: contract source {source_label} does not cover analysis units {sorted(set(missing))}"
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
        analysis_units = len(base_au)
        replaced_curves = len(replacements)

    payload = {
        "slug": slug,
        "contract": contracts.contract_path(slug, contracts_dir or CONTRACTS).name,
        "mode": mode,
        "source": {
            "kind": source_label,
            "path": _display_path(Path(source_path)),
        },
        "analysis_units": int(analysis_units),
        "replaced_curves": int(replaced_curves),
        "max_curve_y": round(max_y, 1),
        "target": _display_path(target),
        "curve_points_sha256": _sha256(target / "curve_points_table.csv"),
        "curve_source": {
            "type": "true_batch_tipsy",
            "bundle": f"fresh-tsa-portal/full-builds/{slug}/data/model_input_bundle_tsr",
            "known_valid_source": source_label,
            "source_path": _display_path(Path(source_path)),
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
