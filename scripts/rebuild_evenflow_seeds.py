#!/usr/bin/env python3
"""Rebuild base-case seeds with transition-aware accounting and audit the band.

Writes each candidate to ``<instance>/ws4/runs/base_case_evenflow_v2`` and
simulates it. A candidate is ``evenflow_ok`` when the seed is feasible and the
realized harvest is within the requested band in every period.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PORTAL = ROOT / "fresh-tsa-portal"
INSTANCES = ROOT / "tsa-instances-consistent"
AUDIT = PORTAL / "data" / "tsr" / "instance_provenance_audit.csv"
PY = os.environ.get("FEMIC_PYTHON", sys.executable)
HORIZON = 200


def audit_one(slug: str, band: float, workroot: Path) -> dict:
    instance_root = INSTANCES / slug
    dataset = instance_root / "ws4" / "build" / "compiled-reconstructed"
    profile = instance_root / "ws4" / "targets" / "base_case_profile.csv"
    run = instance_root / "ws4" / "runs" / "base_case_evenflow_v2"
    run.mkdir(parents=True, exist_ok=True)
    schedule = run / "schedule.csv"
    summary_path = run / "summary.json"
    seed = subprocess.run(
        [
            PY,
            str(PORTAL / "scripts" / "build_profile_schedule.py"),
            "--dataset", str(dataset),
            "--profile", str(profile),
            "--out", str(schedule),
            "--summary", str(summary_path),
            "--period-years", "10",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if seed.returncode != 0:
        return {"slug": slug, "status": "seed_failed", "error": seed.stderr[-400:]}
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    sim_dir = workroot / slug
    sim = subprocess.run(
        [
            "ws4",
            "simulate",
            "--dataset", str(dataset),
            "--schedule", str(schedule),
            "--years", str(HORIZON),
            "--out", str(sim_dir),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if sim.returncode != 0:
        return {"slug": slug, "status": "sim_failed", "error": sim.stderr[-400:]}
    values = pd.read_csv(sim_dir / "account_values.csv")
    harvest = (
        values[values["account"] == "product.HarvestedVolume.managed.Total.CC"]
        .groupby("offset")["value"]
        .sum()
        .sort_index()
    )
    targets = summary["target_m3_per_year"]
    # Schedules may harvest at arbitrary years; aggregate by period bin, not
    # only by offsets divisible by the period width.
    harvest_period = harvest.groupby(harvest.index // 10).sum()
    realized = [float(harvest_period.get(index, 0.0)) / 10 for index in range(len(targets))]
    seed_ratios = [
        realized[index] / targets[index] if targets[index] else 0.0
        for index in range(len(targets))
    ]
    seed_ok = summary["feasible"] and max(seed_ratios) <= 1.0 + band and min(seed_ratios) >= 0.99

    # Evaluate the schedule the instance actually promotes, which may be an
    # optimizer run with arbitrary harvest years rather than a decade seed.
    instance_root = INSTANCES / slug
    instance = json.loads((instance_root / "instance.json").read_text(encoding="utf-8"))
    active_run = instance.get("ws4", {}).get("run")
    active_ratios = []
    active_ok = False
    if active_run:
        active_schedule = instance_root / active_run / "schedule.csv"
        active_sim = workroot / f"{slug}_active"
        active_result = subprocess.run(
            [
                "ws4", "simulate", "--dataset", str(dataset),
                "--schedule", str(active_schedule),
                "--years", str(HORIZON), "--out", str(active_sim),
            ],
            capture_output=True, text=True, check=False,
        )
        if active_result.returncode == 0:
            active_values = pd.read_csv(active_sim / "account_values.csv")
            active_harvest = (
                active_values[active_values["account"] == "product.HarvestedVolume.managed.Total.CC"]
                .groupby("offset")["value"].sum().sort_index()
            )
            active_period = active_harvest.groupby(active_harvest.index // 10).sum()
            active_realized = [
                float(active_period.get(index, 0.0)) / 10 for index in range(len(targets))
            ]
            active_ratios = [
                active_realized[index] / targets[index] if targets[index] else 0.0
                for index in range(len(targets))
            ]
            active_ok = (
                min(active_ratios) >= 0.99 and max(active_ratios) <= 1.0 + band
            )

    status = "active_ok" if active_ok else ("seed_ok" if seed_ok else "infeasible")
    max_ratio = max(seed_ratios)
    min_ratio = min(seed_ratios)
    return {
        "slug": slug,
        "status": status,
        "target_m3": summary["profile_total_m3"],
        "seed_m3": summary["scheduled_total_m3"],
        "sim_m3": round(float(harvest.sum()), 3),
        "max_ratio": round(max_ratio, 4),
        "min_ratio": round(min_ratio, 4),
        "periods_over_band": sum(1 for value in seed_ratios if value > 1.0 + band),
        "periods_under_target": sum(1 for value in seed_ratios if value < 0.99),
        "active_run": str(active_run) if active_run else None,
        "active_ok": active_ok,
        "active_max_ratio": round(max(active_ratios), 4) if active_ratios else None,
        "active_min_ratio": round(min(active_ratios), 4) if active_ratios else None,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--band", type=float, default=0.05)
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--out", type=Path, default=Path("/tmp/evenflow_seed_report.json"))
    args = parser.parse_args(argv)
    audit = pd.read_csv(AUDIT)
    slugs = audit[audit["base_case_status"] == "validated"]["slug"].astype(str).tolist()
    with tempfile.TemporaryDirectory(prefix="evenflow-audit-") as tmp:
        workroot = Path(tmp)
        with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
            rows = list(pool.map(lambda slug: audit_one(slug, args.band, workroot), slugs))
    frame = pd.DataFrame(rows).sort_values("slug")
    args.out.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    print(frame.to_string(index=False))
    counts = frame["status"].value_counts().to_dict()
    print(json.dumps({"counts": counts, "band": args.band, "tsas": len(rows)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
