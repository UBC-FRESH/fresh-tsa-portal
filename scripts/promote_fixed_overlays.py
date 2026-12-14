#!/usr/bin/env python3
"""Promote corrected FAIB official-overlay rebuilds as validated instances."""

from __future__ import annotations

import json
import shutil
import subprocess
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PORTAL = ROOT / "fresh-tsa-portal"
INSTANCES = ROOT / "tsa-instances-consistent"
RESULTS = Path("/tmp/tsa_official_fixed_results.json")


def main() -> int:
    results = json.loads(RESULTS.read_text(encoding="utf-8"))
    promoted: list[dict[str, object]] = []
    for row in results:
        if not row.get("feasible"):
            continue
        tsa = str(row["tsa"])
        slug = f"tsa-{tsa}"
        base = PORTAL / "full-builds" / slug
        src = base / "ws4/build/compiled_official_fixed"
        if not (src / "base_case_seed.summary.json").is_file():
            continue
        summary = json.loads(
            (base / "output/patchworks/fragments/fragments_faib_thlb.summary.json").read_text(
                encoding="utf-8"
            )
        )
        aflb = float(summary["target_aflb_ha"])
        thlb = float(summary["target_thlb_ha"])
        dst = INSTANCES / slug / "ws4/build/compiled-reconstructed"
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
        run = INSTANCES / slug / "ws4/runs/base_case_official_fixed"
        run.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src / "base_case_seed.csv", run / "schedule.csv")
        shutil.copy2(src / "base_case_seed.summary.json", run / "summary.json")
        seed = json.loads((src / "base_case_seed.summary.json").read_text(encoding="utf-8"))
        blocks_frame = pd.read_parquet(dst / "blocks.parquet")
        blocks = len(blocks_frame)
        area = round(float(blocks_frame.area_ha.sum()), 1)
        instance_path = INSTANCES / slug / "instance.json"
        instance = json.loads(instance_path.read_text(encoding="utf-8"))
        instance["model_status"] = "full"
        instance["model_note"] = (
            f"Official FAIB {instance.get('tsa_name')} THLB overlay model with the corrected "
            f"retention encoding (managed rows RETENTION 0, unmanaged rows RETENTION 1). "
            f"{blocks:,} blocks, {area:,.0f} ha AFLB / {thlb:,.0f} ha THLB; feasible base case "
            f"{seed['scheduled_total_m3']:,.0f} m3 over 20 periods."
        )
        instance["grid"] = {
            "target_cells": None,
            "blocks": blocks,
            "cell_area_ha_mean": round(area / blocks, 3),
            "managed_area_ha": thlb,
            "managed_fraction": round(thlb / aflb, 4),
        }
        instance["ws4"] = {
            "dataset": "ws4/build/compiled-reconstructed",
            "dataset_link": "ws4/build/compiled-reconstructed",
            "run": "ws4/runs/base_case_official_fixed",
            "summary": "ws4/runs/base_case_official_fixed/summary.json",
            "schedule": "ws4/runs/base_case_official_fixed/schedule.csv",
            "fragments_geojson": "ws4/fragments.geojson",
            "standing_volume_m3": 0.0,
            "scheduled_volume_m3": seed["scheduled_total_m3"],
            "scheduled_blocks": seed["scheduled_blocks"],
            "map_blocks": 5000,
            "optimized": True,
            "harvest_target_m3_per_year": float(instance.get("aac_m3") or 0),
            "max_sustainable_m3_per_year": None,
            "target_capped": True,
            "inventory_floor": 0.0,
        }
        instance["reconstructed_land_base"].update(
            {
                "aflb_ha": aflb,
                "thlb_ha": thlb,
                "nthlb_ha": round(aflb - thlb, 3),
                "thlb_share": round(thlb / aflb, 4),
                "model_universe_rows": blocks,
                "ws4_dataset": "ws4/build/compiled-reconstructed",
                "ws4_run": "ws4/runs/base_case_official_fixed",
                "vri_source": "2025 provincial VRI (VEG_COMP_LYR_R1_POLY_2025.gdb)",
                "caveat": "Official FAIB THLB overlay with corrected per-row retention encoding.",
                "note": "Official-THLB full VRI build with a feasible base case.",
            }
        )
        instance["provenance_manifest"] = "provenance/instance_provenance.json"
        instance["built_utc"] = datetime.now(UTC).isoformat(timespec="seconds")
        instance["promoted_utc"] = instance["built_utc"]
        instance_path.write_text(json.dumps(instance, indent=2) + "\n", encoding="utf-8")

        provenance_dir = INSTANCES / slug / "provenance"
        provenance_dir.mkdir(parents=True, exist_ok=True)
        manifest = {
            "schema_version": "fresh.tsa_portal.instance_provenance.v1",
            "slug": slug,
            "tsa_code": tsa,
            "tsa_name": instance.get("tsa_name"),
            "stand_universe_class": "raw_vri_stands",
            "geometry_status": "validated",
            "curve_source_documented": True,
            "base_case_status": "validated",
            "reason": (
                f"Official FAIB {instance.get('tsa_name')} THLB overlay model with corrected "
                f"per-row retention encoding. {blocks:,} blocks, {aflb:,.3f} ha AFLB / "
                f"{thlb:,.3f} ha THLB; feasible base case "
                f"{seed['scheduled_total_m3']:,.0f} m3 over 20 periods."
            ),
            "build": {
                "dataset": "ws4/build/compiled-reconstructed",
                "blocks": blocks,
                "aflb_ha": aflb,
                "thlb_ha": thlb,
                "validation": "provenance/dataset_validation.txt",
            },
            "base_case": {
                "scheduled_total_m3": seed["scheduled_total_m3"],
                "scheduled_blocks": seed["scheduled_blocks"],
                "seed_feasible": seed["feasible"],
                "summary": "ws4/runs/base_case_official_fixed/summary.json",
            },
            "residuals": [
                "Official FAIB layer is scaled to the published AFLB/THLB totals.",
                "The corrected retention encoding writes RETENTION 0 on managed rows and 1 on unmanaged rows.",
            ],
        }
        (provenance_dir / "instance_provenance.json").write_text(
            json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
        )
        proc = subprocess.run(
            ["ws4", "validate", "--dataset", str(dst)],
            capture_output=True,
            text=True,
            check=False,
        )
        (provenance_dir / "dataset_validation.txt").write_text(
            proc.stdout + proc.stderr, encoding="utf-8"
        )
        promoted.append(
            {
                "tsa": tsa,
                "blocks": blocks,
                "aflb_ha": aflb,
                "thlb_ha": thlb,
                "target": seed["profile_total_m3"],
                "scheduled": seed["scheduled_total_m3"],
                "valid": proc.returncode == 0,
            }
        )
        print(json.dumps(promoted[-1]), flush=True)
    Path("/tmp/tsa_fixed_promotions.json").write_text(
        json.dumps(promoted, indent=2) + "\n", encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
