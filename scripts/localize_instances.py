#!/usr/bin/env python3
"""Copy full-build datasets into portal instances and archive provenance.

This makes each instance self-contained so the multi-gigabyte ``full-builds``
working tree can be deleted after the build campaign. The script:

1. copies ``ws4/build/compiled-thlb`` into ``instances/<slug>/ws4/build/compiled-full``;
2. rewrites the instance dataset path to the local directory;
3. copies the model XML, bundle tables, THLB summary, and run profile into
   ``instances/<slug>/provenance/``.

Archive-promoted instances are left untouched.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTANCES = Path(os.environ.get("TSA_INSTANCES_ROOT", ROOT / "instances"))
FULL_BUILDS = ROOT / "full-builds"


def _copy(source: Path, destination: Path) -> None:
    if not source.exists():
        return
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.is_symlink() or destination.exists():
        if destination.is_dir() and not destination.is_symlink():
            shutil.rmtree(destination)
        else:
            destination.unlink()
    if source.is_dir():
        shutil.copytree(source, destination)
    else:
        shutil.copy2(source, destination)


def localize(slug: str) -> dict[str, object]:
    instance_root = INSTANCES / slug
    instance_path = instance_root / "instance.json"
    instance = json.loads(instance_path.read_text(encoding="utf-8"))
    dataset = Path(str(instance.get("ws4", {}).get("dataset", "")))
    if str(FULL_BUILDS) not in str(dataset):
        return {"slug": slug, "status": "archive"}

    source_root = FULL_BUILDS / slug
    local_dataset = instance_root / "ws4" / "build" / "compiled-full"
    _copy(dataset, local_dataset)

    provenance = instance_root / "provenance"
    _copy(source_root / "output" / "patchworks" / "forestmodel.xml", provenance / "forestmodel.xml")
    _copy(
        source_root / "output" / "patchworks" / "fragments" / "fragments_thlb.summary.json",
        provenance / "fragments_thlb.summary.json",
    )
    _copy(
        source_root / "data" / "source" / "thlb" / "thlb.summary.json",
        provenance / "thlb.summary.json",
    )
    _copy(
        source_root / "data" / "model_input_bundle",
        provenance / "model_input_bundle",
    )
    for profile in source_root.glob("config/run_profile*.yaml"):
        _copy(profile, provenance / "config" / profile.name)

    instance["ws4"]["dataset"] = "ws4/build/compiled-full"
    instance["full_source"] = "local instance (full-builds working tree removed)"
    instance_path.write_text(json.dumps(instance, indent=2) + "\n", encoding="utf-8")
    return {
        "slug": slug,
        "status": "localized",
        "dataset_bytes": sum(
            path.stat().st_size for path in local_dataset.rglob("*") if path.is_file()
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", default=None, help="Comma-separated slugs")
    args = parser.parse_args(argv)
    wanted = (
        {item.strip() for item in args.only.split(",") if item.strip()}
        if args.only
        else None
    )
    results = []
    for path in sorted(INSTANCES.glob("tsa-*/instance.json")):
        slug = path.parent.name
        if wanted and slug not in wanted:
            continue
        result = localize(slug)
        if result["status"] != "archive":
            results.append(result)
            print(f"{slug}: {result}")
    print(f"localized {len(results)} instances")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
