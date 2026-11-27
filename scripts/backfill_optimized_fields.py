#!/usr/bin/env python3
"""Backfill optimized-schedule metadata into instance JSON files.

Older imports stored the schedule summary only under
``ws4/schedules/optimized.summary.json``. This script copies it to
``ws4/schedule_summary.json`` and fills the managed-area and harvest-target
fields used by the portal.
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTANCES = ROOT / "instances"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", default=None)
    args = parser.parse_args(argv)
    wanted = (
        {item.strip() for item in args.only.split(",") if item.strip()}
        if args.only
        else None
    )
    updated = 0
    for path in sorted(INSTANCES.glob("tsa-*/instance.json")):
        slug = path.parent.name
        if wanted and slug not in wanted:
            continue
        instance = json.loads(path.read_text(encoding="utf-8"))
        if not instance.get("ws4", {}).get("optimized"):
            continue
        summary_path = path.parent / "ws4" / "schedules" / "optimized.summary.json"
        if not summary_path.exists():
            summary_path = path.parent / "ws4" / "schedule_summary.json"
        if not summary_path.exists():
            continue
        payload = json.loads(summary_path.read_text(encoding="utf-8"))
        destination = path.parent / "ws4" / "schedule_summary.json"
        if summary_path.resolve() != destination.resolve():
            shutil.copy2(summary_path, destination)

        grid = instance.setdefault("grid", {})
        grid["managed_area_ha"] = payload.get("managed_area_ha")
        area = payload.get("area_ha")
        grid["managed_fraction"] = (
            round(float(payload["managed_area_ha"]) / float(area), 4)
            if area and payload.get("managed_area_ha") is not None
            else None
        )
        ws4 = instance.setdefault("ws4", {})
        ws4["harvest_target_m3_per_year"] = payload.get("target_m3_per_year")
        ws4["max_sustainable_m3_per_year"] = payload.get("max_sustainable_m3_per_year")
        ws4["target_capped"] = payload.get("target_capped")
        ws4.setdefault("optimized", True)
        path.write_text(json.dumps(instance, indent=2) + "\n", encoding="utf-8")
        updated += 1
        print(f"{slug}: managed={grid['managed_area_ha']} target={ws4['harvest_target_m3_per_year']}")
    print(f"updated {updated} instances")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
