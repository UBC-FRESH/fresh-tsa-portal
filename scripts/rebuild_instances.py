#!/usr/bin/env python3
"""Run one model-build recipe per TSA and fall back to the calibrated overlay.

A recipe runs the overlay directly. When the FAIB layer does not cover the
published land base, or carries no AFLB at all, the overlay fails and says so;
this runner records the decision, regenerates that recipe with the calibrated
mode and the reason, and runs it again.

Usage:
    python scripts/rebuild_instances.py --only tsa-01,tsa-02 --jobs 4
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
from pathlib import Path

PORTAL = Path(__file__).resolve().parents[1]
WORKSPACE = PORTAL.parent
RECIPES = PORTAL / "workflows" / "freshforge"
DECISIONS = RECIPES / "rebuild_decisions.json"
LOG = Path("rebuild-instances.log")
LOCK = Lock()

FALLBACK_MARKERS = (
    "the FAIB layer has no polygon with an AFLB area",
    "than the published target, over the declared",
    "the published THLB needs",
    "the published AFLB needs",
    "a calibrated overlay cannot reduce it",
)


def log(message: str) -> None:
    line = f"{time.strftime('%H:%M:%S')} {message}"
    print(line, flush=True)
    with LOG.open("a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def run_recipe(slug: str) -> tuple[bool, str]:
    """Run one recipe through the engine and return whether it succeeded."""

    recipe = RECIPES / f"{slug}_model_build.yaml"
    # the engine runs each node's command in this process's directory, and the
    # recipes name the portal at fresh-tsa-portal/, so the runner is started
    # from the workspace root
    result = subprocess.run(
        [sys.executable, str(PORTAL / "scripts" / "run_workflow.py"), str(recipe)],
        capture_output=True,
        text=True,
    )
    return result.returncode == 0, result.stdout + result.stderr


def overlay_message(slug: str) -> str:
    """Run the overlay directly and return the last line it printed."""

    import yaml

    recipe = yaml.safe_load((RECIPES / f"{slug}_model_build.yaml").read_text(encoding="utf-8"))
    node = next(n for n in recipe["nodes"] if n["id"] == "thlb_overlay")
    result = subprocess.run(
        [sys.executable, node["parameters"]["script"], *node["parameters"]["args"]],
        capture_output=True,
        text=True,
    )
    lines = [line.strip() for line in (result.stdout + result.stderr).splitlines() if line.strip()]
    return lines[-1] if lines else "the overlay failed"


def calibrate(slug: str, output: str) -> None:
    """Record the calibrated decision for a TSA and regenerate its recipe."""

    reason = "The overlay reported: " + overlay_message(slug)
    with LOCK:
        decisions = (
            json.loads(DECISIONS.read_text(encoding="utf-8")) if DECISIONS.is_file() else {}
        )
        decisions[slug] = {"calibrate": True, "reason": reason}
        DECISIONS.write_text(json.dumps(decisions, indent=2) + "\n", encoding="utf-8")
        subprocess.run(
            [
                sys.executable,
                str(PORTAL / "scripts" / "generate_model_build_recipes.py"),
                "--only",
                slug,
            ],
            cwd=PORTAL,
            capture_output=True,
            text=True,
        )
    log(f"{slug}: calibrated mode recorded - {reason[:120]}")


def build(slug: str) -> dict[str, object]:
    """Build one instance, falling back to the calibrated overlay once."""

    ok, output = run_recipe(slug)
    if ok:
        log(f"{slug}: built")
        return {"slug": slug, "status": "built", "calibrated": False}
    if "thlb_overlay: failed" in output:
        calibrate(slug, output)
        ok, output = run_recipe(slug)
        if ok:
            log(f"{slug}: built with the calibrated overlay")
            return {"slug": slug, "status": "built", "calibrated": True}
    tail = [line for line in output.splitlines() if line.strip()][-6:]
    log(f"{slug}: FAILED\n    " + "\n    ".join(tail))
    return {"slug": slug, "status": "failed", "calibrated": False, "tail": tail}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", default="", help="comma-separated slugs")
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--results", type=Path, default=Path("rebuild-results.json"))
    args = parser.parse_args(argv)

    import pandas as pd

    audit = pd.read_csv(PORTAL / "data" / "tsr" / "instance_provenance_audit.csv")
    slugs = audit[audit["base_case_status"] == "validated"]["slug"].tolist()
    if args.only:
        wanted = {item.strip() for item in args.only.split(",") if item.strip()}
        slugs = [slug for slug in slugs if slug in wanted]

    LOG.write_text("", encoding="utf-8")
    log(f"building {len(slugs)} instances with {args.jobs} jobs")
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        results = list(pool.map(build, slugs))
    args.results.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")

    built = [r for r in results if r["status"] == "built"]
    failed = [r for r in results if r["status"] != "built"]
    log(f"built {len(built)}, failed {len(failed)}")
    for result in failed:
        log(f"  failed: {result['slug']}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
