#!/usr/bin/env python3
"""Apply Proxy THLB and even-flow schedules to the full VRI TSA builds.

For each selected TSA this runs:

1. GDAL window extraction of the TSA's Proxy THLB management unit;
2. raster-based managed/unmanaged fragment split;
3. WS4 build and validation on the split inventory;
4. a volume-paced even-flow schedule at the current AAC;
5. portal import with the optimized schedule.

The archive-promoted instances keep their lab datasets and schedules; this
script only targets instances whose full dataset lives under ``full-builds``.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTANCES_ROOT = Path(os.environ.get("TSA_INSTANCES_ROOT", ROOT / "instances"))
BUILD_ROOT = ROOT / "full-builds"
CATALOG = ROOT / "data" / "catalog" / "tsa_catalog.json"


def _run(cmd: list[str], *, cwd: Path, log: Path) -> None:
    with log.open("a", encoding="utf-8") as handle:
        handle.write(f"\n$ {' '.join(cmd)}\n")
        handle.flush()
        result = subprocess.run(
            cmd,
            cwd=cwd,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )
        handle.write(result.stdout)
        if result.returncode != 0:
            raise RuntimeError(
                f"command failed ({result.returncode}): {' '.join(cmd)}\n"
                f"{result.stdout[-5000:]}"
            )


def _instance(slug: str) -> dict[str, object]:
    return json.loads((INSTANCES_ROOT / slug / "instance.json").read_text())


def _is_local_full(slug: str) -> bool:
    dataset = str(_instance(slug).get("ws4", {}).get("dataset", ""))
    return str(BUILD_ROOT) in dataset


def promote(slug: str) -> dict[str, object]:
    root = BUILD_ROOT / slug
    log = root / "thlb_promote.log"
    log.write_text("", encoding="utf-8")
    schedule = root / "ws4" / "schedules" / "optimized.csv"
    summary = root / "ws4" / "schedules" / "optimized.summary.json"

    _run(
        [sys.executable, str(ROOT / "scripts" / "prepare_thlb_fast.py"), "--instance-root", "."],
        cwd=root,
        log=log,
    )
    _run(
        [sys.executable, str(ROOT / "scripts" / "apply_thlb_fast.py"), "--instance-root", "."],
        cwd=root,
        log=log,
    )
    _run(
        [
            "ws4",
            "build",
            "--xml",
            "output/patchworks/forestmodel.xml",
            "--fragments",
            "output/patchworks/fragments/fragments_thlb.parquet",
            "--out",
            "ws4/build/compiled-thlb",
        ],
        cwd=root,
        log=log,
    )
    _run(
        ["ws4", "validate", "--dataset", "ws4/build/compiled-thlb"],
        cwd=root,
        log=log,
    )
    aac = float(_instance(slug)["aac_m3"])
    _run(
        [
            sys.executable,
            str(ROOT / "scripts" / "build_greedy_schedule.py"),
            "--dataset",
            "ws4/build/compiled-thlb",
            "--aac",
            str(aac),
            "--out",
            str(schedule),
            "--summary",
            str(summary),
        ],
        cwd=root,
        log=log,
    )
    _run(
        [
            sys.executable,
            str(ROOT / "scripts" / "import_built_full_instance.py"),
            "--slug",
            slug,
            "--source-root",
            str(root),
            "--dataset",
            "compiled-thlb",
            "--schedule",
            str(schedule),
            "--schedule-summary",
            str(summary),
        ],
        cwd=ROOT,
        log=log,
    )
    payload = json.loads(summary.read_text(encoding="utf-8"))
    return {
        "slug": slug,
        "blocks": _instance(slug).get("grid", {}).get("blocks"),
        "managed_area_ha": payload.get("managed_area_ha"),
        "aac_m3": aac,
        "target_m3_per_year": payload.get("target_m3_per_year"),
        "capped": payload.get("target_capped"),
        "feasible": payload.get("feasible"),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", default=None, help="Comma-separated slugs")
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--skip-done", action="store_true", default=True)
    args = parser.parse_args(argv)

    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    slugs = [row["slug"] for row in catalog["tsas"] if _is_local_full(row["slug"])]
    if args.only:
        wanted = {item.strip() for item in args.only.split(",") if item.strip()}
        slugs = [slug for slug in slugs if slug in wanted]
    if args.skip_done:
        slugs = [slug for slug in slugs if not _instance(slug).get("ws4", {}).get("optimized")]
    if not slugs:
        print("nothing to do")
        return 0
    print(f"promoting {len(slugs)} TSAs: {', '.join(slugs)}", flush=True)

    built: list[dict[str, object]] = []
    failed: list[dict[str, str]] = []
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        futures = {pool.submit(promote, slug): slug for slug in slugs}
        for future in as_completed(futures):
            slug = futures[future]
            try:
                result = future.result()
                built.append(result)
                print(f"PROMOTED {slug}: {result}", flush=True)
            except Exception as error:  # noqa: BLE001 - batch report
                failed.append({"slug": slug, "error": str(error)})
                print(f"FAILED {slug}: {error}", flush=True)

    manifest = {
        "generated_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "built": built,
        "failed": failed,
    }
    (BUILD_ROOT / "thlb_manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Promoted {len(built)}; failed {len(failed)}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
