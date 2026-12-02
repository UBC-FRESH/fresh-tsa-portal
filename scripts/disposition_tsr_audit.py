#!/usr/bin/env python3
"""Audit the 34 review instances against the TSA 07 standard and disposition them.

The corrected BTC builds do not meet the TSR base-case target or the 90% final
managed-stock floor. This script records an explicit disposition for every
review instance and writes the audit table used by the portal.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path("/srv/shared-data/gep/ws4")
PORTAL = ROOT / "fresh-tsa-portal"
INSTANCES = ROOT / "tsa-instances-consistent"
AUDIT = PORTAL / "data/tsr/instance_provenance_audit.csv"
RELEASE = PORTAL / "releases/bc-scale-v1.1/release_manifest.json"
OUT_CSV = PORTAL / "data/tsr/tsr_fidelity_audit.csv"
OUT_MD = PORTAL / "data/tsr/tsr_fidelity_audit.md"
STOCK_FLOOR = 0.90


def main() -> int:
    audit = pd.read_csv(AUDIT)
    review = audit[audit["base_case_status"] == "review"].copy()
    release_rows = {}
    if RELEASE.is_file():
        release_rows = {
            row["slug"]: row
            for row in json.loads(RELEASE.read_text(encoding="utf-8"))["instances"]
        }
    rows = []
    for row in review.sort_values("tsa_code").itertuples():
        slug = str(row.slug)
        root = INSTANCES / slug
        manifest_path = root / "provenance/instance_provenance.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        base = manifest.get("base_case", {})
        summary_path = root / str(base.get("summary", "ws4/runs/base_case_btc/summary.json"))
        summary = (
            json.loads(summary_path.read_text(encoding="utf-8"))
            if summary_path.is_file()
            else {}
        )
        release = release_rows.get(slug, {})
        initial = release.get("initial_managed_stock_m3")
        final = summary.get("final_managed_standing_m3")
        minimum = summary.get("min_managed_standing_m3")
        ratio = (
            round(float(final) / float(initial), 4)
            if initial and final is not None
            else None
        )
        floor_met = bool(ratio is not None and ratio >= STOCK_FLOOR)
        feasible = bool(base.get("feasible"))
        if feasible and ratio is not None and not floor_met:
            disposition = "tsr_stock_floor_failed"
            reason = (
                f"Annual target met, but final managed stock is {ratio:.3f} of "
                f"initial; the TSR 90% final-stock floor is not met."
            )
        elif not feasible:
            disposition = "infeasible_on_corrected_btc"
            reason = (
                f"Target {base.get('target_m3')} m3 not met; scheduled "
                f"{base.get('scheduled_total_m3')} m3, min period ratio "
                f"{base.get('min_period_ratio')}."
            )
        elif ratio is None:
            disposition = "stock_floor_unverified"
            reason = "Final managed stock or initial stock is unavailable."
        elif floor_met:
            disposition = "tsr_fidelity_candidate"
            reason = "Target and 90% final-stock floor met; full TSR audit still required."
        else:
            disposition = "review_residual"
            reason = "Unclassified TSR-fidelity residual."

        manifest["disposition"] = disposition
        manifest["disposition_reason"] = reason
        manifest["stock_floor"] = {
            "initial_managed_stock_m3": initial,
            "final_managed_standing_m3": final,
            "min_managed_standing_m3": minimum,
            "ratio": ratio,
            "required": STOCK_FLOOR,
            "met": floor_met,
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        rows.append(
            {
                "slug": slug,
                "tsa_code": row.tsa_code,
                "tsa_name": row.tsa_name,
                "quality_tier": row.quality_tier,
                "target_m3": base.get("target_m3"),
                "scheduled_m3": base.get("scheduled_total_m3"),
                "min_period_ratio": base.get("min_period_ratio"),
                "simulation_feasible": base.get("simulation_feasible"),
                "initial_managed_stock_m3": initial,
                "final_managed_standing_m3": final,
                "stock_floor_ratio": ratio,
                "stock_floor_met": floor_met,
                "disposition": disposition,
                "disposition_reason": reason,
            }
        )
    frame = pd.DataFrame(rows)
    frame.to_csv(OUT_CSV, index=False)
    counts = frame["disposition"].value_counts().to_dict()
    lines = [
        "# TSR fidelity audit and dispositions",
        "",
        f"Review instances audited: **{len(frame)}**  •  "
        f"Stock-floor failures: **{counts.get('tsr_stock_floor_failed', 0)}**  •  "
        f"Infeasible: **{counts.get('infeasible_on_corrected_btc', 0)}**",
        "",
        "The TSA 07 standard requires the published base-case target, a 90%",
        "final managed-stock floor, BTC curves, the age 1-29 cohort, and the",
        "official FAIB/AFLB landbase. The corrected BTC yields do not meet both",
        "the target and the stock floor for these instances.",
        "",
        "| TSA | Name | Tier | Target Mm3 | Scheduled Mm3 | Min ratio | Final stock Mm3 | Initial stock Mm3 | Stock ratio | Floor met | Disposition |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---|---|",
    ]
    for row in frame.itertuples(index=False):
        lines.append(
            f"| {row.tsa_code} | {row.tsa_name} | {row.quality_tier} | "
            f"{row.target_m3 / 1e6:,.1f} | {row.scheduled_m3 / 1e6:,.1f} | "
            f"{row.min_period_ratio} | "
            f"{row.final_managed_standing_m3 / 1e6 if pd.notna(row.final_managed_standing_m3) else 'n/a'} | "
            f"{row.initial_managed_stock_m3 / 1e6 if pd.notna(row.initial_managed_stock_m3) else 'n/a'} | "
            f"{row.stock_floor_ratio if pd.notna(row.stock_floor_ratio) else 'n/a'} | "
            f"{row.stock_floor_met} | {row.disposition} |"
        )
    lines += [
        "",
        "## Disposition counts",
        "",
    ]
    for key, value in counts.items():
        lines.append(f"- `{key}`: {value}")
    lines += [
        "",
        "The five instances whose annual targets are met still fail the 90%",
        "final-stock floor; they are **not** TSR-faithful. The 29 target",
        "failures are infeasible on the corrected BTC curves. Both groups are",
        "explicitly dispositioned, not validated.",
        "",
        "Resolving them requires a TSR decision: revise the AAC/stock-floor",
        "target, or accept a lower sustainable harvest. No further code-only",
        "fix can make the current targets feasible on these yields.",
    ]
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(frame[["tsa_code", "quality_tier", "stock_floor_ratio", "disposition"]].to_string(index=False))
    print(json.dumps({"counts": counts, "total": len(frame)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
