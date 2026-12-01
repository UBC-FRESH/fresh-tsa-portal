#!/usr/bin/env python3
"""Summarize BC-scale readiness for every catalogued TSA.

The report is intentionally conservative: it records what is actually on disk,
not what could be built. A TSA is ``base_case_validated`` only when its
instance provenance manifest says so. A TSA is ``full_inputs_ready`` when the
FEMIC checkpoint, model-input bundle, and official FAIB THLB layer are present.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parent
CATALOG = ROOT / "data" / "catalog" / "tsa_catalog.json"
TSR_PACKAGE_STATUS = ROOT / "data" / "tsr_data_package_status.json"
INSTANCES = WORKSPACE / "tsa-instances-consistent"
FEMIC_EXTERNAL = WORKSPACE / "femic" / "external"
THLB_ROOT = WORKSPACE / "spatial-thlb"


def _exists(path: Path) -> bool:
    return path.exists()


def _natural_fix_record(slug: str) -> dict[str, object]:
    dataset = INSTANCES / slug / "ws4" / "build" / "compiled-reconstructed"
    backup = dataset / "features.pre_natural_fix.parquet"
    sidecar = dataset / "data_quality.yaml"
    return {
        "dataset": _exists(dataset),
        "natural_total_fixed": _exists(backup) or _exists(sidecar),
    }


def _provenance_status(slug: str) -> str:
    manifest = INSTANCES / slug / "provenance" / "instance_provenance.json"
    if manifest.is_file():
        try:
            payload = json.loads(manifest.read_text(encoding="utf-8"))
            return str(payload.get("base_case_status", "review"))
        except json.JSONDecodeError:
            return "review"
    instance = INSTANCES / slug / "instance.json"
    if instance.is_file():
        try:
            payload = json.loads(instance.read_text(encoding="utf-8"))
            return "full" if payload.get("model_status") == "full" else str(payload.get("model_status", "unknown"))
        except json.JSONDecodeError:
            return "unknown"
    return "missing"


def build_status() -> list[dict[str, object]]:
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    package_rows = (
        json.loads(TSR_PACKAGE_STATUS.read_text(encoding="utf-8"))
        if TSR_PACKAGE_STATUS.is_file()
        else []
    )
    packages = {str(row.get("slug")): row for row in package_rows}
    rows = []
    for entry in catalog["tsas"]:
        slug = str(entry["slug"])
        code = str(entry["tsa_code"]).zfill(2)
        femic = FEMIC_EXTERNAL / f"femic-tsa{code}-instance"
        checkpoint = femic / "data" / "vri_vclr1p_checkpoint7.feather"
        bundle = femic / "data" / "model_input_bundle" / "au_table.csv"
        thlb = THLB_ROOT / f"tsa{code}" / f"tsa{code}_thlb.gdb"
        natural = _natural_fix_record(slug)
        status = _provenance_status(slug)
        vri_build = ROOT / "full-builds" / slug / "ws4" / "build" / "compiled"
        vri_seed = vri_build / "base_case_seed.summary.json"
        vri_state = vri_build / "state" / "summary.json"
        vri_feasible = False
        for candidate in (vri_seed, vri_state):
            if not candidate.is_file():
                continue
            try:
                payload = json.loads(candidate.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            if payload.get("feasible") is True:
                vri_feasible = True
            if payload.get("verified_objective") == 0.0 or payload.get("incumbent_objective") == 0.0:
                vri_feasible = True
        package = packages.get(slug, {})
        full_inputs = _exists(checkpoint) and _exists(bundle) and _exists(thlb)
        if status == "validated":
            readiness = "base_case_validated"
        elif vri_feasible:
            readiness = "vri_build_feasible_review"
        elif status == "review" and full_inputs:
            readiness = "footprint_model_review"
        elif full_inputs and natural["natural_total_fixed"]:
            readiness = "full_inputs_ready_needs_tsr_au_calibration"
        elif natural["natural_total_fixed"]:
            readiness = "natural_curve_fixed_needs_full_rebuild"
        else:
            readiness = "screening_or_missing_inputs"
        rows.append(
            {
                "slug": slug,
                "tsa_code": code,
                "tsa_name": entry.get("tsa_name"),
                "aac_m3": entry.get("aac_m3"),
                "provenance_status": status,
                "compiled_dataset": natural["dataset"],
                "natural_total_fixed": natural["natural_total_fixed"],
                "femic_checkpoint": _exists(checkpoint),
                "model_input_bundle": _exists(bundle),
                "official_thlb": _exists(thlb),
                "vri_build": _exists(vri_build),
                "vri_seed_feasible": vri_feasible,
                "tsr_package_cycle": package.get("cycle_label"),
                "tsr_package_status": package.get("status"),
                "readiness": readiness,
            }
        )
    return rows


def render_markdown(rows: list[dict[str, object]]) -> str:
    counts: dict[str, int] = {}
    for row in rows:
        counts[str(row["readiness"])] = counts.get(str(row["readiness"]), 0) + 1
    lines = [
        "# BC-scale TSA readiness",
        "",
        "Generated by `scripts/bc_scale_status.py`.",
        "",
        "## Summary",
        "",
        f"- TSAs catalogued: **{len(rows)}**",
    ]
    for key, value in sorted(counts.items()):
        lines.append(f"- `{key}`: **{value}**")
    lines += [
        "",
        "## Status",
        "",
        "| TSA | Name | AAC m³/yr | Provenance | Natural fix | VRI seed | Full inputs | TSR package | Readiness |",
        "|---|---|---:|---|---|---|---|---|---|",
    ]
    for row in rows:
        lines.append(
            f"| {row['slug']} | {row['tsa_name']} | {row['aac_m3']} | "
            f"{row['provenance_status']} | {row['natural_total_fixed']} | "
            f"{row.get('vri_seed_feasible')} | "
            f"{row['femic_checkpoint'] and row['model_input_bundle'] and row['official_thlb']} | "
            f"{row['tsr_package_cycle'] or 'missing'}:{row['tsr_package_status'] or 'missing'} | "
            f"{row['readiness']} |"
        )
    lines += [
        "",
        "`base_case_validated` requires an explicit provenance manifest with a",
        "measured base-case run. `full_inputs_ready_needs_tsr_au_calibration`",
        "means the FEMIC checkpoint, bundle, and official THLB layer exist but the",
        "TSA-specific TSR 500-series existing-managed AUs and base-case search",
        "have not been completed.",
    ]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", type=Path, default=ROOT / "data" / "bc_scale_status.json")
    parser.add_argument("--markdown", type=Path, default=ROOT / "data" / "bc_scale_status.md")
    args = parser.parse_args()
    rows = build_status()
    args.json.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    args.markdown.write_text(render_markdown(rows), encoding="utf-8")
    print(f"wrote {args.json}")
    print(f"wrote {args.markdown}")
    counts: dict[str, int] = {}
    for row in rows:
        counts[str(row["readiness"])] = counts.get(str(row["readiness"]), 0) + 1
    print(counts)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
