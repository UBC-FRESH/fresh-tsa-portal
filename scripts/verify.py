#!/usr/bin/env python3
"""Verify the catalog, all 37 instances, and the portal routes."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from portal.app import app

CATALOG = ROOT / "data" / "catalog" / "tsa_catalog.json"
_CONSISTENT = ROOT.parent / "tsa-instances-consistent"
_DEFAULT_INSTANCES = _CONSISTENT if _CONSISTENT.is_dir() else ROOT / "instances"
INSTANCES = Path(os.environ.get("TSA_INSTANCES_ROOT", _DEFAULT_INSTANCES))


def main() -> int:
    payload = json.loads(CATALOG.read_text(encoding="utf-8"))
    rows = payload["tsas"]
    client = TestClient(app)
    failures: list[str] = []
    print(
        f"{'code':>4}  {'TSA':22}  {'tier':>9}  {'blocks':>8}  {'scheduled m3':>15}  "
        f"{'FHOPS rows':>10}  {'page':>4}  {'frag':>4}"
    )
    for row in rows:
        slug = row["slug"]
        root = INSTANCES / slug
        instance_path = root / "instance.json"
        if not instance_path.exists():
            failures.append(f"{slug}: missing instance.json")
            print(f"{row['tsa_code']:>4}  {row['tsa_name'][:22]:22}  MISSING")
            continue
        instance = json.loads(instance_path.read_text(encoding="utf-8"))
        checks = [
            root / "ws4" / "build" / "compiled" / "manifest.json",
            root / "ws4" / "runs" / "screening" / "account_values.csv",
            root / "fhops" / "scenario.yaml",
            root / "fhops" / "heur_solution.csv",
            root / "fhops" / "summary.json",
        ]
        for path in checks:
            if not path.exists():
                failures.append(f"{slug}: missing {path.relative_to(root)}")
        page = client.get(f"/tsa/{slug}")
        frag = client.get(f"/tsa/{slug}/fragments.geojson")
        if page.status_code != 200:
            failures.append(f"{slug}: page {page.status_code}")
        if frag.status_code != 200:
            failures.append(f"{slug}: fragments {frag.status_code}")
        print(
            f"{row['tsa_code']:>4}  {row['tsa_name'][:22]:22}  "
            f"{instance.get('model_status','screening'):>9}  "
            f"{instance['grid']['blocks']:>8}  "
            f"{instance['ws4']['scheduled_volume_m3']:>15,.0f}  "
            f"{(instance.get('fhops') or {}).get('solution_rows', 0):>10}  "
            f"{page.status_code:>4}  {frag.status_code:>4}"
        )
    health = client.get("/api/health")
    tiers: dict[str, int] = {}
    for row in rows:
        status = json.loads(
            (INSTANCES / row["slug"] / "instance.json").read_text(encoding="utf-8")
        ).get("model_status", "screening")
        tiers[status] = tiers.get(status, 0) + 1
    print()
    print(f"catalog: {payload['tsa_count']} TSAs, {payload['aac_total_m3']:,} m3/yr")
    print(
        "tiers: "
        + ", ".join(f"{count} {status}" for status, count in sorted(tiers.items()))
    )
    print(f"health: {health.status_code} {health.json()}")
    if failures:
        print(f"FAIL ({len(failures)} issues)")
        for failure in failures:
            print(" -", failure)
        return 1
    print("OK: all 37 instances and portal routes verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
