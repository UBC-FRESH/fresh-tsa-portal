#!/usr/bin/env python3
"""Batch-build full TSA instances through the public FEMIC/WS4 pipeline.

For each selected TSA this script:

1. creates a FEMIC instance and AOI;
2. clips full public VRI (or a sample when ``--vri-rows`` is set);
3. runs FEMIC inventory/VDYP, the TIPSY bridge, and post-TIPSY;
4. exports Patchworks, clips to the TSA and Proxy THLB, and builds WS4;
5. imports the compiled dataset into the portal full instance.

The default is full VRI. Use ``--vri-rows N`` only for a deliberate sample.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sqlite3
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import UTC, datetime
from pathlib import Path

import geopandas as gpd
import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parent
CATALOG = ROOT / "data" / "catalog" / "tsa_catalog.json"
BOUNDARIES = ROOT / "data" / "catalog" / "tsa_boundaries.gpkg"
BUILD_ROOT = ROOT / "full-builds"
SHARED_DATA = WORKSPACE / "femic" / "external" / "femic-public-data" / "data"
PROXY_THLB = WORKSPACE / "fresh-community-forests" / "data" / "downloads" / "proxy_thlb" / "provincial_pthlb.gdb"
# The TIPSY database is a licensed install outside this repository, so its
# location comes from the environment rather than from a path in the source.
TIPSY_SOURCE_ENV = "FRESH_TIPSY_SOURCE"
TIPSY_CATALOG = WORKSPACE / "fresh-community-forests" / "data" / "tipsy" / "manifest.json"

VRI_REL = Path("bc/vri/2025/VEG_COMP_LYR_R1_POLY_2025.gdb")
VRI_LAYER = "VEG_COMP_LYR_R1_POLY"
SYMLINKS = (
    Path("bc/tsa/FADM_TSA.gdb"),
    Path("bc/siteprod/Site_Prod_BC.gdb"),
    Path("bc/siteprod/siteprod.tif"),
    Path("bc/siteprod/siteprod.bandmap.json"),
    Path("bc/vri/2025/VEG_COMP_VDYP7_INPUT_POLY_AND_LAYER_2025.gdb"),
    Path("misc.thlb.tif"),
)
SPECIES_OVERRIDES = {
    # Pine
    "JR": "PLI", "P": "PLI", "PA": "PLI", "PJ": "PLI", "PL": "PLI", "PLC": "PLI",
    "PLI": "PLI", "PM": "PLI", "PW": "PLI", "PY": "PLI", "PX": "PLI",
    # Spruce / fir / hemlock / cedar
    "S": "SW", "SB": "SW", "SE": "SW", "SN": "SW", "SS": "SS", "SW": "SW",
    "SX": "SW", "SXE": "SW", "SXL": "SW", "SXW": "SW",
    "B": "FDI", "BA": "FDI", "BB": "FDI", "BG": "FDI", "BL": "SW",
    "BM": "FDI", "BP": "FDI", "FD": "FDI", "FDC": "FDC", "FDI": "FDI",
    "H": "HWI", "HM": "HWI", "HWI": "HWI", "HWC": "HWC", "HW": "HWI",
    "C": "CW", "CW": "CW", "YC": "CW",
    # Hardwoods / other
    "AC": "AT", "ACB": "AT", "ACT": "AT", "AD": "AT", "AT": "AT", "AX": "AT",
    "D": "AT", "E": "AT", "EA": "AT", "EB": "AT", "EE": "AT", "EP": "AT",
    "EW": "AT", "EXP": "AT", "GP": "AT", "M": "AT", "MB": "AT", "MV": "AT",
    "Q": "AT", "V": "AT", "W": "AT", "WA": "AT", "WB": "AT", "WD": "AT",
    "WP": "AT", "WS": "AT",
    # Larch / Douglas-fir / other conifers
    "L": "FDI", "LA": "FDI", "LS": "FDI", "LT": "FDI", "LW": "SW",
    "DR": "DR", "NC": "NC",
}
# Codes that FEMIC's SITEPROD/TIPSY lookup tables do not know. Remap them in the
# clipped VRI so data prep can assign site productivity and TIPSY can find a
# species curve. JR (Rocky Mountain juniper) is proxied to interior pine; U
# (unknown) is cleared.
SPECIES_CODE_FIXES = {"JR": "PLI", "U": None}


def _run(cmd: list[str], *, cwd: Path, log: Path, env: dict[str, str] | None = None) -> None:
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8") as handle:
        handle.write(f"\n$ {' '.join(cmd)}\n")
        handle.flush()
        result = subprocess.run(
            cmd,
            cwd=cwd,
            env={**os.environ, **(env or {})},
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )
        handle.write(result.stdout)
        if result.returncode != 0:
            raise RuntimeError(
                f"command failed ({result.returncode}): {' '.join(cmd)}\n{result.stdout[-5000:]}"
            )


def _symlink(source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.is_symlink() or target.exists():
        return
    target.symlink_to(source)


def _normalize_species_codes(frame: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Apply proxy mappings for codes missing from FEMIC lookup tables."""
    for column in (c for c in frame.columns if str(c).startswith("SPECIES_CD_")):
        frame[column] = frame[column].replace(SPECIES_CODE_FIXES)
    return frame


def _normalize_species_codes_in_gpkg(path: Path, layer: str) -> None:
    """Apply species proxy mappings in place with SQL, avoiding a geometry rewrite."""
    connection = sqlite3.connect(path)
    try:
        # GeoPackage rtree triggers reference these SQL functions on any UPDATE.
        # The attributes we change never touch OBJECTID or Shape, so stubs are safe.
        for name, value in (
            ("ST_IsEmpty", 1),
            ("ST_MinX", 0.0),
            ("ST_MaxX", 0.0),
            ("ST_MinY", 0.0),
            ("ST_MaxY", 0.0),
        ):
            connection.create_function(name, 1, lambda _value, _v=value: _v)
        table = layer.replace('"', '""')
        columns = [
            row[1]
            for row in connection.execute(f'PRAGMA table_info("{table}")')
            if str(row[1]).startswith("SPECIES_CD_")
        ]
        for column in columns:
            quoted = column.replace('"', '""')
            for source, target in SPECIES_CODE_FIXES.items():
                connection.execute(
                    f'UPDATE "{table}" SET "{quoted}" = ? '
                    f'WHERE upper(trim("{quoted}")) = ?',
                    (target, source),
                )
        connection.commit()
    finally:
        connection.close()


def _clip_vri_gdal(
    *,
    vri_gdb: Path,
    bounds: tuple[float, float, float, float],
    out: Path,
) -> None:
    """Extract VRI candidates with GDAL's C++ spatial filter.

    FEMIC applies the exact TSA boundary selection during data prep, so this
    prefilter only needs the bounding box. Materialising millions of provincial
    polygons in geopandas and clipping them is prohibitively slow for large
    northern TSAs; GDAL streams the bbox subset in seconds to minutes.
    """
    from osgeo import gdal

    info = gdal.VectorTranslate(
        str(out),
        str(vri_gdb),
        options=gdal.VectorTranslateOptions(
            format="GPKG",
            layers=[VRI_LAYER],
            layerName=VRI_LAYER,
            spatFilter=tuple(bounds),
            layerCreationOptions=["SPATIAL_INDEX=YES"],
            transactionSize="unlimited",
        ),
    )
    if info is None or not out.exists():
        raise RuntimeError("GDAL VRI extraction failed")


def _clip_vri(
    root: Path,
    aoi: gpd.GeoDataFrame,
    max_rows: int | None,
) -> Path:
    vri_gdb = SHARED_DATA / VRI_REL
    if not vri_gdb.exists():
        raise FileNotFoundError(vri_gdb)
    out = root / "data" / "external" / "bc" / "vri" / "2025" / "VEG_COMP_LYR_R1_POLY_2025.gpkg"
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.unlink()

    if max_rows is None:
        _clip_vri_gdal(vri_gdb=vri_gdb, bounds=tuple(aoi.total_bounds), out=out)
        _normalize_species_codes_in_gpkg(out, VRI_LAYER)
    else:
        vri = gpd.read_file(vri_gdb, layer=VRI_LAYER, bbox=tuple(aoi.total_bounds))
        if vri.empty:
            raise RuntimeError("VRI bbox returned no polygons")
        if len(vri) > max_rows:
            vri = vri.sample(n=max_rows, random_state=42)
        clipped = gpd.clip(vri.to_crs("EPSG:3005"), aoi)
        clipped = clipped[clipped.geometry.area > 0].copy()
        if clipped.empty:
            raise RuntimeError("VRI clip is empty")
        clipped = _normalize_species_codes(clipped)
        clipped.to_file(out, layer=VRI_LAYER, driver="GPKG")

    for relative in SYMLINKS:
        _symlink(SHARED_DATA / relative, root / "data" / "external" / relative)
    return out


def _write_profiles(root: Path, code: str, slug: str, vri_rows: int | None, target_strata: int) -> None:
    config = {
        "selection": {
            "tsa": [code],
            "boundary_path": f"data/source/aoi/{slug}.gpkg",
            "boundary_layer": "aoi",
            "boundary_code": code,
            "strata": [],
            "stratification": {
                "bec_grouping": "zone",
                "species_combo_count": 1,
                "include_tm_species2_for_single": True,
                "top_area_coverage": 0.85,
                "target_nstrata": int(target_strata),
            },
        },
        "modes": {
            "resume": False,
            "dry_run": False,
            "verbose": True,
            "skip_checks": False,
        },
        "source_paths": {
            "vri_rel_candidates": ["bc/vri/2025/VEG_COMP_LYR_R1_POLY_2025.gpkg"],
            "vdyp_input_rel_candidates": [
                "bc/vri/2025/VEG_COMP_VDYP7_INPUT_POLY_AND_LAYER_2025.gdb"
            ],
        },
        "run": {"run_id": f"{slug}_full", "log_dir": "runtime/logs"},
    }
    if vri_rows:
        config["modes"]["debug_rows"] = int(vri_rows)
    (root / "config").mkdir(parents=True, exist_ok=True)
    (root / "config" / f"run_profile.{slug}.yaml").write_text(
        yaml.safe_dump(config, sort_keys=False), encoding="utf-8"
    )

    tipsy = {
        "schema_version": 1,
        "tsa_code": code,
        "species_code_overrides": {},
        "metadata": {
            "source_tsr": [],
            "author": "fresh-tsa-portal",
            "created_utc": datetime.now(UTC).isoformat(timespec="seconds"),
            "notes": "Generic public-data fallback; replace with local TSR/TIPSY evidence for operational use.",
        },
        "defaults": {
            "e": {"OAF2": 0.95, "FIZ": "I", "Regen_Method": "P", "Proportion": 1, "Density": 1200, "Util_DBH_cm": 12.5},
            "f": {"OAF2": 0.95, "FIZ": "I", "Regen_Method": "P", "Proportion": 1, "Density": 1200, "SI_c1": 1.0, "SI_c2": 0.0, "Util_DBH_cm": 12.5},
        },
        "rules": [
            {
                "id": "generic_fallback",
                "when": {},
                "assign": {
                    "e": {"Regen_Delay": 2, "Density": 1200, "Util_DBH_cm": 12.5},
                    "f": {"Regen_Delay": 1, "Density": 1200, "Util_DBH_cm": 12.5},
                },
                "notes": "Generic fallback for a public-data full-pipeline instance.",
            }
        ],
    }
    tipsy_dir = root / "config" / "tipsy"
    tipsy_dir.mkdir(parents=True, exist_ok=True)
    (tipsy_dir / f"tsa{code}.yaml").write_text(
        yaml.safe_dump(tipsy, sort_keys=False), encoding="utf-8"
    )
    (root / "config" / "species_overrides.yaml").write_text(
        yaml.safe_dump({"species_code_overrides": SPECIES_OVERRIDES}, sort_keys=False),
        encoding="utf-8",
    )


def _prepare_clipped_fragments(root: Path, thlb_split: bool, log: Path) -> None:
    frag_dir = root / "output" / "patchworks" / "fragments"
    if thlb_split:
        _run(
            [
                sys.executable,
                str(WORKSPACE / "fresh-community-forests" / "scripts" / "clip_fragments.py"),
                "--instance-root", ".",
            ],
            cwd=root,
            log=log,
        )
        return
    source = frag_dir / "fragments.shp"
    if not source.exists():
        raise FileNotFoundError(source)
    for suffix in (".shp", ".shx", ".dbf", ".prj", ".cpg"):
        src = frag_dir / f"fragments{suffix}"
        dst = frag_dir / f"fragments_clipped{suffix}"
        if src.exists():
            shutil.copy2(src, dst)


def build_one(
    row: dict[str, object],
    *,
    vri_rows: int | None,
    force: bool,
    thlb_split: bool,
    target_strata: int,
    legacy: bool = False,
    instance_root: Path | None = None,
    tipsy_source: Path | None = None,
) -> dict[str, object]:
    slug = str(row["slug"])
    code = str(row["tsa_code"]).zfill(2)
    root = instance_root or BUILD_ROOT / slug
    if root.exists() and force:
        # never delete a lane: it can hold source inputs the driver did not write,
        # such as the published TSR data packages under reference/
        stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        aside = root.with_name(f"{root.name}.superseded-{stamp}")
        root.rename(aside)
        print(f"moved the old lane aside to {aside}", file=sys.stderr)
    root.mkdir(parents=True, exist_ok=True)
    log = root / "build.log"

    if not (root / "config" / "run_profile.case_template.yaml").exists():
        _run(
            ["femic", "instance", "init", "--instance-root", str(root), "--yes", "--no-download-bc-vri"],
            cwd=root,
            log=log,
        )

    aoi_dir = root / "data" / "source" / "aoi"
    aoi_dir.mkdir(parents=True, exist_ok=True)
    if not BOUNDARIES.is_file():
        raise SystemExit(
            f"{BOUNDARIES} is missing; it is built from the public FADM_TSA layer "
            "by `python scripts/build_catalog.py`"
        )
    boundary = gpd.read_file(BOUNDARIES, layer="tsa")
    boundary = boundary[boundary["tsa_code"].astype(str).str.zfill(2) == code]
    if boundary.empty:
        raise RuntimeError(f"no boundary for TSA {code}")
    aoi_path = aoi_dir / f"{slug}.gpkg"
    if not aoi_path.exists():
        boundary.to_file(aoi_path, layer="aoi", driver="GPKG")

    _clip_vri(root, boundary.to_crs("EPSG:3005"), vri_rows)
    _write_profiles(root, code, slug, vri_rows, target_strata)

    env = {"FEMIC_EXTERNAL_DATA_ROOT": str((root / "data" / "external").resolve())}
    _run(
        ["femic", "run", "--instance-root", ".", "--run-config", f"config/run_profile.{slug}.yaml", "--tsa", code],
        cwd=root,
        log=log,
        env=env,
    )
    tipsy_source = tipsy_source or os.environ.get(TIPSY_SOURCE_ENV)
    if not tipsy_source:
        raise RuntimeError(
            f"the TIPSY database is not set: export {TIPSY_SOURCE_ENV} or pass "
            "--tipsy-source"
        )
    _run(
        [
            sys.executable,
            str(WORKSPACE / "fresh-community-forests" / "scripts" / "tipsy_bridge.py"),
            "--instance-root", ".",
            "--tsa", code,
            "--source", str(tipsy_source),
            "--catalog", str(TIPSY_CATALOG),
            "--overrides", "config/species_overrides.yaml",
        ],
        cwd=root,
        log=log,
    )
    _run(
        ["femic", "tsa", "post-tipsy", "--instance-root", ".", "--run-config", f"config/run_profile.{slug}.yaml", "--tsa", code],
        cwd=root,
        log=log,
        env={**env, "FEMIC_ALLOW_STALE_TIPSY_OUTPUT": "1"},
    )
    _run(
        [
            "femic", "export", "patchworks", "--instance-root", ".", "--tsa", code,
            "--bundle-dir", "data/model_input_bundle", "--output-dir", "output/patchworks",
            "--ifm-mode", "legacy_binary", "--ifm-threshold", "-1",
        ],
        cwd=root,
        log=log,
        env=env,
    )
    if thlb_split:
        _run(
            [
                sys.executable,
                str(WORKSPACE / "fresh-community-forests" / "scripts" / "prepare_thlb.py"),
                "--instance-root", ".", "--gdb", str(PROXY_THLB),
            ],
            cwd=root,
            log=log,
        )
    if not legacy:
        # The upstream is the VRI stand universe, the FEMIC run, the TIPSY bridge
        # and the Patchworks export. The THLB overlay, the dataset, the base case,
        # the geometry and the import are stages of the workflow recipe, so the
        # driver stops here instead of compiling a second dataset and importing
        # it into the shared bundle.
        return {"slug": slug, "status": "upstream_built", "root": str(root)}

    _prepare_clipped_fragments(root, thlb_split, log)
    _run(
        ["ws4", "build", "--xml", "output/patchworks/forestmodel.xml", "--fragments", "output/patchworks/fragments/fragments_clipped.shp", "--out", "ws4/build/compiled"],
        cwd=root,
        log=log,
    )
    _run(
        ["python", str(ROOT / "scripts" / "import_built_full_instance.py"), "--slug", slug, "--source-root", str(root), "--run", str(root / "ws4" / "runs" / "base_case_tsr")],
        cwd=ROOT,
        log=log,
    )
    return {"slug": slug, "status": "built", "root": str(root)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", default=None, help="Comma-separated slugs")
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--vri-rows", type=int, default=None, help="Optional VRI sample size")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--thlb-split", action="store_true", help="Run the slower Proxy THLB overlay split")
    parser.add_argument("--strata", type=int, default=8, help="Target FEMIC strata (default: 8)")
    parser.add_argument(
        "--instance-root",
        type=Path,
        default=None,
        help="where the instance is built; defaults to full-builds/<slug>",
    )
    parser.add_argument(
        "--tipsy-source",
        type=Path,
        default=None,
        help=f"the TIPSY database directory; defaults to ${TIPSY_SOURCE_ENV}",
    )
    parser.add_argument(
        "--legacy",
        action="store_true",
        help=(
            "also compile the proxy-THLB dataset and import it into the shared "
            "instance bundle; the workflow recipe does those as its own stages"
        ),
    )
    args = parser.parse_args(argv)
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    rows = catalog["tsas"]
    if args.only:
        wanted = {item.strip() for item in args.only.split(",") if item.strip()}
        rows = [row for row in rows if row["slug"] in wanted]
    if not rows:
        raise SystemExit("no rows selected")
    BUILD_ROOT.mkdir(parents=True, exist_ok=True)
    results = []
    failures = []
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        futures = {pool.submit(build_one, row, vri_rows=args.vri_rows, force=args.force, thlb_split=args.thlb_split, target_strata=args.strata, legacy=args.legacy, instance_root=args.instance_root, tipsy_source=args.tipsy_source): row for row in rows}
        for future in as_completed(futures):
            row = futures[future]
            try:
                result = future.result()
                results.append(result)
                print(f"BUILT {result['slug']} -> {result['root']}", flush=True)
            except Exception as error:  # noqa: BLE001 - batch report
                failures.append({"slug": row["slug"], "error": str(error)})
                print(f"FAILED {row['slug']}: {error}", flush=True)
    manifest = {
        "generated_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "built": results,
        "failed": failures,
    }
    (BUILD_ROOT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Built {len(results)}; failed {len(failures)}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
