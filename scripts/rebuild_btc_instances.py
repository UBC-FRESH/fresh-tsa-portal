#!/usr/bin/env python3
"""Rebuild TSA instances on the BTC curve path.

For each TSA with a BTC output and an AU-assigned checkpoint7:

1. integrate the BTC output into ``data/model_input_bundle_btc``;
2. export Patchworks with that bundle and checkpoint7;
3. apply the official FAIB THLB at the instance's published AFLB/THLB;
4. build and validate the WS4 dataset;
5. seed the published base-case profile and simulate it.

The age 1-29 cohort is the next stage; this script deliberately records the
young-cohort count so the remaining gap is visible in the report.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

ROOT = Path("/srv/shared-data/gep/ws4")
PORTAL = ROOT / "fresh-tsa-portal"
BUILDS = PORTAL / "full-builds"
INSTANCES = ROOT / "tsa-instances-consistent"
PY = "/home/gep/.venv/bin/python"


def run(command: list[str], cwd: Path, log: Path) -> int:
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, check=False)
    log.write_text(result.stdout + result.stderr, encoding="utf-8")
    return result.returncode


def rebuild(slug: str) -> dict:
    code = slug.split("-")[1]
    root = BUILDS / slug
    data = root / "data"
    btc = data / f"04_output-{slug}_btc.csv"
    if not btc.is_file():
        return {"slug": slug, "status": "missing_btc"}
    checkpoint = data / "vri_vclr1p_checkpoint7.feather"
    if not checkpoint.is_file():
        return {"slug": slug, "status": "missing_checkpoint7"}
    instance = json.loads((INSTANCES / slug / "instance.json").read_text(encoding="utf-8"))
    land = instance.get("reconstructed_land_base", {})
    aflb = float(land.get("aflb_ha") or 0)
    thlb = float(land.get("thlb_ha") or 0)
    if not aflb or not thlb:
        return {"slug": slug, "status": "missing_landbase_targets"}

    steps: list[tuple[str, list[str], Path]] = [
        (
            "integrate",
            [PY, str(PORTAL / "scripts" / "integrate_btc_bundle.py"),
             "--instance-root", str(root), "--btc-output", str(btc)],
            Path(f"/tmp/btc_rebuild_{slug}_integrate.log"),
        ),
        (
            "export",
            [PY, "-m", "femic", "export", "patchworks", "--instance-root", ".",
             "--tsa", code, "--bundle-dir", "data/model_input_bundle_btc",
             "--checkpoint", "data/vri_vclr1p_checkpoint7_young.feather"
             if (data / "vri_vclr1p_checkpoint7_young.feather").is_file()
             else "data/vri_vclr1p_checkpoint7.feather",
             "--output-dir", "output/patchworks_btc",
             "--ifm-mode", "legacy_binary", "--ifm-threshold", "-1"],
            Path(f"/tmp/btc_rebuild_{slug}_export.log"),
        ),
        (
            "faib",
            [PY, str(PORTAL / "scripts" / "apply_faib_thlb.py"), "--instance-root", ".",
             "--thlb", str(ROOT / "spatial-thlb" / f"tsa{code}" / f"tsa{code}_thlb.gdb"),
             "--thlb-layer", f"tsa{code}_thlb",
             "--fragments", "output/patchworks_btc/fragments/fragments.shp",
             "--out", "output/patchworks_btc/fragments/fragments_faib_thlb.parquet",
             "--target-aflb-ha", str(aflb), "--target-thlb-ha", str(thlb)],
            Path(f"/tmp/btc_rebuild_{slug}_faib.log"),
        ),
        (
            "build",
            ["ws4", "build", "--xml", "output/patchworks_btc/forestmodel.xml",
             "--fragments", "output/patchworks_btc/fragments/fragments_faib_thlb.parquet",
             "--out", "ws4/build/compiled_btc"],
            Path(f"/tmp/btc_rebuild_{slug}_build.log"),
        ),
        (
            "validate",
            ["ws4", "validate", "--dataset", "ws4/build/compiled_btc"],
            Path(f"/tmp/btc_rebuild_{slug}_validate.log"),
        ),
    ]
    for name, command, log in steps:
        if run(command, root, log) != 0:
            return {"slug": slug, "status": f"failed_{name}", "log": str(log)}

    run_dir = INSTANCES / slug / "ws4" / "runs" / "base_case_btc"
    run_dir.mkdir(parents=True, exist_ok=True)
    schedule = run_dir / "schedule.csv"
    summary_path = run_dir / "summary.json"
    if run(
        [PY, str(PORTAL / "scripts" / "build_profile_schedule.py"),
         "--dataset", str(root / "ws4/build/compiled_btc"),
         "--profile", str(INSTANCES / slug / "ws4/targets/base_case_profile.csv"),
         "--out", str(schedule), "--summary", str(summary_path),
         "--period-years", "10"],
        ROOT,
        Path(f"/tmp/btc_rebuild_{slug}_seed.log"),
    ) != 0:
        return {"slug": slug, "status": "failed_seed"}
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    sim_dir = run_dir / "simulation"
    if run(
        ["ws4", "simulate", "--dataset", str(root / "ws4/build/compiled_btc"),
         "--schedule", str(schedule), "--years", "200", "--out", str(sim_dir)],
        ROOT,
        Path(f"/tmp/btc_rebuild_{slug}_simulate.log"),
    ) != 0:
        return {"slug": slug, "status": "failed_simulate"}

    values = pd.read_csv(sim_dir / "account_values.csv")
    harvest = (
        values[values["account"] == "product.HarvestedVolume.managed.Total.CC"]
        .groupby("offset")["value"].sum().sort_index()
    )
    period = harvest.groupby(harvest.index // 10).sum()
    targets = summary["target_m3_per_year"]
    realized = [float(period.get(index, 0.0)) / 10 for index in range(len(targets))]
    ratios = [realized[i] / targets[i] if targets[i] else 0 for i in range(len(targets))]
    blocks = pd.read_parquet(root / "ws4/build/compiled_btc/blocks.parquet")
    tracks = pd.read_parquet(root / "ws4/build/compiled_btc/tracks.parquet")
    managed = set(tracks[tracks["name"].str.contains("IFM(managed)", regex=False)]["track_id"].astype(int))
    managed_blocks = blocks[blocks["track_id"].isin(managed)]
    young = float(managed_blocks.loc[managed_blocks["offset"] < 30, "area_ha"].sum())
    return {
        "slug": slug,
        "status": "ok",
        "target_m3": summary["profile_total_m3"],
        "scheduled_m3": summary["scheduled_total_m3"],
        "simulated_m3": round(float(period.sum()), 3),
        "feasible": summary["feasible"],
        "min_ratio": round(min(ratios), 4),
        "max_ratio": round(max(ratios), 4),
        "young_ha": round(young, 1),
        "young_pct": round(100 * young / managed_blocks["area_ha"].sum(), 2)
        if managed_blocks["area_ha"].sum()
        else 0.0,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tsas", nargs="*", default=None)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--out", type=Path, default=Path("/tmp/btc_rebuild_report.json"))
    args = parser.parse_args(argv)
    report = json.loads(Path("/tmp/btc_batch_report.json").read_text(encoding="utf-8"))
    slugs = [
        row["slug"]
        for row in report
        if row.get("status") == "ok" and (not args.tsas or row["slug"].split("-")[1] in args.tsas)
    ]
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        results = list(pool.map(rebuild, slugs))
    args.out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(pd.DataFrame(results).to_string(index=False))
    print(json.dumps({"counts": pd.Series([r["status"] for r in results]).value_counts().to_dict()}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
