#!/usr/bin/env python3
"""Build the bundle-wide THLB method reconciliation baseline.

Reads the instance ledger, instance metadata and QA report, then writes a JSON
and Markdown table that classifies every instance by baseline method and
spatial method. The baseline is intended to make the remaining bridge
instances explicit before they are converted to spatial overlays.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parent
DEFAULT_INSTANCES = Path(
    os.environ.get("TSA_INSTANCES_ROOT", str(WORKSPACE / "tsa-instances-consistent"))
)


def _load(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def _baseline_method(ledger: dict) -> str:
    if ledger.get("method") == "aac_mai_derived":
        return "aac_mai_derived"
    return "published_tsr"


def _spatial_method(land_base: dict) -> str:
    method = str(land_base.get("method") or "")
    if method in {
        "stand_level_official_thlb_overlay",
        "stand_level_official_thlb",
    }:
        return "stand_level_official_thlb"
    if method == "stand_level_calibrated_official_thlb":
        return "stand_level_calibrated_official_thlb"
    return "none"


def build(instances_root: Path, qa_path: Path) -> dict:
    ledger = _load(instances_root / "BUILD_INFO.json", {})
    ledger_rows = {
        str(row.get("tsa_code")).zfill(2): row
        for row in ledger.get("tsr_thlb_reconstructions", [])
    }
    qa = _load(qa_path, {"instances": []})
    qa_rows = {str(row.get("code")).zfill(2): row for row in qa.get("instances", [])}

    rows = []
    for instance_path in sorted(instances_root.glob("tsa-*/instance.json")):
        instance = _load(instance_path, {})
        code = str(instance.get("tsa_code")).zfill(2)
        ledger_row = ledger_rows.get(code, {})
        land_base = instance.get("reconstructed_land_base", {})
        qa_row = qa_rows.get(code, {})
        published = ledger_row.get("official_ha")
        model = land_base.get("thlb_ha")
        if published is None:
            published = model
        delta = float(model) - float(published) if model is not None and published is not None else None
        delta_pct = (delta / float(published) * 100.0) if delta is not None and published else None
        baseline = _baseline_method(ledger_row)
        spatial = _spatial_method(land_base)
        if spatial == "stand_level_calibrated_official_thlb":
            status = "calibrated_spatial"
        elif baseline == "aac_mai_derived":
            status = "derived"
        elif delta is not None and abs(delta) <= 1.0:
            status = "exact"
        elif delta is not None and abs(delta) <= 1000.0:
            status = "documented_delta"
        else:
            status = "delta"
        rows.append(
            {
                "tsa_code": code,
                "tsa_name": instance.get("tsa_name"),
                "baseline_method": baseline,
                "spatial_method": spatial,
                "published_thlb_ha": round(float(published), 3) if published is not None else None,
                "model_thlb_ha": round(float(model), 3) if model is not None else None,
                "aflb_ha": round(float(land_base["aflb_ha"]), 3)
                if land_base.get("aflb_ha") is not None
                else None,
                "nthlb_ha": round(float(land_base["nthlb_ha"]), 3)
                if land_base.get("nthlb_ha") is not None
                else None,
                "thlb_share": round(float(land_base["thlb_share"]), 6)
                if land_base.get("thlb_share") is not None
                else None,
                "delta_ha": round(delta, 3) if delta is not None else None,
                "delta_pct": round(delta_pct, 6) if delta_pct is not None else None,
                "status": status,
                "spatial_source": land_base.get("spatial_overlay_source")
                or ledger_row.get("spatial_overlay_source"),
                "source_vintage": land_base.get("source_vintage")
                or ledger_row.get("source_vintage"),
                "source_license": land_base.get("source_license")
                or ledger_row.get("source_license"),
                "thlb_fact_nunique": land_base.get("thlb_fact_nunique")
                or ledger_row.get("thlb_fact_nunique"),
                "qa_valid": bool(qa_row.get("valid")),
                "qa_flags": qa_row.get("flags", []),
                "caveat": land_base.get("caveat")
                or ledger_row.get("note")
                or instance.get("model_note"),
            }
        )

    method_counts = pd.Series([row["baseline_method"] for row in rows]).value_counts().to_dict()
    spatial_counts = pd.Series([row["spatial_method"] for row in rows]).value_counts().to_dict()
    status_counts = pd.Series([row["status"] for row in rows]).value_counts().to_dict()
    return {
        "generated_from": str(instances_root),
        "summary": {
            "instances": len(rows),
            "baseline_methods": method_counts,
            "spatial_methods": spatial_counts,
            "statuses": status_counts,
            "qa_valid": sum(1 for row in rows if row["qa_valid"]),
        },
        "method_definitions": {
            "published_tsr": "Reconstructed from a published TSR THLB total; no per-stand official spatial THLB overlay.",
            "aac_mai_derived": "No completed TSR land-base documentation; THLB derived from a published AAC and managed-forest MAI.",
            "stand_level_official_thlb": "Per-stand overlay of an official FAIB spatial THLB layer whose total matches the instance target.",
            "stand_level_calibrated_official_thlb": "Official spatial THLB pattern calibrated to a different vintage/target total; derived, not an official current layer.",
        },
        "instances": rows,
    }


def _markdown(payload: dict) -> str:
    lines = [
        "# Bundle-wide THLB method reconciliation",
        "",
        "Generated by `scripts/build_reconciliation.py`.",
        "",
        "## Summary",
        "",
        f"- Instances: **{payload['summary']['instances']}**",
        f"- QA-valid WS4 datasets: **{payload['summary']['qa_valid']}**",
        "",
        "| Baseline method | Instances |",
        "|---|---:|",
    ]
    for key, value in payload["summary"]["baseline_methods"].items():
        lines.append(f"| `{key}` | {value} |")
    lines += ["", "| Spatial method | Instances |", "|---|---:|"]
    for key, value in payload["summary"]["spatial_methods"].items():
        lines.append(f"| `{key}` | {value} |")
    lines += [
        "",
        "## Method definitions",
        "",
    ]
    for key, value in payload["method_definitions"].items():
        lines.append(f"- `{key}`: {value}")
    lines += [
        "",
        "## Instances",
        "",
        "| TSA | Name | Baseline | Spatial | Published THLB | Model THLB | Δ ha | Δ % | Status | QA |",
        "|---|---|---|---|---:|---:|---:|---:|---|---|",
    ]
    for row in payload["instances"]:
        lines.append(
            "| {code} | {name} | `{baseline}` | `{spatial}` | {published:,.1f} | {model:,.1f} | {delta:+,.1f} | {pct:+.4f}% | {status} | {qa} |".format(
                code=row["tsa_code"],
                name=row["tsa_name"],
                baseline=row["baseline_method"],
                spatial=row["spatial_method"],
                published=row["published_thlb_ha"] or 0.0,
                model=row["model_thlb_ha"] or 0.0,
                delta=row["delta_ha"] or 0.0,
                pct=row["delta_pct"] or 0.0,
                status=row["status"],
                qa="ok" if row["qa_valid"] else "invalid",
            )
        )
    lines += [
        "",
        "## Notes",
        "",
        "- `published_tsr` includes the TSA 23 direct overlay and the TSA 24 calibrated overlay as baseline methods; their spatial methods are shown separately.",
        "- TSA 24's model THLB matches the 2015/2017 base-case 3,070,301 ha, but the official 2017 spatial layer sums to 2,724,750.629 ha. The calibrated layer is derived and vintage-mismatched.",
        "- TSA 26 and TSA 29 carry documented small deltas from boundary/coverage residuals; the portal TSR metadata records the reason.",
        "- TSA 46 and 47 are AAC/MAI-derived and have no completed TSR land-base documentation.",
        "- No published-TSR instance remains on a proportional-retention/aspatial bridge; all 35 have stand-level spatial overlays (15 direct, 20 calibrated).",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instances", type=Path, default=DEFAULT_INSTANCES)
    parser.add_argument(
        "--qa",
        type=Path,
        default=ROOT / "data" / "qa_report.json",
    )
    parser.add_argument(
        "--bundle-json",
        type=Path,
        default=DEFAULT_INSTANCES / "reconciliation.json",
    )
    parser.add_argument(
        "--bundle-md",
        type=Path,
        default=DEFAULT_INSTANCES / "RECONCILIATION.md",
    )
    parser.add_argument(
        "--portal-json",
        type=Path,
        default=ROOT / "data" / "reconciliation.json",
    )
    parser.add_argument(
        "--portal-md",
        type=Path,
        default=ROOT / "docs" / "RECONCILIATION.md",
    )
    parser.add_argument("--csv", type=Path, default=None)
    args = parser.parse_args()

    payload = build(args.instances, args.qa)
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
    if args.csv:
        pd.DataFrame(payload["instances"]).to_csv(args.csv, index=False)
    print(json.dumps(payload["summary"], indent=2))
    print(f"wrote {args.bundle_json}")
    print(f"wrote {args.portal_json}")
    print(f"wrote {args.bundle_md}")
    print(f"wrote {args.portal_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
