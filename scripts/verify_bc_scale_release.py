#!/usr/bin/env python3
"""Verify a BC-scale release bundle without rebuilding it.

Checks the release checksums, gate report, counts, feasibility flags and, when
the sibling instance repository is available, the per-instance source-file
checksums recorded in the manifest.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

PORTAL = Path(__file__).resolve().parents[1]
ROOT = PORTAL.parent
DEFAULT_INSTANCES = ROOT / "tsa-instances-consistent"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def dataset_digest(dataset: Path) -> str | None:
    """Return a content digest over a compiled dataset's tables.

    Parameters
    ----------
    dataset : Path
        The compiled dataset directory.

    Returns
    -------
    str or None
        A digest over the sorted table names and their file digests, or ``None``
        when the directory holds no tables.
    """

    tables = sorted(dataset.glob("*.parquet"))
    if not tables:
        return None
    digest = hashlib.sha256()
    for table in tables:
        digest.update(table.name.encode("utf-8"))
        digest.update(sha256_file(table).encode("utf-8"))
    return digest.hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", type=Path, required=True)
    parser.add_argument("--instances", type=Path, default=DEFAULT_INSTANCES)
    parser.add_argument("--skip-instance-files", action="store_true")
    args = parser.parse_args(argv)

    errors: list[str] = []
    warnings: list[str] = []
    release = args.release
    manifest_path = release / "release_manifest.json"
    if not manifest_path.is_file():
        print(f"missing release manifest: {manifest_path}")
        return 1
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    summary = json.loads((release / "provincial_summary.json").read_text(encoding="utf-8"))

    sums_path = release / "SHA256SUMS"
    if not sums_path.is_file():
        errors.append("missing SHA256SUMS")
    else:
        for line in sums_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            expected, name = line.split("  ", 1)
            path = release / name
            if not path.is_file():
                errors.append(f"missing release file: {name}")
            elif sha256_file(path) != expected:
                errors.append(f"checksum mismatch: {name}")

    gate = manifest.get("gate", {})
    if not gate.get("passed"):
        errors.append("gate did not pass")
    if int(gate.get("validated", 0)) != 35:
        errors.append(f"expected 35 validated, found {gate.get('validated')}")
    if int(gate.get("review", 0)) != 0:
        errors.append(f"expected 0 review, found {gate.get('review')}")
    if int(gate.get("screening_only", 0)) != 2:
        errors.append(f"expected 2 screening-only, found {gate.get('screening_only')}")
    if manifest.get("problems"):
        errors.append(f"release recorded problems: {manifest['problems']}")

    rows = manifest.get("instances", [])
    if len(rows) != 35:
        errors.append(f"expected 35 instance rows, found {len(rows)}")
    if not all(row.get("feasible") for row in rows):
        errors.append("one or more instance rows are not feasible")

    recomputed = {
        "tsa_count": len(rows),
        "aac_total_m3_per_year": round(sum(r["aac_m3_per_year"] for r in rows), 3),
        "aflb_total_ha": round(sum(r["aflb_ha"] for r in rows), 3),
        "thlb_total_ha": round(sum(r["thlb_ha"] for r in rows), 3),
        "base_case_scheduled_total_m3": round(
            sum(r["base_case_scheduled_m3"] for r in rows), 3
        ),
        "initial_managed_stock_m3": round(
            sum(r["initial_managed_stock_m3"] or 0 for r in rows), 3
        ),
    }
    for key, value in recomputed.items():
        if summary.get(key) != value:
            errors.append(f"provincial summary mismatch for {key}: {summary.get(key)} != {value}")

    if args.skip_instance_files or not args.instances.is_dir():
        warnings.append(
            "instance source files not checked (sibling tsa-instances-consistent not available)"
        )
    else:
        for row in rows:
            root = args.instances / row["slug"]
            for key, expected in row.get("checksums", {}).items():
                rel = {
                    "instance": "instance.json",
                    "provenance": "provenance/instance_provenance.json",
                    "validation": "provenance/dataset_validation.txt",
                }[key]
                path = root / rel
                if not path.is_file():
                    errors.append(f"{row['slug']}: missing {rel}")
                elif sha256_file(path) != expected:
                    errors.append(f"{row['slug']}: checksum mismatch for {rel}")

            dataset_rel = str(row.get("dataset") or "")
            dataset_path = args.instances / dataset_rel
            if not dataset_rel or not dataset_path.is_dir():
                errors.append(f"{row['slug']}: pinned dataset {dataset_rel or '(none)'} is missing")
            else:
                expected_dataset = row.get("dataset_sha256")
                actual_dataset = dataset_digest(dataset_path)
                if not expected_dataset:
                    errors.append(f"{row['slug']}: no dataset digest recorded")
                elif actual_dataset != expected_dataset:
                    errors.append(f"{row['slug']}: pinned dataset content does not match the recorded digest")

    print(
        json.dumps(
            {
                "release": manifest.get("release"),
                "gate_passed": gate.get("passed"),
                "validated": gate.get("validated"),
                "review": gate.get("review"),
                "screening_only": gate.get("screening_only"),
                "instances": len(rows),
                "aac_total_m3_per_year": summary.get("aac_total_m3_per_year"),
                "aflb_total_ha": summary.get("aflb_total_ha"),
                "thlb_total_ha": summary.get("thlb_total_ha"),
                "initial_managed_stock_m3": summary.get("initial_managed_stock_m3"),
                "ending_managed_stock_m3": summary.get("ending_managed_stock_m3"),
                "errors": errors,
                "warnings": warnings,
            },
            indent=2,
        )
    )
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
