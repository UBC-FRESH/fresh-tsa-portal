#!/usr/bin/env python3
"""Import a locally built full FEMIC/WS4 instance into the portal contract.

Use this after the full pipeline (VRI → FEMIC → VDYP → TIPSY → Patchworks →
WS4) has produced ``<source>/ws4/build/compiled`` for a TSA.

The instance's harvest series is the base-case run the workflow produced, given
with ``--run``. The script no longer invents one: a diagnostic sample schedule
is written only when ``--allow-diagnostic-schedule`` is passed, and the 8-block
FHOPS pilot only when ``--with-fhops-pilot`` is passed. An instance that carries
a placeholder is a decision someone made, and it says so in its record.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

import geopandas as gpd
import pandas as pd
import shapely

ROOT = Path(__file__).resolve().parents[1]
INSTANCES = Path(os.environ.get("TSA_INSTANCES_ROOT", ROOT / "instances"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from build_screening_instance import _write_fhops
from promote_full_instances import _full_map, _parse_run, _run, _sample_schedule




def _drop_inherited_acl(path: Path) -> None:
    """Clear an ACL the filesystem handed the file this import wrote.

    git-annex copies a file into its object store with ``cp -p``, which fails on
    a file that carries an ACL the destination cannot hold. The import writes
    these files, so it clears the inherited ACL before anything is saved.
    """

    setfacl = shutil.which("setfacl")
    if setfacl is None or not path.exists():
        return
    subprocess.run([setfacl, "-R", "-b", str(path)], capture_output=True, text=True)


def _unlink_if_present(path: Path) -> None:
    """Remove an existing file or symlink before replacing it in the bundle."""

    if path.is_symlink() or path.exists():
        path.unlink()


def _workspace_relative(path: Path) -> str:
    """Return a path relative to the workspace when it lies inside it."""

    workspace = ROOT.parent
    try:
        return str(path.resolve().relative_to(workspace))
    except ValueError:
        return path.name


def _land_base(instance: dict, overlay_summary: Path | None) -> dict | None:
    """Return the land base this build produced.

    An instance that keeps the land base of a previous build says nothing about
    the land base of the dataset it now pins, so the overlay summary the
    workflow wrote is the only source.
    """

    if overlay_summary is None:
        previous = instance.get("reconstructed_land_base")
        if previous:
            raise SystemExit(
                "the instance carries the land base of a previous build; pass "
                "--overlay-summary with the summary the THLB overlay wrote"
            )
        return None
    overlay = json.loads(overlay_summary.read_text(encoding="utf-8"))
    land_base = {
        "aflb_ha": overlay.get("allocated_aflb_ha"),
        "thlb_ha": overlay.get("allocated_thlb_ha"),
        "method": overlay.get("method"),
        "spatial_overlay_source": overlay.get("thlb_source"),
        "thlb_layer": overlay.get("thlb_layer"),
        "source_aflb_ha": overlay.get("faib_aflb_ha"),
        "source_thlb_ha": overlay.get("faib_thlb_ha"),
        "coverage_of_the_layer": overlay.get("coverage_of_the_layer"),
        "fragments": overlay.get("fragments"),
        "rows": overlay.get("rows"),
        "blocks_without_source_geometry": overlay.get("blocks_without_source_geometry"),
    }
    if overlay.get("calibration"):
        land_base["calibration"] = overlay["calibration"]
    return land_base


def import_built(
    slug: str,
    source_root: Path,
    dataset_name: str = "compiled",
    schedule_path: Path | None = None,
    schedule_summary: Path | None = None,
    run: Path | None = None,
    allow_diagnostic_schedule: bool = False,
    with_fhops_pilot: bool = False,
    geometry: Path | None = None,
    allow_missing_geometry: bool = False,
    stand_geometry: Path | None = None,
    allow_boundary_map: bool = False,
    overlay_summary: Path | None = None,
    curve_provenance: Path | None = None,
) -> dict[str, object]:
    source_root = source_root.resolve()
    dataset = source_root / "ws4" / "build" / dataset_name
    if not (dataset / "manifest.json").exists():
        raise SystemExit(f"missing compiled WS4 dataset: {dataset}")
    root = INSTANCES / slug
    if not root.exists():
        raise SystemExit(f"missing portal instance: {root}")
    instance_path = root / "instance.json"
    instance = json.loads(instance_path.read_text(encoding="utf-8"))
    backup = root / "instance.screening.json"
    if not backup.exists():
        shutil.copy2(instance_path, backup)

    blocks = pd.read_parquet(dataset / "blocks.parquet").drop_duplicates("block_id")
    fragments = pd.read_parquet(dataset / "fragments.parquet")
    aac = float(instance["aac_m3"])
    ws4_root = root / "ws4"
    schedules = ws4_root / "schedules"
    schedules.mkdir(parents=True, exist_ok=True)

    empty = schedules / "empty.csv"
    _unlink_if_present(empty)
    pd.DataFrame(columns=["block_id", "treatment", "offset"]).to_csv(empty, index=False)
    standing_dir = ws4_root / "runs" / "full_standing"
    _run(
        ["ws4", "simulate", "--dataset", str(dataset), "--schedule", str(empty), "--years", "1", "--out", str(standing_dir)],
        cwd=root,
        log_path=root / "build.log",
    )
    imported_run = None
    if run is not None:
        run = run.resolve()
        run_schedule = run / "schedule.csv"
        run_summary = run / "summary.json"
        if not run_schedule.is_file() or not run_summary.is_file():
            raise SystemExit(f"the run {run} has no schedule.csv or summary.json")
        schedule = pd.read_csv(run_schedule)
        schedule_name = "base_case.csv"
        optimized = True
        schedule_path_out = schedules / schedule_name
        _unlink_if_present(schedule_path_out)
        schedule.to_csv(schedule_path_out, index=False)
        summary = json.loads(run_summary.read_text(encoding="utf-8"))
        # the run itself is copied into the instance, so the record can point at it
        imported_run = ws4_root / "runs" / "base_case_tsr"
        if imported_run.exists():
            shutil.rmtree(imported_run)
        shutil.copytree(run, imported_run)
        _drop_inherited_acl(imported_run)
        harvest_dir = imported_run
    elif schedule_path is not None:
        schedule = pd.read_csv(schedule_path)
        schedule_name = "optimized.csv"
        optimized = True
        schedule_path_out = schedules / schedule_name
        _unlink_if_present(schedule_path_out)
        schedule.to_csv(schedule_path_out, index=False)
        harvest_dir = ws4_root / "runs" / "full_harvest"
        _run(
            ["ws4", "simulate", "--dataset", str(dataset), "--schedule", str(schedule_path_out), "--years", "100", "--out", str(harvest_dir)],
            cwd=root,
            log_path=root / "build.log",
        )
        summary = _parse_run(harvest_dir)
    elif allow_diagnostic_schedule:
        schedule = _sample_schedule(dataset, aac)
        schedule_name = "full_sample.csv"
        optimized = False
        schedule_path_out = schedules / schedule_name
        _unlink_if_present(schedule_path_out)
        schedule.to_csv(schedule_path_out, index=False)
        harvest_dir = ws4_root / "runs" / "full_harvest"
        _run(
            ["ws4", "simulate", "--dataset", str(dataset), "--schedule", str(schedule_path_out), "--years", "100", "--out", str(harvest_dir)],
            cwd=root,
            log_path=root / "build.log",
        )
        summary = _parse_run(harvest_dir)
    else:
        raise SystemExit(
            "no harvest series: pass --run with the base-case run the workflow "
            "produced, or --allow-diagnostic-schedule to import a diagnostic "
            "sample schedule on purpose"
        )
    standing = _parse_run(standing_dir).get("standing_volume_m3")
    summary["standing_volume_m3"] = standing
    summary["scheduled_blocks"] = int(schedule["block_id"].nunique())
    _unlink_if_present(ws4_root / "summary.json")
    (ws4_root / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    schedule_payload: dict[str, object] = {}
    if schedule_summary is not None and schedule_summary.exists():
        _unlink_if_present(ws4_root / "schedule_summary.json")
        shutil.copy2(schedule_summary, ws4_root / "schedule_summary.json")
        schedule_payload = json.loads(schedule_summary.read_text(encoding="utf-8"))

    # the compiled dataset is copied into the instance, so the record points at a
    # dataset that is really there and the instance does not depend on the lane
    target = ws4_root / "build" / dataset_name
    if target.resolve() != dataset.resolve():
        if target.exists():
            shutil.rmtree(target)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(dataset, target)
        _drop_inherited_acl(target)
    link = ws4_root / "build" / "compiled-full"
    link.parent.mkdir(parents=True, exist_ok=True)
    if link.is_symlink() or link.is_file():
        link.unlink()
    elif link.is_dir():
        shutil.rmtree(link)
    link.symlink_to(os.path.relpath(target, link.parent))

    geometry_root = ws4_root / "geometry"
    if geometry is not None:
        geometry = geometry.resolve()
        if not geometry.is_file():
            raise SystemExit(f"the geometry {geometry} does not exist")
        geometry_root.mkdir(parents=True, exist_ok=True)
        geometry_target = geometry_root / "blocks.geojson"
        if geometry_target.is_symlink() or geometry_target.exists():
            geometry_target.unlink()
        shutil.copy2(geometry, geometry_target)
        _drop_inherited_acl(geometry_target)
    elif not allow_missing_geometry:
        raise SystemExit(
            "no block geometry: pass --geometry with the centroids the workflow "
            "wrote, or --allow-missing-geometry to publish an instance that "
            "cannot place its blocks"
        )

    fhops_summary = None
    if with_fhops_pilot:
        fhops_fragments = fragments.groupby("block_id", as_index=False)["area_ha"].sum().rename(
            columns={"block_id": "BLOCK", "area_ha": "AREA_HA"}
        )
        fhops_summary = _write_fhops(root, schedule, fhops_fragments)
    fragments_path = source_root / "output" / "patchworks" / "fragments" / "fragments_clipped.shp"
    map_source: dict[str, object] = {"geometry": None, "fragments": fragments_path}
    boundary_map = True
    if stand_geometry is not None:
        stand_geometry = stand_geometry.resolve()
        if not stand_geometry.is_file():
            raise SystemExit(f"the stand geometry {stand_geometry} does not exist")
        mapping = pd.read_parquet(stand_geometry)
        dataset_fragments = pd.read_parquet(dataset / "fragments.parquet")
        frame = dataset_fragments.merge(mapping, left_on="block_id", right_on="BLOCK", how="inner")
        map_frame = gpd.GeoDataFrame(
            {
                "block_id": frame["block_id"].astype(int),
                "area_ha": frame["area_ha"].astype(float),
                "age": frame["age"].astype(int),
            },
            geometry=shapely.from_wkb(frame["geometry_wkb"].to_numpy()),
            crs="EPSG:3005",
        )
        map_path = ws4_root / "fragments_map_source.gpkg"
        _unlink_if_present(map_path)
        map_frame.to_file(map_path, layer="fragments", driver="GPKG")
        _drop_inherited_acl(map_path)
        map_source = {"geometry": None, "fragments": map_path}
        boundary_map = False
    elif not fragments_path.is_file():
        if not allow_boundary_map:
            raise SystemExit(
                "no fragments map: the lane has no "
                "output/patchworks/fragments/fragments_clipped.shp, so the instance "
                "map would fall back to the TSA boundary. Pass --stand-geometry with "
                "the overlay's stand geometry, or --allow-boundary-map to publish a "
                "boundary map on purpose"
            )
    map_count = _full_map(instance, map_source, ws4_root / "fragments.geojson")

    curve_payload = (
        json.loads(curve_provenance.read_text(encoding="utf-8"))
        if curve_provenance is not None and curve_provenance.is_file()
        else {}
    )
    update: dict[str, object] = {
            "model_status": "full",
            "model_tier": "full",
            "model_note": (
                "Full-pipeline FEMIC/WS4 dataset built locally from public VRI, "
                "VDYP, TIPSY, THLB and Patchworks inputs. "
                + (
                    "Harvest series is the base-case run the workflow produced."
                    if imported_run is not None
                    else (
                        "Harvest series is a volume-paced even-flow schedule."
                        if optimized
                        else "Harvest series is a diagnostic sample schedule."
                    )
                )
                + (
                    " FHOPS is a first-period pilot."
                    if with_fhops_pilot
                    else " The instance carries no FHOPS pilot."
                )
                + (
                    ""
                    if geometry is not None
                    else " The instance carries no block geometry."
                )
            ),
            "grid": {
                "target_cells": None,
                "blocks": len(blocks),
                "cell_area_ha_mean": round(float(blocks["area_ha"].mean()), 3),
                "managed_area_ha": schedule_payload.get("managed_area_ha"),
                "managed_fraction": (
                    round(
                        float(schedule_payload["managed_area_ha"])
                        / float(schedule_payload["area_ha"])
                        if schedule_payload.get("area_ha")
                        else 0.0,
                        4,
                    )
                    if schedule_payload.get("managed_area_ha") is not None
                    else None
                ),
            },
            "ws4": {
                "dataset": f"ws4/build/{dataset_name}",
                "dataset_link": "ws4/build/compiled-full",
                "run": (
                    "ws4/runs/base_case_tsr" if imported_run is not None else "ws4/runs/full_harvest"
                ),
                "summary": (
                    "ws4/runs/base_case_tsr/summary.json"
                    if imported_run is not None
                    else "ws4/summary.json"
                ),
                "schedule": f"ws4/schedules/{schedule_name}",
                "fragments_geojson": "ws4/fragments.geojson",
                "standing_volume_m3": summary.get("standing_volume_m3"),
                "scheduled_volume_m3": (
                    summary.get("scheduled_total_m3")
                    or summary.get("simulated_total_m3")
                    or summary.get("harvested_total_m3")
                ),
                "scheduled_blocks": int(schedule["block_id"].nunique()),
                "map_blocks": map_count,
                "optimized": optimized,
                "harvest_target_m3_per_year": schedule_payload.get("target_m3_per_year"),
                "max_sustainable_m3_per_year": schedule_payload.get(
                    "max_sustainable_m3_per_year"
                ),
                "target_capped": schedule_payload.get("target_capped"),
            },
            "fhops": fhops_summary or {},
            "reconstructed_land_base": _land_base(instance, overlay_summary),
            "geometry": "ws4/geometry/blocks.geojson" if geometry is not None else None,
            "placeholders": {
                "diagnostic_schedule": not optimized,
                "fhops_pilot": bool(with_fhops_pilot),
                "missing_geometry": geometry is None,
                "boundary_map": boundary_map,
            },
            "full_source": _workspace_relative(source_root),
            "promoted_utc": datetime.now(UTC).isoformat(timespec="seconds"),
            "limits": (
                [
                    "Full-pipeline dataset built from public VRI/FEMIC/VDYP/TIPSY inputs.",
                    "THLB split uses the Provincial Proxy THLB; it is not an operational land base.",
                    "Harvest series is a volume-paced even-flow schedule at the current AAC.",
                    "FHOPS is a first-period 120,000 m3 pilot, not a production operating plan.",
                    "Do not use for AAC decisions without a full TSA analysis.",
                ]
                if optimized
                else [
                    "Full-pipeline dataset built from public VRI/FEMIC/VDYP/TIPSY inputs.",
                    "Harvest series is a diagnostic sample schedule, not an optimized AAC plan.",
                    "FHOPS is a first-period 120,000 m3 pilot, not a production operating plan.",
                    "Do not use for AAC decisions without a full TSA analysis.",
                ]
            ),
    }
    if curve_payload.get("curve_source"):
        update["curve_source"] = curve_payload["curve_source"]
    instance.update(update)
    instance_path.write_text(json.dumps(instance, indent=2) + "\n", encoding="utf-8")
    _drop_inherited_acl(instance_path)
    print(
        f"imported {slug}: {len(blocks):,} blocks, "
        f"standing {float(standing or 0):,.0f} m3, "
        f"harvest sample {float(summary.get('harvested_total_m3', 0)):,.0f} m3, "
        f"map {map_count} features"
    )
    return instance


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slug", required=True)
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument(
        "--dataset", default="compiled", help="Dataset directory under ws4/build"
    )
    parser.add_argument(
        "--schedule", type=Path, default=None, help="Optimized schedule CSV"
    )
    parser.add_argument(
        "--schedule-summary",
        type=Path,
        default=None,
        help="Optional schedule summary JSON to copy into the instance",
    )
    parser.add_argument(
        "--run",
        type=Path,
        default=None,
        help="the base-case run directory (schedule.csv and summary.json) to import",
    )
    parser.add_argument(
        "--instances-root",
        type=Path,
        default=None,
        help="the instance bundle to import into; defaults to TSA_INSTANCES_ROOT",
    )
    parser.add_argument(
        "--geometry",
        type=Path,
        default=None,
        help="the block centroids the workflow wrote; copied into the instance",
    )
    parser.add_argument(
        "--allow-missing-geometry",
        action="store_true",
        help="publish an instance that carries no block geometry",
    )
    parser.add_argument(
        "--overlay-summary",
        type=Path,
        default=None,
        help="the summary the THLB overlay wrote; the instance takes its land base from it",
    )
    parser.add_argument(
        "--curve-provenance",
        type=Path,
        default=None,
        help="the known-curve bundle summary; sets the instance curve_source",
    )
    parser.add_argument(
        "--stand-geometry",
        type=Path,
        default=None,
        help="the overlay's stand geometry, used to write the instance map",
    )
    parser.add_argument(
        "--allow-boundary-map",
        action="store_true",
        help="publish a TSA-boundary map when the lane has no fragments",
    )
    parser.add_argument(
        "--allow-diagnostic-schedule",
        action="store_true",
        help="import a diagnostic sample schedule instead of a real run",
    )
    parser.add_argument(
        "--with-fhops-pilot",
        action="store_true",
        help="write the 8-block FHOPS first-period pilot into the instance",
    )
    args = parser.parse_args(argv)
    if args.instances_root is not None:
        global INSTANCES
        INSTANCES = args.instances_root.resolve()
    import_built(
        args.slug,
        args.source_root,
        dataset_name=args.dataset,
        schedule_path=args.schedule,
        schedule_summary=args.schedule_summary,
        run=args.run,
        allow_diagnostic_schedule=args.allow_diagnostic_schedule,
        with_fhops_pilot=args.with_fhops_pilot,
        geometry=args.geometry,
        allow_missing_geometry=args.allow_missing_geometry,
        stand_geometry=args.stand_geometry,
        allow_boundary_map=args.allow_boundary_map,
        overlay_summary=args.overlay_summary,
        curve_provenance=args.curve_provenance,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
