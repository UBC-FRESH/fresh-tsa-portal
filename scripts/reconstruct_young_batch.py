#!/usr/bin/env python3
"""Run the age 1-29 reconstruction for every BTC-capable full build."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PORTAL = ROOT / "fresh-tsa-portal"
PY = os.environ.get("FEMIC_PYTHON", sys.executable)
REPORT = Path("/tmp/btc_batch_report.json")
OUT = Path("/tmp/young_batch_report.json")


def reconstruct(slug: str) -> dict:
    code = slug.split("-")[1]
    root = PORTAL / "full-builds" / slug
    out = root / "data" / "vri_vclr1p_checkpoint7_young.feather"
    if out.is_file():
        return {"slug": slug, "status": "exists", "output": str(out)}
    thlb = ROOT / "spatial-thlb" / f"tsa{code}" / f"tsa{code}_thlb.gdb"
    if not thlb.exists():
        return {"slug": slug, "status": "missing_thlb", "thlb": str(thlb)}
    result = subprocess.run(
        [
            PY, str(PORTAL / "scripts" / "reconstruct_young_nearest.py"),
            "--instance-root", str(root),
            "--thlb", str(thlb),
            "--thlb-layer", f"tsa{code}_thlb",
            "--tsa-code", code,
        ],
        capture_output=True, text=True, check=False,
    )
    Path(f"/tmp/young_{slug}.log").write_text(result.stdout + result.stderr, encoding="utf-8")
    return {
        "slug": slug,
        "status": "ok" if result.returncode == 0 else "failed",
        "output": str(out) if out.is_file() else None,
    }


def main() -> int:
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    slugs = [row["slug"] for row in report if row.get("status") == "ok"]
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(reconstruct, slugs))
    OUT.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    from collections import Counter
    print(json.dumps({"counts": Counter(r["status"] for r in results), "total": len(results)}, indent=2))
    for row in results:
        if row["status"] != "ok":
            print(row)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
