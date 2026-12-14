#!/usr/bin/env python3
"""Install BTC(+young) rebuild datasets into the consistent instance ledger.

The rebuilt dataset lives in ``full-builds/<slug>/ws4/build/compiled_btc``.
This script copies it to ``tsa-instances-consistent/<slug>/ws4/build/compiled-btc``,
points the instance at the ``base_case_btc`` run, and records the honest quality
tier and base-case result. It never marks a nearest-neighbour AU rebuild as
TSR-faithful; only TSA 07 keeps that tier.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PORTAL = ROOT / "fresh-tsa-portal"
INSTANCES = ROOT / "tsa-instances-consistent"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--tier", default="btc_young_au")
    parser.add_argument(
        "--review-reason",
        default=(
            "BTC curves and the age 1-29 cohort are present; the young cohort is assigned "
            "to the model universe's BEC/species/SI AU. The base is the block-level "
            "official model universe, and the FAIB overlay encodes retention as a "
            "managed/unmanaged area split. Base case feasibility is recorded, not "
            "promoted to validated."
        ),
    )
    args = parser.parse_args(argv)
    report = json.loads(args.report.read_text(encoding="utf-8"))
    installed = []
    for row in report:
        if row.get("status") != "ok":
            continue
        slug = row["slug"]
        source = PORTAL / "full-builds" / slug / "ws4/build/compiled_btc"
        target = INSTANCES / slug / "ws4/build/compiled-btc"
        if not (source / "blocks.parquet").is_file():
            installed.append({"slug": slug, "status": "missing_dataset"})
            continue
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(source, target)
        blocks = pd.read_parquet(target / "blocks.parquet")
        block_count = len(blocks)
        area = round(float(blocks["area_ha"].sum()), 1)

        run_summary_path = INSTANCES / slug / "ws4/runs/base_case_btc/summary.json"
        run_summary = (
            json.loads(run_summary_path.read_text(encoding="utf-8"))
            if run_summary_path.is_file()
            else {}
        )
        scheduled_blocks = run_summary.get("scheduled_blocks")

        instance_path = INSTANCES / slug / "instance.json"
        instance = json.loads(instance_path.read_text(encoding="utf-8"))
        instance["model_status"] = "full"
        instance["ws4"] = {
            **(instance.get("ws4") or {}),
            "dataset": "ws4/build/compiled-btc",
            "dataset_link": "ws4/build/compiled-btc",
            "run": "ws4/runs/base_case_btc",
            "summary": "ws4/runs/base_case_btc/summary.json",
            "schedule": "ws4/runs/base_case_btc/schedule.csv",
            "scheduled_volume_m3": row.get("scheduled_m3"),
            "scheduled_blocks": scheduled_blocks,
            "optimized": True,
        }
        instance["grid"] = {
            **(instance.get("grid") or {}),
            "blocks": block_count,
            "managed_area_ha": instance.get("reconstructed_land_base", {}).get("thlb_ha"),
        }
        instance["curve_source"] = {
            "type": "true_batch_tipsy",
            "bundle": f"full-builds/{slug}/data/model_input_bundle_btc",
        }
        instance["provenance_manifest"] = "provenance/instance_provenance.json"
        instance_path.write_text(json.dumps(instance, indent=2) + "\n", encoding="utf-8")

        provenance_path = INSTANCES / slug / "provenance/instance_provenance.json"
        manifest = json.loads(provenance_path.read_text(encoding="utf-8"))
        manifest["quality_tier"] = args.tier
        manifest["base_case_status"] = "review"
        manifest["review_reason"] = args.review_reason
        manifest["build"] = {
            "dataset": "ws4/build/compiled-btc",
            "blocks": block_count,
            "model_area_ha": area,
            "validation": "provenance/dataset_validation.txt",
        }
        manifest["base_case"] = {
            "target_m3": row.get("target_m3"),
            "scheduled_total_m3": row.get("scheduled_m3"),
            "simulated_total_m3": row.get("simulated_m3"),
            "scheduled_blocks": scheduled_blocks,
            "feasible": row.get("feasible"),
            "min_period_ratio": row.get("min_ratio"),
            "max_period_ratio": row.get("max_ratio"),
            "summary": "ws4/runs/base_case_btc/summary.json",
        }
        manifest["age_structure"] = {
            "young_ha": row.get("young_ha"),
            "young_pct": row.get("young_pct"),
        }
        manifest["residuals"] = [
            "Young cohort AU assignment uses the model universe's BEC/species/SI AU, not a separate TSR existing-managed 500-series AU where the TSR defines one.",
            "The FAIB overlay encodes retention as a managed/unmanaged area split, so track names show RETENTION(0)/1 rather than the continuous stand retention.",
            "The base case is the seed schedule; the 200-year simulation was not rerun for the corrected young AU assignment.",
            "The base case is a minimum-only harvest profile; feasibility does not imply TSR-faithful yields.",
        ]
        provenance_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

        validation = subprocess.run(
            ["ws4", "validate", "--dataset", str(target)],
            capture_output=True,
            text=True,
            check=False,
        )
        (INSTANCES / slug / "provenance/dataset_validation.txt").write_text(
            validation.stdout + validation.stderr, encoding="utf-8"
        )
        installed.append(
            {
                "slug": slug,
                "status": "installed",
                "blocks": block_count,
                "area_ha": area,
                "feasible": row.get("feasible"),
                "valid": validation.returncode == 0,
            }
        )
        print(json.dumps(installed[-1]), flush=True)
    Path("/tmp/btc_promotion_report.json").write_text(
        json.dumps(installed, indent=2) + "\n", encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
