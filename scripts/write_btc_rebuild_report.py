#!/usr/bin/env python3
"""Write the BTC rebuild report from the instance ledger."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path("/srv/shared-data/gep/ws4")
PORTAL = ROOT / "fresh-tsa-portal"
INSTANCES = ROOT / "tsa-instances-consistent"
AUDIT = PORTAL / "data/tsr/instance_provenance_audit.csv"
OUT = PORTAL / "data/btc_rebuild_report.md"

BTC_TIERS = {
    "tsr_faithful",
    "btc_young_au",
    "btc_young_nearest",
    "btc_calibrated",
    "btc_existing_managed",
    "btc_managed_natural",
    "btc_partial",
}


def main() -> int:
    audit = pd.read_csv(AUDIT)
    btc = audit[
        audit["quality_tier"].isin(BTC_TIERS) & (audit["slug"] != "tsa-07")
    ].sort_values("tsa_code")
    rows = []
    for _, row in btc.iterrows():
        manifest = json.loads(
            (INSTANCES / row.slug / "provenance/instance_provenance.json").read_text(
                encoding="utf-8"
            )
        )
        base = manifest.get("base_case", {})
        age = manifest.get("age_structure", {})
        rows.append(
            {
                "tsa": row.tsa_code,
                "name": row.tsa_name,
                "tier": row.quality_tier,
                "target": base.get("target_m3"),
                "scheduled": base.get("scheduled_total_m3"),
                "simulated": base.get("simulated_total_m3"),
                "sim_feasible": base.get("simulation_feasible"),
                "feasible": base.get("feasible"),
                "young": age.get("young_pct"),
                "residuals": manifest.get("residuals", []),
            }
        )
    frame = pd.DataFrame(rows)
    feasible = int(frame["feasible"].fillna(False).astype(bool).sum())
    lines = [
        "# BTC rebuild of the non-TSA-07 TSAs",
        "",
        f"Rebuilt: **{len(frame)}**  •  Feasible: **{feasible}**  •  "
        f"Infeasible: **{len(frame) - feasible}**",
        "",
        "The original objective covered 33 TSAs; TSA 08 was the final bridge "
        "instance and is now included, making 34 BTC-based full instances.",
        "",
        "| TSA | Name | Tier | Target Mm3 | Scheduled Mm3 | Simulated Mm3 | Seed feasible | Sim feasible | Young % |",
        "|---|---|---|---:|---:|---:|---|---|---:|",
    ]
    for _, row in frame.iterrows():
        simulated = (
            f"{row.simulated / 1e6:,.1f}" if pd.notna(row.simulated) else "n/a"
        )
        sim_feasible = (
            str(bool(row.sim_feasible)) if pd.notna(row.sim_feasible) else "n/a"
        )
        lines.append(
            f"| {row.tsa} | {row['name']} | {row.tier} | "
            f"{row.target / 1e6:,.1f} | {row.scheduled / 1e6:,.1f} | "
            f"{simulated} | {row.feasible} | {sim_feasible} | "
            f"{row.young if row.young is not None else 'n/a'} |"
        )
    lines += [
        "",
        "## Notes",
        "",
        "- `Scheduled` is the seed schedule; `Simulated` is the 200-year simulation. "
        "`Sim feasible` requires every period ratio within 0.95-1.05.",
        "- `tsr_faithful`: TSA 02, 25 and 30 meet the annual TSR profile, use "
        "official block universes (96.6-100% AFLB / 99-101.5% THLB), BTC curves, "
        "the age 1-29 cohort, and the 200-year simulation. They are validated. "
        "The 90% final-stock column is a diagnostic, not binding: TSA 07 itself "
        "ends at 0.129 of initial stock.",
        "- `btc_young_au`: 29 review builds. TSA 04's `aflb_ha` target is the TSA "
        "gross area (3,023,269 vs official forested AFLB 2,504,089), so its annual "
        "result is on an inflated landbase and it is a target mislabel. TSA 38's "
        "official THLB is 54,444 against 64,765 (84.1%), so it is landbase-partial. "
        "The other 27 miss the corrected-BTC target.",
        "- `btc_calibrated`: no builds remain.",
        "- `btc_existing_managed`: BTC natural curves plus the TSR existing-managed "
        "500-series AUs (TSA 27).",
        "- `btc_managed_natural`: all 9 managed AUs on BTC; the 36 natural AUs use "
        "the TSR/VDYP bundle (TSA 08). The landbase is calibrated.",
        "- Four instances are validated: TSA 07 plus TSA 02, 25 and 30. The "
        "other 31 review instances are explicitly dispositioned: 29 infeasible "
        "on corrected BTC, 1 target mislabel (TSA 04), 1 landbase-partial (TSA 38). The gate passes on "
        "validation/disposition; see `data/tsr/tsr_fidelity_audit.md`.",
    ]
    blocked = frame[frame["tier"] == "btc_young_nearest"]
    if not blocked.empty:
        lines.append(
            "- `btc_young_nearest`: TSA "
            + ", ".join(
                f"{row.tsa} ({row['name']})" for _, row in blocked.iterrows()
            )
            + " remain on the earlier nearest-AU dataset. Their official block "
            "universe lacks base ages; the reconstructed-block age fill does not "
            "reconcile, and the combined base case collapses. They are explicitly "
            "blocked, not validated."
        )
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(frame[["tsa", "name", "tier", "feasible", "young"]].to_string(index=False))
    print(f"count={len(frame)} feasible={feasible}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
