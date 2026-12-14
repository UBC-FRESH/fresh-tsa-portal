#!/usr/bin/env python3
"""Restore a pre-promotion calibrated WS4 dataset and test it against the current base case."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT / "tsa-instances-consistent"
COMMIT = "9c9b1f5"
PY = os.environ.get("FEMIC_PYTHON", sys.executable)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("tsa")
    args = parser.parse_args()
    tsa = str(args.tsa).zfill(2)
    slug = f"tsa-{tsa}"
    out = Path(f"/tmp/{slug}_old")
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    archive = subprocess.run(
        ["git", "archive", COMMIT, f"{slug}/ws4/build/compiled-reconstructed"],
        cwd=REPO,
        capture_output=True,
        check=False,
    )
    if archive.returncode != 0:
        print("archive failed", archive.stderr.decode()[-300:])
        return 1
    subprocess.run(["tar", "-x", "-C", str(out)], input=archive.stdout, check=True)
    dataset = out / slug / "ws4/build/compiled-reconstructed"
    # Fetch any annex pointer files.
    for path in dataset.glob("*.parquet"):
        if path.stat().st_size < 200:
            key = path.read_text(encoding="utf-8").strip().rsplit("/", 1)[-1]
            subprocess.run(["git", "annex", "get", f"--key={key}"], cwd=REPO, capture_output=True, check=False)
            objects = list((REPO / ".git/annex/objects").glob(f"*/*/{key}/{key}"))
            if objects:
                shutil.copy2(objects[0], path)
            else:
                print("missing annex key", key)
    validate = subprocess.run(
        ["ws4", "validate", "--dataset", str(dataset)], capture_output=True, text=True, check=False
    )
    print(validate.stdout.strip())
    seed = subprocess.run(
        [
            PY,
            str(ROOT / "fresh-tsa-portal/scripts/build_profile_schedule.py"),
            "--dataset", str(dataset),
            "--profile", str(REPO / slug / "ws4/targets/base_case_profile.csv"),
            "--out", str(out / "base_case_seed.csv"),
            "--summary", str(out / "base_case_seed.summary.json"),
            "--period-years", "10",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    print(seed.stdout[-600:])
    if seed.returncode != 0:
        print(seed.stderr[-500:])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
