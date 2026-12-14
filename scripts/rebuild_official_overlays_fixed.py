#!/usr/bin/env python3
"""Rebuild FAIB official overlays with the corrected RETENTION encoding."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PORTAL = ROOT / "fresh-tsa-portal"
PY = os.environ.get("FEMIC_PYTHON", sys.executable)

DEFAULT_TSAS = [
    "02", "04", "09", "11", "13", "14", "22", "23", "26",
    "29", "30", "31", "40", "41", "44", "45", "48",
]

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--tsas", nargs="*", default=DEFAULT_TSAS)
parser.add_argument("--results", type=Path, default=Path("/tmp/tsa_official_fixed_results.json"))
args = parser.parse_args()
TSAS = [str(value).zfill(2) for value in args.tsas]

results: list[dict[str, object]] = []
for tsa in TSAS:
    slug = f"tsa-{tsa}"
    base = PORTAL / "full-builds" / slug
    summary_path = base / "output" / "patchworks" / "fragments" / "fragments_faib_thlb.summary.json"
    if not summary_path.is_file():
        results.append({"tsa": tsa, "status": "missing-summary"})
        continue
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    aflb = summary["target_aflb_ha"]
    thlb = summary["target_thlb_ha"]
    logs = []
    commands = [
        [
            PY, str(PORTAL / "scripts" / "apply_faib_thlb.py"),
            "--instance-root", str(base),
            "--thlb", str(ROOT / "spatial-thlb" / f"tsa{tsa}" / f"tsa{tsa}_thlb.gdb"),
            "--thlb-layer", f"tsa{tsa}_thlb",
            "--fragments", str(base / "output/patchworks/fragments/fragments.shp"),
            "--out", str(base / "output/patchworks/fragments/fragments_faib_thlb.parquet"),
            "--target-aflb-ha", str(aflb),
            "--target-thlb-ha", str(thlb),
        ],
        [
            "ws4", "build",
            "--xml", str(base / "output/patchworks/forestmodel.xml"),
            "--fragments", str(base / "output/patchworks/fragments/fragments_faib_thlb.parquet"),
            "--out", str(base / "ws4/build/compiled_official_fixed"),
        ],
        ["ws4", "validate", "--dataset", str(base / "ws4/build/compiled_official_fixed")],
        [
            PY, str(PORTAL / "scripts" / "build_profile_schedule.py"),
            "--dataset", str(base / "ws4/build/compiled_official_fixed"),
            "--profile", str(ROOT / "tsa-instances-consistent" / slug / "ws4/targets/base_case_profile.csv"),
            "--out", str(base / "ws4/build/compiled_official_fixed/base_case_seed.csv"),
            "--summary", str(base / "ws4/build/compiled_official_fixed/base_case_seed.summary.json"),
            "--period-years", "10",
        ],
    ]
    ok = True
    for command in commands:
        proc = subprocess.run(command, capture_output=True, text=True, check=False)
        logs.append(f"$ {' '.join(command)}\n{proc.stdout[-800:]}{proc.stderr[-800:]}")
        if proc.returncode != 0:
            ok = False
            break
    seed_path = base / "ws4/build/compiled_official_fixed/base_case_seed.summary.json"
    seed = json.loads(seed_path.read_text(encoding="utf-8")) if seed_path.is_file() else {}
    results.append(
        {
            "tsa": tsa,
            "status": "ok" if ok else "failed",
            "target": seed.get("profile_total_m3"),
            "scheduled": seed.get("scheduled_total_m3"),
            "feasible": seed.get("feasible"),
        }
    )
    print(json.dumps(results[-1]), flush=True)

args.results.write_text(json.dumps(results, indent=2) + "\n")
