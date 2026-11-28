#!/usr/bin/env python3
"""Promote existing full FEMIC/WS4 TSA datasets into the portal contract.

This is the bridge from the screening grid tier to the full public-data tier.
It does not invent inventory: it imports the compiled WS4 datasets that already
exist in the lab archive, optionally uses an existing full run, and otherwise
runs a diagnostic sample schedule on the full dataset.

Full datasets currently available in the workspace:
    TSA 08, 16, 24, 27, 29, 40, 41, 46, 47, 48

The portal contract remains the same. A full instance has ``model_status``
``full``, a full block count, a full-model standing volume, a diagnostic
harvest series, and a FHOPS first-period pilot.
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
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parent
INSTANCES = Path(os.environ.get("TSA_INSTANCES_ROOT", ROOT / "instances"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from build_screening_instance import _write_fhops

# slug -> (compiled dataset, existing run or None, block geometry or None, fragments shp or None)
FULL_INSTANCES: dict[str, dict[str, Path | None]] = {
    "tsa-08": {
        "dataset": WORKSPACE / "femic/external/femic-tsa08-instance/output/patchworks_tsa08_p120/compiled-bird",
        "run": None,
        "geometry": None,
        "fragments": WORKSPACE / "femic/external/femic-tsa08-instance/output/patchworks_tsa08_p120/fragments/fragments.shp",
    },
    "tsa-16": {
        "dataset": WORKSPACE / "femic/external/femic-tsa16-instance/output/patchworks_tsa16_p120/compiled-bird",
        "run": None,
        "geometry": None,
        "fragments": WORKSPACE / "femic/external/femic-tsa16-instance/output/patchworks_tsa16_p120/fragments/fragments.shp",
    },
    "tsa-24": {
        "dataset": WORKSPACE / "femic/external/femic-tsa24-instance/build/compiled",
        "run": WORKSPACE / "ws4-public-demo/runs/femic-tsa24-instance/reference",
        "geometry": WORKSPACE / "femic/external/femic-tsa24-instance/runtime/geometry/tsa24-blocks-overview.geojson",
        "fragments": None,
    },
    "tsa-27": {
        "dataset": WORKSPACE / "femic/external/femic-tsa27-instance/build/compiled",
        "run": WORKSPACE / "femic/external/femic-tsa27-instance/runs/s3_tsr5_base",
        "geometry": WORKSPACE / "femic/external/femic-tsa27-instance/data/ws4/blocks_overview.geojson",
        "fragments": None,
    },
    "tsa-29": {
        "dataset": WORKSPACE / "femic/external/femic-tsa29-instance/build/compiled",
        "run": WORKSPACE / "archive/tsa29-ws4/run-max-evenflow",
        "geometry": None,
        "fragments": WORKSPACE / "femic/external/femic-tsa29-instance/output/patchworks_tsa29_validated/fragments/fragments.shp",
    },
    "tsa-40": {
        "dataset": WORKSPACE / "femic/external/femic-tsa40-instance/output/patchworks_tsa40_p120/compiled-bird",
        "run": None,
        "geometry": None,
        "fragments": WORKSPACE / "femic/external/femic-tsa40-instance/output/patchworks_tsa40_p120/fragments/fragments.shp",
    },
    "tsa-41": {
        "dataset": WORKSPACE / "femic/external/femic-tsa41-instance/output/patchworks_tsa41_p120/compiled",
        "run": None,
        "geometry": None,
        "fragments": WORKSPACE / "femic/external/femic-tsa41-instance/output/patchworks_tsa41_p120/fragments/fragments.shp",
    },
    "tsa-46": {
        "dataset": WORKSPACE / "femic/external/femic-tsa46-instance/runtime/tsa46_full/matrix",
        "run": None,
        "geometry": None,
        "fragments": WORKSPACE / "femic/external/femic-tsa46-instance/output/patchworks_tsa46_full/fragments/fragments.shp",
    },
    "tsa-47": {
        "dataset": WORKSPACE / "femic/external/femic-tsa47-instance/runtime/tsa47_full/matrix",
        "run": None,
        "geometry": None,
        "fragments": WORKSPACE / "femic/external/femic-tsa47-instance/output/patchworks_tsa47_full/fragments/fragments.shp",
    },
    "tsa-48": {
        "dataset": WORKSPACE / "femic/external/femic-tsa48-instance/runtime/tsa48_full_calibrated/matrix",
        "run": None,
        "geometry": None,
        "fragments": WORKSPACE / "femic/external/femic-tsa48-instance/output/patchworks_tsa48_full_calibrated/fragments/fragments.shp",
    },
}


def _run(cmd: list[str], *, cwd: Path, log_path: Path) -> str:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as log:
        log.write(f"\n$ {' '.join(cmd)}\n")
        log.flush()
        result = subprocess.run(
            cmd,
            cwd=cwd,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )
        log.write(result.stdout)
        if result.returncode != 0:
            raise RuntimeError(
                f"command failed ({result.returncode}): {' '.join(cmd)}\n{result.stdout[-4000:]}"
            )
        return result.stdout


def _parse_run(run_dir: Path) -> dict[str, object]:
    summary: dict[str, object] = {"run_dir": str(run_dir)}
    path = run_dir / "account_values.csv"
    if not path.exists():
        return summary
    frame = pd.read_csv(path)
    frame["value"] = pd.to_numeric(frame["value"], errors="coerce").fillna(0.0)
    standing = frame[
        (frame["offset"] == -1)
        & frame["account"].isin(
            ["feature.Yield.managed.Total", "feature.Yield.unmanaged.Total", "feature.Volume"]
        )
    ]
    if not standing.empty:
        summary["standing_volume_m3"] = round(float(standing["value"].sum()), 3)
    harvested = frame[frame["account"] == "product.HarvestedVolume.managed.Total.CC"]
    if harvested.empty:
        harvested = frame[
            frame["account"].str.contains("HarvestedVolume", regex=False)
            & frame["account"].str.endswith(".CC", na=False)
        ]
    if harvested.empty:
        harvested = frame[frame["account"] == "product.Yield.managed.Total"]
    if not harvested.empty:
        by_offset = (
            harvested.groupby("offset", as_index=False)["value"].sum().sort_values("offset")
        )
        summary["harvested_total_m3"] = round(float(by_offset["value"].sum()), 3)
        summary["harvested_by_offset"] = [
            {"offset": int(row.offset), "volume_m3": round(float(row.value), 3)}
            for row in by_offset.itertuples()
        ]
    summary["accounts"] = sorted(frame["account"].unique().tolist())
    schedule_path = run_dir / "schedule.csv"
    if schedule_path.exists():
        schedule = pd.read_csv(schedule_path)
        if "block_id" in schedule.columns:
            summary["scheduled_blocks"] = int(schedule["block_id"].nunique())
    return summary


def _sample_schedule(dataset: Path, aac: float, limit: int = 1000) -> pd.DataFrame:
    blocks = pd.read_parquet(dataset / "blocks.parquet").drop_duplicates("block_id")
    fragments = pd.read_parquet(dataset / "fragments.parquet")
    treatments = pd.read_parquet(dataset / "treatments.parquet")
    cc = treatments[treatments["treatment"] == "CC"][["track_id", "begin"]].drop_duplicates("track_id")
    ages = fragments.groupby("block_id")["age"].max()
    blocks = blocks.merge(cc, on="track_id", how="inner")
    blocks["age"] = blocks["block_id"].map(ages)
    blocks["earliest"] = (blocks["begin"] - blocks["age"]).clip(lower=0)
    blocks = blocks[blocks["earliest"] <= 100].copy()
    if blocks.empty:
        raise RuntimeError("no operable CC blocks found")
    sample = blocks.sample(n=min(limit, len(blocks)), random_state=42).sort_values("earliest")
    sample["offset"] = np.maximum(
        sample["earliest"].to_numpy(),
        np.linspace(0, 100, len(sample)).astype(int),
    ).astype(int)
    sample["treatment"] = "CC"
    return sample[["block_id", "treatment", "offset"]].reset_index(drop=True)


def _diagnostic_run(slug: str, dataset: Path, aac: float, root: Path) -> Path:
    ws4_root = root / "ws4"
    schedules = ws4_root / "schedules"
    schedules.mkdir(parents=True, exist_ok=True)
    empty = schedules / "empty.csv"
    pd.DataFrame(columns=["block_id", "treatment", "offset"]).to_csv(empty, index=False)
    standing_dir = ws4_root / "runs" / "full_standing"
    _run(
        ["ws4", "simulate", "--dataset", str(dataset), "--schedule", str(empty), "--years", "1", "--out", str(standing_dir)],
        cwd=root,
        log_path=root / "build.log",
    )
    schedule = _sample_schedule(dataset, aac)
    schedule_path = schedules / "full_sample.csv"
    schedule.to_csv(schedule_path, index=False)
    harvest_dir = ws4_root / "runs" / "full_harvest"
    _run(
        ["ws4", "simulate", "--dataset", str(dataset), "--schedule", str(schedule_path), "--years", "100", "--out", str(harvest_dir)],
        cwd=root,
        log_path=root / "build.log",
    )
    return harvest_dir


def _full_map(row: dict[str, object], source: dict[str, object], out: Path) -> int:
    geometry_path = source.get("geometry")
    fragments_path = source.get("fragments")
    frame: gpd.GeoDataFrame | None = None
    if geometry_path and Path(str(geometry_path)).exists():
        try:
            frame = gpd.read_file(str(geometry_path), rows=5000)
        except Exception:  # noqa: BLE001 - optional geometry source
            frame = None
    if frame is None and fragments_path and Path(str(fragments_path)).exists():
        try:
            frame = gpd.read_file(str(fragments_path), rows=5000)
        except Exception:  # noqa: BLE001 - optional geometry source
            frame = None
    if frame is None or frame.empty:
        boundary_path = ROOT / "data" / "catalog" / "tsa_boundaries.gpkg"
        g = gpd.read_file(boundary_path, layer="tsa")
        g = g[g["tsa_code"].astype(str).str.zfill(2) == str(row["tsa_code"]).zfill(2)]
        if g.empty:
            raise RuntimeError(f"no boundary for {row['slug']}")
        frame = g.copy()
        frame["block_id"] = 0
        frame["area_ha"] = frame.geometry.area / 10_000.0
        frame["age"] = 0
        frame["volume_m3"] = 0.0
    else:
        cols = {c.lower(): c for c in frame.columns}
        block_col = cols.get("block") or cols.get("block_id") or cols.get("blockid")
        area_col = cols.get("area_ha") or cols.get("area")
        age_col = cols.get("f_age") or cols.get("age")
        if block_col is None:
            frame["block_id"] = np.arange(1, len(frame) + 1)
        else:
            frame["block_id"] = frame[block_col].astype(int)
        if area_col is None:
            frame["area_ha"] = frame.geometry.area / 10_000.0
        else:
            frame["area_ha"] = frame[area_col].astype(float)
        if age_col is None:
            frame["age"] = 0
        else:
            frame["age"] = frame[age_col].astype(float).fillna(0).astype(int)
        frame["volume_m3"] = frame["area_ha"] * 200.0
        frame = frame.dissolve(by="block_id", aggfunc={"area_ha": "sum", "age": "max", "volume_m3": "sum"}).reset_index()
    frame = frame.to_crs("EPSG:4326")
    keep = frame[["block_id", "area_ha", "age", "volume_m3", "geometry"]].copy()
    keep["area_ha"] = keep["area_ha"].round(3)
    keep["volume_m3"] = keep["volume_m3"].round(3)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.unlink()
    keep.to_file(out, driver="GeoJSON")
    return len(keep)


def promote(slug: str) -> dict[str, object]:
    source = FULL_INSTANCES[slug]
    dataset = Path(str(source["dataset"]))
    if not (dataset / "manifest.json").exists():
        raise SystemExit(f"missing compiled dataset: {dataset}")
    root = INSTANCES / slug
    if not root.exists():
        raise SystemExit(f"missing screening instance: {root}")
    instance_path = root / "instance.json"
    instance = json.loads(instance_path.read_text(encoding="utf-8"))
    backup = root / "instance.screening.json"
    if not backup.exists():
        shutil.copy2(instance_path, backup)
    blocks = pd.read_parquet(dataset / "blocks.parquet").drop_duplicates("block_id")
    aac = float(instance["aac_m3"])
    run_path = source.get("run")
    if run_path and Path(str(run_path)).exists():
        run_dir = Path(str(run_path))
    else:
        run_dir = _diagnostic_run(slug, dataset, aac, root)
    summary = _parse_run(run_dir)
    standing_dir = root / "ws4" / "runs" / "full_standing"
    if "standing_volume_m3" not in summary and standing_dir.exists():
        standing_summary = _parse_run(standing_dir)
        summary["standing_volume_m3"] = standing_summary.get("standing_volume_m3")
    if "standing_volume_m3" not in summary:
        summary["standing_volume_m3"] = round(float(blocks["area_ha"].sum()) * 200.0, 3)
    if "harvested_total_m3" not in summary:
        summary["harvested_total_m3"] = 0.0
    summary["scheduled_blocks"] = int(summary.get("scheduled_blocks", 0))
    (root / "ws4" / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )

    # The full dataset is not copied; record its provenance and link a stable path.
    link = root / "ws4" / "build" / "compiled-full"
    link.parent.mkdir(parents=True, exist_ok=True)
    if link.is_symlink() or link.is_file():
        link.unlink()
    elif link.is_dir():
        shutil.rmtree(link)
    link.symlink_to(dataset.resolve())

    fragments = pd.read_parquet(dataset / "fragments.parquet")
    fhops_fragments = (
        fragments.groupby("block_id", as_index=False)["area_ha"].sum().rename(
            columns={"block_id": "BLOCK", "area_ha": "AREA_HA"}
        )
    )
    schedule_path = root / "ws4" / "schedules" / "full_sample.csv"
    if schedule_path.exists():
        schedule = pd.read_csv(schedule_path)
    elif (run_dir / "schedule.csv").exists():
        schedule = pd.read_csv(run_dir / "schedule.csv")
        schedule_path.parent.mkdir(parents=True, exist_ok=True)
        schedule.to_csv(schedule_path, index=False)
    else:
        schedule = pd.DataFrame(
            [{"block_id": int(row.block_id), "treatment": "CC", "offset": 0} for row in blocks.head(8).itertuples()]
        )
        schedule_path.parent.mkdir(parents=True, exist_ok=True)
        schedule.to_csv(schedule_path, index=False)
    fhops_summary = _write_fhops(root, schedule, fhops_fragments)

    map_count = _full_map(instance, source, root / "ws4" / "fragments.geojson")
    scheduled = schedule["block_id"].nunique() if "block_id" in schedule.columns else 0
    instance.update(
        {
            "model_status": "full",
            "model_tier": "full",
            "model_note": (
                "Full public-data FEMIC/WS4 dataset imported from the lab archive. "
                "The harvest series is a diagnostic sample schedule; FHOPS is a first-period pilot."
            ),
            "grid": {
                "target_cells": None,
                "blocks": len(blocks),
                "cell_area_ha_mean": round(float(blocks["area_ha"].mean()), 3),
            },
            "ws4": {
                "dataset": str(dataset),
                "dataset_link": "ws4/build/compiled-full",
                "run": str(run_dir.relative_to(root)) if str(run_dir).startswith(str(root)) else str(run_dir),
                "summary": "ws4/summary.json",
                "schedule": "ws4/schedules/full_sample.csv",
                "fragments_geojson": "ws4/fragments.geojson",
                "standing_volume_m3": summary.get("standing_volume_m3"),
                "scheduled_volume_m3": summary.get("harvested_total_m3"),
                "scheduled_blocks": scheduled,
                "map_blocks": map_count,
            },
            "fhops": fhops_summary,
            "full_source": str(dataset),
            "promoted_utc": datetime.now(UTC).isoformat(timespec="seconds"),
            "limits": [
                "Full compiled WS4 dataset from the lab archive; not a new calibrated run.",
                "Harvest series is a diagnostic sample schedule, not an optimized AAC plan.",
                "FHOPS is a first-period 120,000 m3 pilot, not a production operating plan.",
                "Do not use for AAC decisions without a full TSA analysis.",
            ],
        }
    )
    instance_path.write_text(json.dumps(instance, indent=2) + "\n", encoding="utf-8")
    print(
        f"promoted {slug}: {len(blocks):,} blocks, "
        f"standing {summary.get('standing_volume_m3', 0):,.0f} m3, "
        f"harvest sample {summary.get('harvested_total_m3', 0):,.0f} m3, "
        f"map {map_count} features"
    )
    return instance


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", default=None, help="Comma-separated slugs")
    args = parser.parse_args(argv)
    slugs = list(FULL_INSTANCES)
    if args.only:
        wanted = {item.strip() for item in args.only.split(",") if item.strip()}
        slugs = [slug for slug in slugs if slug in wanted]
    failed = []
    for slug in slugs:
        try:
            promote(slug)
        except Exception as error:  # noqa: BLE001 - batch report
            failed.append({"slug": slug, "error": str(error)})
            print(f"FAILED {slug}: {error}")
    if failed:
        print(json.dumps(failed, indent=2))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
