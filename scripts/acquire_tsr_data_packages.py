#!/usr/bin/env python3
"""Download the latest published TSR data package for each catalogued TSA.

The TSR registry in ``femic/metadata/tsr/tsa_documents.json`` is the source of
truth for document URLs. This script picks the newest ``data_package`` cycle per
TSA, downloads it into the portal full-build reference folder, extracts text,
and records whether the package contains an existing-managed AU table and yield
tables. It does not attempt to parse the tables.
"""

from __future__ import annotations

import argparse
import json
import urllib.request
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parent
CATALOG = ROOT / "data" / "catalog" / "tsa_catalog.json"
DOCUMENTS = WORKSPACE / "femic" / "metadata" / "tsr" / "tsa_documents.json"
BUILD_ROOT = ROOT / "full-builds"


def _latest_packages() -> dict[str, dict[str, object]]:
    documents = json.loads(DOCUMENTS.read_text(encoding="utf-8"))["documents"]
    latest: dict[str, dict[str, object]] = {}
    for document in documents:
        if document.get("document_type") != "data_package":
            continue
        code = str(document.get("tsa_code", "")).zfill(2)
        if not code:
            continue
        current = latest.get(code)
        year = document.get("cycle_year") or 0
        if current is None or int(year) > int(current.get("cycle_year") or 0):
            latest[code] = document
    return latest


def _download(url: str, target: Path) -> bool:
    if target.exists() and target.stat().st_size > 0:
        return True
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        with urllib.request.urlopen(url, timeout=120) as response:
            target.write_bytes(response.read())
    except Exception:
        return False
    return target.exists() and target.stat().st_size > 0


def _inspect(path: Path) -> dict[str, object]:
    reader = PdfReader(path)
    pages = len(reader.pages)
    text = "\n".join((page.extract_text() or "") for page in reader.pages)
    lowered = text.lower()
    return {
        "pages": pages,
        "has_existing_managed": "existing managed" in lowered,
        "has_yield_table": any(
            token in lowered
            for token in ("yield table", "batchtipsy", "existing managed yields")
        ),
        "has_analysis_unit_table": "analysis unit" in lowered,
        "text_path": str(path.with_suffix(".txt")),
        "text_chars": len(text),
        "_text": text,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "data" / "tsr_data_package_status.json")
    parser.add_argument("--only", default=None, help="Comma-separated TSA slugs")
    args = parser.parse_args()
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))["tsas"]
    wanted = {item.strip() for item in args.only.split(",")} if args.only else None
    latest = _latest_packages()
    rows = []
    for entry in catalog:
        slug = str(entry["slug"])
        if wanted and slug not in wanted:
            continue
        code = str(entry["tsa_code"]).zfill(2)
        document = latest.get(code)
        if document is None:
            rows.append({"slug": slug, "tsa_code": code, "status": "missing_data_package"})
            continue
        target = BUILD_ROOT / slug / "reference" / str(document["file_name"])
        downloaded = _download(str(document["url"]), target)
        row = {
            "slug": slug,
            "tsa_code": code,
            "cycle_label": document.get("cycle_label"),
            "cycle_year": document.get("cycle_year"),
            "file_name": document.get("file_name"),
            "url": document.get("url"),
            "size_bytes": document.get("size_bytes"),
            "downloaded": downloaded,
        }
        if downloaded:
            try:
                inspected = _inspect(target)
                target.with_suffix(".txt").write_text(str(inspected.pop("_text")), encoding="utf-8")
                row.update(inspected)
                row["status"] = (
                    "parsed_text"
                    if inspected["has_existing_managed"] and inspected["has_yield_table"]
                    else "text_extracted_needs_table_parser"
                )
            except Exception as error:  # noqa: BLE001 - batch report
                row["status"] = "pdf_read_error"
                row["error"] = str(error)
        else:
            row["status"] = "download_failed"
        rows.append(row)
        print(f"{slug}: {row['status']} ({row.get('pages', '?')} pages)", flush=True)
    args.out.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    counts: dict[str, int] = {}
    for row in rows:
        counts[str(row["status"])] = counts.get(str(row["status"]), 0) + 1
    print(counts)
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
