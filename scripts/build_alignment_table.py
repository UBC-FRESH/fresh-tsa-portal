#!/usr/bin/env python3
"""Build the bundle-wide FAIB THLB alignment table.

Compares each instance's published/derived THLB target with the official FAIB
per-TSA THLB layer, and records the AFLB comparison and the recommended
conversion method for the remaining bridge instances.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INSTANCES = Path(
    "/srv/shared-data/gep/ws4/tsa-instances-consistent"
)
DEFAULT_SPATIAL = Path("/srv/shared-data/gep/ws4/spatial-thlb")


def _load(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def _clean(value):
    if isinstance(value, dict):
        return {key: _clean(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_clean(item) for item in value]
    if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
        return None
    return value


def _target_aflb(tsr: dict) -> float | None:
    reconstructed = tsr.get("reconstructed_thlb") or {}
    value = reconstructed.get("tsr_aflb_ha")
    if value is not None:
        return float(value)
    land_base = tsr.get("land_base") or {}
    aflb = land_base.get("aflb_ha") or {}
    if isinstance(aflb, dict) and aflb.get("ha") is not None:
        return float(aflb["ha"])
    return None


def build(instances_root: Path, spatial_root: Path) -> dict:
    build_info = _load(instances_root / "BUILD_INFO.json", {})
    ledger = {
        str(row.get("tsa_code")).zfill(2): row
        for row in build_info.get("tsr_thlb_reconstructions", [])
    }
    reconciliation = _load(instances_root / "reconciliation.json", {})
    recon_rows = {
        str(row.get("tsa_code")).zfill(2): row
        for row in reconciliation.get("instances", [])
    }

    rows = []
    for code in sorted(ledger):
        ledger_row = ledger[code]
        instance = _load(instances_root / f"tsa-{code}" / "instance.json", {})
        tsr = _load(ROOT / "data" / "tsr" / f"tsa-{code}.json", {})
        metadata = _load(spatial_root / f"tsa{code}" / "metadata.json", {})
        projects = metadata.get("projects", [])
        active_projects = [
            row for row in projects if row.get("is_active", 1) in (1, True)
        ]
        project_rows = sum(int(row.get("rows") or 0) for row in active_projects)
        if (
            len(active_projects) > 1
            and metadata.get("features")
            and project_rows == int(metadata["features"])
        ):
            # Multi-project layers whose parts sum to the layer row count are
            # spatial components (e.g. TSA 12 2007 + 2009), not alternative
            # vintages. Combine them instead of picking one project.
            def _sum(key: str) -> float:
                return sum(float(row.get(key) or 0.0) for row in active_projects)

            best = {
                "project_name": " + ".join(
                    str(row.get("project_name")) for row in active_projects
                ),
                "tsr_report_year": max(
                    (row.get("tsr_report_year") or 0) for row in active_projects
                ),
                "thlb_version_id": "/".join(
                    str(row.get("thlb_version_id")) for row in active_projects
                ),
                "rows": project_rows,
                "gross_ha": _sum("gross_ha"),
                "thlb_ha": _sum("thlb_ha"),
                "aflb_ha": _sum("aflb_ha"),
            }
        else:
            best = max(projects, key=lambda row: row.get("thlb_ha") or 0) if projects else {}
        target_thlb = ledger_row.get("official_ha")
        target_aflb = _target_aflb(tsr)
        official_thlb = best.get("thlb_ha")
        official_aflb = best.get("aflb_ha")
        if (
            official_aflb is not None
            and official_thlb is not None
            and float(official_aflb) < float(official_thlb)
        ):
            # Some per-TSA layers store non-THLB in `aflb_ha`; `gross_ha` is
            # the total analysis forest land base in those layers.
            official_aflb = best.get("gross_ha")
        delta = (
            float(official_thlb) - float(target_thlb)
            if official_thlb is not None and target_thlb is not None
            else None
        )
        delta_pct = (
            delta / float(target_thlb) * 100.0
            if delta is not None and target_thlb
            else None
        )
        aflb_delta = (
            float(official_aflb) - float(target_aflb)
            if official_aflb is not None and target_aflb is not None
            else None
        )
        baseline = recon_rows.get(code, {}).get("baseline_method", "published_tsr")
        spatial = recon_rows.get(code, {}).get("spatial_method", "none")
        if baseline == "aac_mai_derived":
            alignment = "derived"
        elif delta is None:
            alignment = "not_available"
        elif abs(delta) <= 1.0:
            alignment = "exact"
        elif delta_pct is not None and abs(delta_pct) <= 0.1:
            alignment = "near"
        else:
            alignment = "mismatch"
        remaining = baseline == "published_tsr" and spatial == "none"
        if not remaining:
            recommended = None
        elif alignment == "exact" and aflb_delta is not None and abs(aflb_delta) <= 1.0:
            recommended = "official_polygon_universe"
        elif alignment in {"exact", "near"} and aflb_delta is not None and abs(aflb_delta) <= 1000.0:
            recommended = "official_polygon_universe_with_small_scaling"
        elif alignment in {"exact", "near"}:
            recommended = "official_polygon_universe_with_aflb_scaling"
        else:
            recommended = "calibrated_vri_overlay"
        rows.append(
            {
                "tsa_code": code,
                "tsa_name": instance.get("tsa_name"),
                "baseline_method": baseline,
                "spatial_method": spatial,
                "remaining": remaining,
                "target_thlb_ha": round(float(target_thlb), 3) if target_thlb is not None else None,
                "official_thlb_ha": round(float(official_thlb), 3) if official_thlb is not None else None,
                "delta_ha": round(delta, 3) if delta is not None else None,
                "delta_pct": round(delta_pct, 6) if delta_pct is not None else None,
                "target_aflb_ha": round(float(target_aflb), 3) if target_aflb is not None else None,
                "official_aflb_ha": round(float(official_aflb), 3)
                if official_aflb is not None
                else None,
                "aflb_delta_ha": round(aflb_delta, 3) if aflb_delta is not None else None,
                "alignment_status": alignment,
                "recommended_method": recommended,
                "project_name": best.get("project_name"),
                "tsr_report_year": best.get("tsr_report_year"),
                "thlb_version_id": best.get("thlb_version_id"),
                "layer_rows": best.get("rows"),
                "project_count": len(projects),
                "aflb_field_missing": official_aflb in (None, 0, 0.0),
                "source": f"spatial-thlb/tsa{code}/metadata.json",
            }
        )

    remaining_rows = [row for row in rows if row["remaining"]]
    status_counts = pd.Series([row["alignment_status"] for row in remaining_rows]).value_counts().to_dict()
    recommended_counts = pd.Series(
        [row["recommended_method"] for row in remaining_rows]
    ).value_counts().to_dict()
    exact_candidates = [
        row
        for row in remaining_rows
        if row["alignment_status"] in {"exact", "near"}
    ]
    return {
        "generated_from": str(spatial_root),
        "summary": {
            "instances": len(rows),
            "remaining_published_tsr": len(remaining_rows),
            "spatial_official": sum(
                1 for row in rows if row["spatial_method"] == "stand_level_official_thlb"
            ),
            "spatial_calibrated": sum(
                1
                for row in rows
                if row["spatial_method"] == "stand_level_calibrated_official_thlb"
            ),
            "alignment_status_remaining": status_counts,
            "recommended_method_remaining": recommended_counts,
            "exact_candidates": [row["tsa_code"] for row in exact_candidates],
        },
        "instances": rows,
    }


def _markdown(payload: dict) -> str:
    lines = [
        "# FAIB THLB alignment table",
        "",
        "Generated by `scripts/build_alignment_table.py`.",
        "",
        "## Summary",
        "",
        f"- Instances: **{payload['summary']['instances']}**",
        f"- Remaining published-TSR bridges: **{payload['summary']['remaining_published_tsr']}**",
        f"- Spatial direct overlays: **{payload['summary']['spatial_official']}**",
        f"- Spatial calibrated overlays: **{payload['summary']['spatial_calibrated']}**",
        "",
        "| Alignment status (remaining) | Instances |",
        "|---|---:|",
    ]
    for key, value in payload["summary"]["alignment_status_remaining"].items():
        lines.append(f"| `{key}` | {value} |")
    lines += ["", "| Recommended method (remaining) | Instances |", "|---|---:|"]
    for key, value in payload["summary"]["recommended_method_remaining"].items():
        lines.append(f"| `{key}` | {value} |")
    lines += [
        "",
        f"Exact/near candidates: `{', '.join(payload['summary']['exact_candidates'])}`",
        "",
        "## Instances",
        "",
        "| TSA | Name | Target THLB | Official THLB | Δ ha | Δ % | Target AFLB | Official AFLB | Alignment | Spatial | Remaining | Recommended |",
        "|---|---|---:|---:|---:|---:|---:|---:|---|---|---|---|",
    ]
    for row in payload["instances"]:
        lines.append(
            "| {code} | {name} | {target:,.1f} | {official:,.1f} | {delta:+,.1f} | {pct:+.4f}% | {target_aflb:,.1f} | {official_aflb:,.1f} | {alignment} | {spatial} | {remaining} | {recommended} |".format(
                code=row["tsa_code"],
                name=row["tsa_name"],
                target=row["target_thlb_ha"] or 0.0,
                official=row["official_thlb_ha"] or 0.0,
                delta=row["delta_ha"] or 0.0,
                pct=row["delta_pct"] or 0.0,
                target_aflb=row["target_aflb_ha"] or 0.0,
                official_aflb=row["official_aflb_ha"] or 0.0,
                alignment=row["alignment_status"],
                spatial=row["spatial_method"],
                remaining="yes" if row["remaining"] else "",
                recommended=row["recommended_method"] or "",
            )
        )
    lines += [
        "",
        "## Notes",
        "",
        "- `exact` means the official THLB total is within 1 ha of the instance target.",
        "- `near` means within 0.1% but more than 1 ha.",
        "- `official_polygon_universe` is preferred when the official layer's AFLB also matches; the official polygons become the stand universe and VRI supplies attributes.",
        "- `official_polygon_universe_with_small_scaling` keeps the official polygons and applies a small area/THLB scale.",
        "- `calibrated_vri_overlay` is needed when the official layer is a different vintage or land-base definition.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instances", type=Path, default=DEFAULT_INSTANCES)
    parser.add_argument("--spatial", type=Path, default=DEFAULT_SPATIAL)
    parser.add_argument("--bundle-json", type=Path, default=DEFAULT_INSTANCES / "alignment.json")
    parser.add_argument("--bundle-md", type=Path, default=DEFAULT_INSTANCES / "ALIGNMENT.md")
    parser.add_argument("--portal-json", type=Path, default=ROOT / "data" / "alignment.json")
    parser.add_argument("--portal-md", type=Path, default=ROOT / "docs" / "ALIGNMENT.md")
    parser.add_argument("--csv", type=Path, default=DEFAULT_INSTANCES / "alignment.csv")
    args = parser.parse_args()

    payload = _clean(build(args.instances, args.spatial))
    text = json.dumps(payload, indent=2) + "\n"
    markdown = _markdown(payload)
    for path, content in (
        (args.bundle_json, text),
        (args.portal_json, text),
        (args.bundle_md, markdown),
        (args.portal_md, markdown),
    ):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    pd.DataFrame(payload["instances"]).to_csv(args.csv, index=False)
    print(json.dumps(payload["summary"], indent=2))
    print(f"wrote {args.bundle_json}")
    print(f"wrote {args.portal_json}")
    print(f"wrote {args.bundle_md}")
    print(f"wrote {args.portal_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
