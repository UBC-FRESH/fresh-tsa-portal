#!/usr/bin/env python3
"""Rerun the 200-year base-case simulation for rebuilt BTC instances.

The rebuild pass records a seed schedule; this script takes that schedule and
runs the full 200-year simulation against the installed dataset, then records
the simulated total and period ratios in the provenance manifest.
"""

from __future__ import annotations

import argparse
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PORTAL = ROOT / "fresh-tsa-portal"
INSTANCES = ROOT / "tsa-instances-consistent"
AUDIT = PORTAL / "data/tsr/instance_provenance_audit.csv"
HARVEST_ACCOUNT = "product.HarvestedVolume.managed.Total.CC"
DEFAULT_TIERS = (
    "btc_young_au",
    "btc_calibrated",
    "btc_existing_managed",
    "btc_managed_natural",
)


def simulate(slug: str, tier: str) -> dict:
    root = INSTANCES / slug
    dataset = root / "ws4/build/compiled-btc"
    manifest_path = root / "provenance/instance_provenance.json"
    if not dataset.is_dir() or not manifest_path.is_file():
        return {"slug": slug, "tier": tier, "status": "missing_dataset"}
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    base = manifest.get("base_case", {})
    summary_rel = base.get("summary", "ws4/runs/base_case_btc/summary.json")
    summary_path = root / summary_rel
    if not summary_path.is_file():
        return {"slug": slug, "tier": tier, "status": "missing_summary"}
    run_dir = summary_path.parent
    schedule = run_dir / "schedule.csv"
    if not schedule.is_file():
        return {"slug": slug, "tier": tier, "status": "missing_schedule"}
    sim_dir = run_dir / "simulation"
    log_path = Path(f"/tmp/simulate_{slug}.log")
    result = subprocess.run(
        [
            "ws4", "simulate",
            "--dataset", str(dataset),
            "--schedule", str(schedule),
            "--years", "200",
            "--out", str(sim_dir),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    log_path.write_text(result.stdout + result.stderr, encoding="utf-8")
    if result.returncode != 0:
        return {"slug": slug, "tier": tier, "status": "failed_simulate", "log": str(log_path)}

    values_path = sim_dir / "account_values.csv"
    if not values_path.is_file():
        return {"slug": slug, "tier": tier, "status": "missing_account_values"}
    values = pd.read_csv(values_path)
    harvest = (
        values[values["account"] == HARVEST_ACCOUNT]
        .groupby("offset")["value"]
        .sum()
        .sort_index()
    )
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    period_years = int(summary.get("period_years", 10))
    period = harvest.groupby(harvest.index // period_years).sum()
    targets = [float(value) for value in summary.get("target_m3_per_year", [])]
    realized = [
        float(period.get(index, 0.0)) / period_years for index in range(len(targets))
    ]
    ratios = [
        realized[index] / targets[index] if targets[index] else 0.0
        for index in range(len(targets))
    ]
    simulated_total = round(float(period.sum()), 3)

    base["simulated_total_m3"] = simulated_total
    base["min_period_ratio"] = round(min(ratios), 4) if ratios else None
    base["max_period_ratio"] = round(max(ratios), 4) if ratios else None
    base["simulation_feasible"] = bool(
        ratios and min(ratios) >= 0.95 and max(ratios) <= 1.05
    )
    base["simulation_periods"] = len(ratios)
    base["simulation"] = str(sim_dir.relative_to(root))
    manifest["base_case"] = base
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return {
        "slug": slug,
        "tier": tier,
        "status": "ok",
        "simulated_m3": simulated_total,
        "scheduled_m3": base.get("scheduled_total_m3"),
        "target_m3": base.get("target_m3"),
        "min_ratio": base.get("min_period_ratio"),
        "max_ratio": base.get("max_period_ratio"),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tsas", nargs="*", default=None)
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--tiers", nargs="*", default=list(DEFAULT_TIERS))
    parser.add_argument("--out", type=Path, default=Path("/tmp/btc_simulations.json"))
    args = parser.parse_args(argv)
    audit = pd.read_csv(AUDIT)
    selected = audit[audit["quality_tier"].isin(args.tiers)]
    if args.tsas:
        selected = selected[selected["slug"].str.split("-").str[-1].isin(args.tsas)]
    rows = [
        (str(row.slug), str(row.quality_tier))
        for row in selected.sort_values("tsa_code").itertuples()
    ]
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        results = list(pool.map(lambda item: simulate(*item), rows))
    args.out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    frame = pd.DataFrame(results)
    print(frame.to_string(index=False))
    print(
        json.dumps(
            {"counts": frame["status"].value_counts().to_dict(), "total": len(frame)},
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
