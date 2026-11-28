#!/usr/bin/env python3
"""Give archive-promoted instances an even-flow optimized schedule.

The ten archive instances keep their lab WS4 datasets (and therefore their
existing land-base assumptions), but their original schedules are diagnostic
samples. This script builds a volume-paced even-flow schedule on the existing
dataset, simulates it, rewrites the local run summary, and rebuilds the FHOPS
first-period pilot.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INSTANCES = Path(os.environ.get("TSA_INSTANCES_ROOT", ROOT / "instances"))
sys.path.insert(0, str(ROOT / "scripts"))

from build_screening_instance import _write_fhops
from promote_full_instances import _parse_run, _run


def _dataset(instance: dict[str, object], root: Path) -> Path:
    raw = Path(str(instance["ws4"]["dataset"]))
    return raw if raw.is_absolute() else root / raw


def optimize(slug: str) -> dict[str, object]:
    root = INSTANCES / slug
    instance_path = root / "instance.json"
    instance = json.loads(instance_path.read_text(encoding="utf-8"))
    dataset = _dataset(instance, root)
    if not (dataset / "manifest.json").exists():
        raise RuntimeError(f"missing dataset: {dataset}")
    aac = float(instance["aac_m3"])
    ws4 = root / "ws4"
    schedules = ws4 / "schedules"
    schedules.mkdir(parents=True, exist_ok=True)
    schedule = schedules / "optimized.csv"
    schedule_summary = schedules / "optimized.summary.json"

    subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "build_greedy_schedule.py"),
            "--dataset",
            str(dataset),
            "--aac",
            str(aac),
            "--out",
            str(schedule),
            "--summary",
            str(schedule_summary),
        ],
        check=True,
    )

    empty = schedules / "empty.csv"
    pd.DataFrame(columns=["block_id", "treatment", "offset"]).to_csv(empty, index=False)
    standing_dir = ws4 / "runs" / "full_standing"
    harvest_dir = ws4 / "runs" / "full_harvest"
    _run(
        ["ws4", "simulate", "--dataset", str(dataset), "--schedule", str(empty), "--years", "1", "--out", str(standing_dir)],
        cwd=root,
        log_path=root / "build.log",
    )
    _run(
        ["ws4", "simulate", "--dataset", str(dataset), "--schedule", str(schedule), "--years", "100", "--out", str(harvest_dir)],
        cwd=root,
        log_path=root / "build.log",
    )
    summary = _parse_run(harvest_dir)
    summary["standing_volume_m3"] = _parse_run(standing_dir).get("standing_volume_m3")
    schedule_frame = pd.read_csv(schedule)
    summary["scheduled_blocks"] = int(schedule_frame["block_id"].nunique())
    (ws4 / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    shutil.copy2(schedule_summary, ws4 / "schedule_summary.json")
    payload = json.loads(schedule_summary.read_text(encoding="utf-8"))

    fragments = pd.read_parquet(dataset / "fragments.parquet")
    fhops_fragments = (
        fragments.groupby("block_id", as_index=False)["area_ha"]
        .sum()
        .rename(columns={"block_id": "BLOCK", "area_ha": "AREA_HA"})
    )
    fhops_summary = _write_fhops(root, schedule_frame, fhops_fragments)

    local_dataset = not Path(str(instance["ws4"].get("dataset", ""))).is_absolute()
    instance["ws4"].update(
        {
            "run": "ws4/runs/full_harvest",
            "summary": "ws4/summary.json",
            "schedule": "ws4/schedules/optimized.csv",
            "standing_volume_m3": summary.get("standing_volume_m3"),
            "scheduled_volume_m3": summary.get("harvested_total_m3"),
            "scheduled_blocks": summary["scheduled_blocks"],
            "optimized": True,
            "harvest_target_m3_per_year": payload.get("target_m3_per_year"),
            "max_sustainable_m3_per_year": payload.get("max_sustainable_m3_per_year"),
            "target_capped": payload.get("target_capped"),
            "inventory_floor": payload.get("inventory_floor"),
        }
    )
    instance["grid"]["managed_area_ha"] = payload.get("managed_area_ha")
    area = payload.get("area_ha")
    instance["grid"]["managed_fraction"] = (
        round(float(payload["managed_area_ha"]) / float(area), 4)
        if area and payload.get("managed_area_ha") is not None
        else None
    )
    instance["fhops"] = fhops_summary
    if local_dataset:
        instance["model_note"] = (
            "Full-pipeline FEMIC/WS4 dataset split by the Provincial Proxy THLB, "
            "with a 100-year volume-paced even-flow schedule at the current AAC. "
            "The schedule retains a managed inventory floor and is not a spatial "
            "optimization."
        )
        instance["limits"] = [
            "Full-pipeline dataset built from public VRI/FEMIC/VDYP/TIPSY inputs.",
            "THLB split uses the Provincial Proxy THLB; it is not an operational land base.",
            "Harvest series is a volume-paced even-flow schedule at the current AAC.",
            "FHOPS is a first-period 120,000 m3 pilot, not a production operating plan.",
            "Do not use for AAC decisions without a full TSA analysis.",
        ]
    else:
        instance["model_note"] = (
            "Archive full FEMIC/WS4 dataset with a volume-paced even-flow schedule "
            "set at the current AAC over 100 years. The dataset retains its original "
            "lab land-base assumptions; the 27 new builds use the Proxy THLB."
        )
        instance["limits"] = [
            "Full archive FEMIC/WS4 dataset; no Proxy THLB split was applied.",
            "Harvest series is a volume-paced even-flow schedule at the current AAC.",
            "FHOPS is a first-period 120,000 m3 pilot, not a production operating plan.",
            "Do not use for AAC decisions without a full TSA analysis.",
        ]
    instance_path.write_text(json.dumps(instance, indent=2) + "\n", encoding="utf-8")
    return {
        "slug": slug,
        "blocks": instance["grid"]["blocks"],
        "aac_m3": aac,
        "target_m3_per_year": payload.get("target_m3_per_year"),
        "capped": payload.get("target_capped"),
        "feasible": payload.get("feasible"),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", default=None)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)
    wanted = (
        {item.strip() for item in args.only.split(",") if item.strip()}
        if args.only
        else None
    )
    results = []
    for path in sorted(INSTANCES.glob("tsa-*/instance.json")):
        slug = path.parent.name
        instance = json.loads(path.read_text(encoding="utf-8"))
        if instance.get("ws4", {}).get("optimized") and not args.force:
            continue
        if wanted and slug not in wanted:
            continue
        print(f"optimizing {slug}", flush=True)
        results.append(optimize(slug))
        print(f"OPTIMIZED {slug}: {results[-1]}", flush=True)
    print(f"optimized {len(results)} instances")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
