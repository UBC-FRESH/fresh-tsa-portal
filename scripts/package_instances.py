#!/usr/bin/env python3
"""Package portal instances into a versioned tarball with checksums."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import tarfile
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTANCES = Path(os.environ.get("TSA_INSTANCES_ROOT", ROOT / "instances"))


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)

    stamp = datetime.now(UTC).strftime("%Y%m%d")
    out = args.out or (ROOT / "dist" / f"instances-{stamp}.tar.gz")
    out.parent.mkdir(parents=True, exist_ok=True)
    paths = sorted(INSTANCES.glob("tsa-*/instance.json"))
    if not paths:
        raise SystemExit(f"no instances found under {INSTANCES}")

    with tarfile.open(out, "w:gz", compresslevel=6) as archive:
        for instance in paths:
            archive.add(instance.parent, arcname=str(instance.parent.relative_to(INSTANCES)))

    manifest = {
        "created_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "instances": len(paths),
        "archive": out.name,
        "bytes": out.stat().st_size,
        "sha256": _sha256(out),
    }
    manifest_path = out.with_suffix(".manifest.json")
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
