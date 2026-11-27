#!/usr/bin/env python3
"""Build screening WS4 + FHOPS instances for every TSA in the catalog."""

from __future__ import annotations

import argparse
import json
import sys
import traceback
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from build_screening_instance import CATALOG_PATH, INSTANCES_ROOT, build


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", default=None, help="Comma-separated slugs")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--target-cells", type=int, default=240)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--skip-errors", action="store_true")
    args = parser.parse_args(argv)

    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    rows = catalog["tsas"]
    if args.only:
        wanted = {item.strip() for item in args.only.split(",") if item.strip()}
        rows = [row for row in rows if row["slug"] in wanted]
    if args.limit:
        rows = rows[: args.limit]
    if not rows:
        raise SystemExit("no catalog rows selected")

    built = []
    failed = []
    for index, row in enumerate(rows, start=1):
        slug = row["slug"]
        print(f"[{index}/{len(rows)}] {slug} {row['tsa_name']}", flush=True)
        try:
            built.append(build(slug, target_cells=args.target_cells, force=args.force))
        except Exception as error:  # noqa: BLE001 - batch report, not a library boundary
            failed.append({"slug": slug, "error": str(error)})
            print(f"  FAILED: {error}", flush=True)
            if not args.skip_errors:
                traceback.print_exc()
                break

    manifest = {
        "schema_version": "fresh.tsa_portal.manifest.v1",
        "catalog": str(CATALOG_PATH),
        "built": [item["slug"] for item in built],
        "failed": failed,
        "count": len(built),
    }
    INSTANCES_ROOT.mkdir(parents=True, exist_ok=True)
    (INSTANCES_ROOT / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Built {len(built)} instances; {len(failed)} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
