#!/usr/bin/env python3
"""Build real DRA/FTEN road graphs for the industrial TSA bundles.

For each TSA the pipeline is:

1. cache the BC WFS source layers in ``/tmp/tsaNN_road_source``;
2. run the fresh-road builder over the TSA boundary, with the 40 blocks as
   demand/linkage points and no mill filter;
3. attach the real graph, a 10 km potential lattice, block spurs, and bundle
   facility destinations to the bundle and regenerate the WS4 route accounts;
4. fall back to a potential-only lattice when the TSA-wide builder finds no
   DRA/FTEN road.

Usage:
    python scripts/build_real_road_batch.py --tsas 01,02,03
    python scripts/build_real_road_batch.py --remaining
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FRESH = ROOT.parent / "fresh-road/examples/tsa23_c5_network"
PRODUCT_CODE = {"SAW": "LBR", "PLY": "PLY", "OSB": "OSB", "PAP": "PLP"}


def _bundle_tsas() -> list[int]:
    tsas = []
    for path in sorted((ROOT / "scenarios/industrial").glob("tsa-[0-9][0-9]")):
        code = path.name.split("-")[1]
        if code in {"23", "27"}:
            continue
        tsas.append(int(code))
    return tsas


def _already_real(tsa: int) -> bool:
    summary = ROOT / "scenarios/industrial" / f"tsa-{tsa:02d}" / "summary.json"
    if not summary.is_file():
        return False
    try:
        payload = json.loads(summary.read_text())
    except (OSError, json.JSONDecodeError):
        return False
    return "DRA/FTEN" in str(payload.get("road_source", "")) or "potential-only" in str(
        payload.get("road_source", "")
    )


def _write_blocks(bundle: Path, path: Path) -> None:
    blocks = pd.read_csv(bundle / "blocks.csv")
    frame = gpd.GeoDataFrame(
        blocks,
        geometry=gpd.points_from_xy(blocks.x, blocks.y),
        crs=3005,
    )
    frame["geometry"] = frame.geometry.buffer(200)
    # The 40 blocks are the demand/linkage sample, not the road AOI.  Add the
    # TSA boundary as block_id=-1 so the DRA/FTEN fetch and graph cover the
    # whole TSA; attach_real_tsa_roads only creates spurs for the real blocks.
    code = bundle.name.split("-")[1]
    boundary = gpd.read_file(ROOT / "data/catalog/tsa_boundaries.geojson").to_crs(3005)
    boundary = boundary[
        boundary["tsa_code"].astype(str).str.zfill(2) == code
    ].copy()
    boundary["block_id"] = -1
    boundary["area_ha"] = boundary.geometry.area / 10000.0
    combined = pd.concat(
        [
            frame[["block_id", "area_ha", "geometry"]],
            boundary[["block_id", "area_ha", "geometry"]],
        ],
        ignore_index=True,
    )
    combined = gpd.GeoDataFrame(combined, geometry="geometry", crs=3005)
    combined.to_file(path, driver="GPKG", layer="blocks")


def _write_mills(bundle: Path, path: Path) -> None:
    facilities = pd.read_csv(bundle / "facilities.csv").dropna(subset=["lat", "lon"])
    facilities = facilities.copy()
    facilities["MILL_ID"] = facilities.get("numeric_id", facilities["facility"]).astype(str)
    facilities["PRODUCT_CODE"] = (
        facilities["facility_class"].map(PRODUCT_CODE).fillna("LBR")
    )
    facilities["COMPANY_NAME"] = facilities.get("bc_company", facilities["facility"]).fillna(
        "CLEWs mill"
    )
    facilities["STATUS"] = "Op"
    mills = gpd.GeoDataFrame(
        facilities,
        geometry=gpd.points_from_xy(facilities.lon, facilities.lat),
        crs="EPSG:4326",
    ).to_crs(3005)
    mills.to_file(path, driver="GPKG", layer="mills")


def _run(command: list[str]) -> bool:
    result = subprocess.run(command, check=False)
    return result.returncode == 0


def build_one(tsa: int, force: bool) -> dict:
    bundle = ROOT / "scenarios/industrial" / f"tsa-{tsa:02d}"
    if not (bundle / "blocks.csv").is_file():
        return {"tsa": tsa, "status": "no bundle"}
    if not force and _already_real(tsa):
        return {"tsa": tsa, "status": "already real"}

    blocks_gpkg = Path(f"/tmp/tsa{tsa:02d}_blocks.gpkg")
    _write_blocks(bundle, blocks_gpkg)
    source = Path(f"/tmp/tsa{tsa:02d}_road_source")
    if not (source / "dra_roads.gpkg").is_file():
        _run(
            [
                sys.executable,
                str(FRESH / "fetch_public_data.py"),
                "--blocks",
                str(blocks_gpkg),
                "--out-dir",
                str(source),
            ]
        )
    # Prefer the WFS operating-mill layer, which is what the road builder uses
    # for access buffers.  If the WFS layer is missing (some northern TSAs),
    # write the bundle's CLEWs mill set as the destination fallback.
    if not (source / "mills.gpkg").is_file():
        _write_mills(bundle, source / "mills.gpkg")

    fixture = Path(f"/tmp/tsa{tsa:02d}_c5")
    built = (fixture / "route_fixture" / "segments.csv").is_file()
    if force or not built:
        built = _run(
            [
                sys.executable,
                str(FRESH / "build_network.py"),
                "--blocks",
                str(blocks_gpkg),
                "--source-dir",
                str(source),
                "--out-dir",
                str(fixture),
                "--grid-spacing",
                "1000000",
                "--max-mill-distance",
                "100000",
                "--skip-mill-connection",
                "--no-grid",
            ]
        ) and (fixture / "route_fixture" / "segments.csv").is_file()

    if built:
        attached = _run(
            [
                sys.executable,
                str(ROOT / "scripts/attach_real_tsa_roads.py"),
                "--tsa",
                str(tsa),
                "--fixture",
                str(fixture),
                "--facility-destinations",
            ]
        )
        return {"tsa": tsa, "status": "attached" if attached else "attach failed"}

    # No DRA/FTEN road near the blocks: build a connected potential-only lattice.
    potential = Path(f"/tmp/tsa{tsa:02d}_potential")
    if force:
        subprocess.run(["rm", "-rf", str(potential)], check=False)
    if not (potential / "route_fixture" / "segments.csv").is_file():
        if not _run(
            [
                sys.executable,
                str(ROOT / "scripts/build_potential_fixture.py"),
                "--tsa",
                str(tsa),
                "--out",
                str(potential),
            ]
        ):
            return {"tsa": tsa, "status": "potential fixture failed"}
    attached = _run(
        [
            sys.executable,
            str(ROOT / "scripts/attach_real_tsa_roads.py"),
            "--tsa",
            str(tsa),
            "--fixture",
            str(potential),
            "--skip-lattice",
        ]
    )
    return {"tsa": tsa, "status": "potential-only" if attached else "attach failed"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tsas", help="Comma-separated TSA codes.")
    parser.add_argument(
        "--remaining",
        action="store_true",
        help="All generic bundles without a real-road summary.",
    )
    parser.add_argument("--force", action="store_true", help="Rebuild existing bundles.")
    args = parser.parse_args()

    if args.tsas:
        tsas = [int(item) for item in args.tsas.split(",") if item.strip()]
    elif args.remaining:
        tsas = [tsa for tsa in _bundle_tsas() if args.force or not _already_real(tsa)]
    else:
        tsas = [tsa for tsa in _bundle_tsas() if not _already_real(tsa)]

    results = []
    for tsa in tsas:
        result = build_one(tsa, args.force)
        results.append(result)
        print(json.dumps(result), flush=True)
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
