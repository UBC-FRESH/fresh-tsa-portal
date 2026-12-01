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

ROOT = Path("/srv/shared-data/gep/ws4")
PORTAL = ROOT / "fresh-tsa-portal"
INSTANCES = ROOT / "tsa-instances-consistent"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, required=True)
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
            "scheduled_blocks": None,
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
        manifest["quality_tier"] = "btc_young_nearest"
        manifest["base_case_status"] = "review"
        manifest["review_reason"] = (
            "BTC curves and the age 1-29 cohort are present, but the young cohort's AU "
            "assignment is nearest-neighbour to the build AU, not the TSR existing-managed "
            "500-series AU. Base case feasibility is recorded, not promoted to validated."
        )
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
            "Young cohort AU assignment is nearest-neighbour, not the TSR 500-series existing-managed AU.",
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
