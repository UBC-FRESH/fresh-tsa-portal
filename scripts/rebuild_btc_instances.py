#!/usr/bin/env python3
"""Rebuild TSA instances on the BTC curve path.

For each TSA with a BTC output and an AU-assigned checkpoint7:

1. run the BatchTIPSY lane through ``fresh_tipsy.btc``, which prepares the
   input, runs the model, validates its output, and integrates it into
   ``data/model_input_bundle_btc``;
2. export Patchworks with that bundle and checkpoint7;
3. apply the official FAIB THLB at the instance's published AFLB/THLB;
4. build and validate the WS4 dataset;
5. seed the published base-case profile and simulate it.

The age 1-29 cohort is the next stage; this script deliberately records the
young-cohort count so the remaining gap is visible in the report.
"""

from __future__ import annotations

import os
import sys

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
PY = os.environ.get("FEMIC_PYTHON", sys.executable)


def run(command: list[str], cwd: Path, log: Path) -> int:
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, check=False)
    log.write_text(result.stdout + result.stderr, encoding="utf-8")
    return result.returncode


def rebuild(slug: str, skip_simulate: bool = False) -> dict:
    code = slug.split("-")[1]
    root = BUILDS / slug
    data = root / "data"
    raw_input = data / f"03_input-{code}.csv"
    if not raw_input.is_file():
        return {"slug": slug, "status": "missing_btc_input"}
    checkpoint = data / "vri_vclr1p_checkpoint7.feather"
    for candidate in (
        data / "vri_vclr1p_checkpoint7_young_au.feather",
        data / "vri_vclr1p_checkpoint7_young.feather",
    ):
        if candidate.is_file():
            checkpoint = candidate
            break
    if not checkpoint.is_file():
        return {"slug": slug, "status": "missing_checkpoint7"}

    official_candidates = [
        ROOT / f"tsa{code}-tsr-instance/output/tsa{code}_model_universe_official.gpkg",
        ROOT / f"tsa{code}-tsr-instance/output/tsa{code}_model_universe_spatial.gpkg",
    ]
    official = next((path for path in official_candidates if path.is_file()), None)
    combined = data / "vri_combined_universe.feather"
    export_checkpoint = combined if official is not None else checkpoint
    ifm_source = "THLB_FACT" if official is not None else None
    checkpoint_rel = export_checkpoint.relative_to(root)
    instance = json.loads((INSTANCES / slug / "instance.json").read_text(encoding="utf-8"))
    land = instance.get("reconstructed_land_base", {})
    aflb = float(land.get("aflb_ha") or 0)
    thlb = float(land.get("thlb_ha") or 0)
    if not aflb or not thlb:
        return {"slug": slug, "status": "missing_landbase_targets"}
    faib_layer_path = ROOT / "spatial-thlb" / f"tsa{code}" / f"tsa{code}_faib.gpkg"
    if faib_layer_path.is_file():
        thlb_source = faib_layer_path
        thlb_layer = f"tsa{code}_faib"
    else:
        thlb_source = ROOT / "spatial-thlb" / f"tsa{code}" / f"tsa{code}_thlb.gdb"
        thlb_layer = f"tsa{code}_thlb"

    steps: list[tuple[str, list[str], Path]] = []
    if official is not None:
        steps.append(
            (
                "combine",
                [PY, str(PORTAL / "scripts" / "build_combined_universe.py"),
                 "--universe", str(official),
                 "--young-checkpoint", str(checkpoint),
                 "--au-table", str(INSTANCES / slug / "provenance/model_input_bundle/au_table.csv"),
                 "--tsa-code", code, "--out", str(combined)]
                + (
                    ["--age-vri", str(data / "vri_vclr1p_checkpoint1.feather")]
                    if (data / "vri_vclr1p_checkpoint1.feather").is_file()
                    else []
                )
                + (
                    [
                        "--age-source",
                        str(INSTANCES / slug / "ws4/build/compiled-reconstructed/blocks.parquet"),
                    ]
                    if (
                        INSTANCES / slug / "ws4/build/compiled-reconstructed/blocks.parquet"
                    ).is_file()
                    else []
                ),
                Path(f"/tmp/btc_rebuild_{slug}_combine.log"),
            )
        )
    steps.extend(
        [
            (
                "lane",
                [PY, str(PORTAL / "scripts" / "rebuild_tsr_btc_lane.py"),
                 "--codes", code, "--lane", "btc"],
                Path(f"/tmp/btc_rebuild_{slug}_lane.log"),
            ),
            (
                "export",
                [PY, "-m", "femic", "export", "patchworks", "--instance-root", ".",
                 "--tsa", code, "--bundle-dir", "data/model_input_bundle_btc",
                 "--checkpoint", str(checkpoint_rel),
                 "--output-dir", "output/patchworks_btc"]
                + (["--ifm-source-col", ifm_source] if ifm_source else []),
                Path(f"/tmp/btc_rebuild_{slug}_export.log"),
            ),
        ]
    )
    steps.extend(
        [
        (
            "faib",
            [PY, str(PORTAL / "scripts" / "apply_faib_thlb.py"), "--instance-root", ".",
             "--thlb", str(thlb_source),
             "--thlb-layer", thlb_layer,
             "--fragments",
             str(combined.relative_to(root)) if official is not None
             else "output/patchworks_btc/fragments/fragments.shp",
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
    )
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
    if skip_simulate:
        realized = [float(value) for value in summary.get("achieved_m3_per_year", [])]
        targets = [float(value) for value in summary.get("target_m3_per_year", [])]
        ratios = [
            realized[index] / targets[index] if targets[index] else 0
            for index in range(min(len(realized), len(targets)))
        ]
        simulated_m3 = round(float(summary["scheduled_total_m3"]), 3)
    else:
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
        simulated_m3 = round(float(period.sum()), 3)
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
        "simulated_m3": simulated_m3,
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
    parser.add_argument("--skip-simulate", action="store_true")
    parser.add_argument("--out", type=Path, default=Path("/tmp/btc_rebuild_report.json"))
    args = parser.parse_args(argv)
    report = json.loads(Path("/tmp/btc_batch_report.json").read_text(encoding="utf-8"))
    slugs = [
        row["slug"]
        for row in report
        if row.get("status") == "ok" and (not args.tsas or row["slug"].split("-")[1] in args.tsas)
    ]
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        results = list(
            pool.map(lambda slug: rebuild(slug, skip_simulate=args.skip_simulate), slugs)
        )
    args.out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(pd.DataFrame(results).to_string(index=False))
    print(json.dumps({"counts": pd.Series([r["status"] for r in results]).value_counts().to_dict()}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
