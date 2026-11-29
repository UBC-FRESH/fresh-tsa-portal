#!/usr/bin/env python3
"""Build the base-case rollout report from profiles, seeds and optimizer runs."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INST = ROOT.parent / "tsa-instances-consistent"
OUT = ROOT / "docs" / "BASE_CASES.md"


def main() -> None:
    rows = []
    for p in sorted((ROOT / "data" / "tsr" / "base_case_profiles").glob("tsa-*.json")):
        code = p.stem[4:]
        prof = json.loads(p.read_text())
        ws4 = INST / f"tsa-{code}" / "ws4"
        seed_path = ws4 / "schedules" / "base_case_seed.summary.json"
        seed = json.loads(seed_path.read_text()) if seed_path.exists() else {}
        opt_path = ws4 / "runs" / "base_case_opt" / "report_targets.csv"
        opt = pd.read_csv(opt_path) if opt_path.exists() else pd.DataFrame()
        rows.append(
            {
                "code": code,
                "name": prof["tsa_name"],
                "source_page": prof.get("source_page"),
                "profile_m3": round(sum(prof["annual_m3"]), 3),
                "seed_m3": seed.get("scheduled_total_m3"),
                "ratio": round(seed["scheduled_total_m3"] / sum(prof["annual_m3"]), 5) if seed else None,
                "feasible": seed.get("feasible"),
                "opt_periods": len(opt),
                "opt_below": int((opt["status"] == "below").sum()) if len(opt) else None,
            }
        )
    frame = pd.DataFrame(rows)
    lines = [
        "# TSA base-case rollout",
        "",
        "200-year horizon, 20 ten-year accounting periods.",
        "",
        "| TSA | Name | Source page | Profile Mm³ | Seed Mm³ | Seed/profile | Feasible | Opt periods | Opt below |",
        "|---|---|---:|---:|---:|---:|---|---:|---:|",
    ]
    for row in frame.itertuples(index=False):
        profile = f"{row.profile_m3 / 1e6:,.1f}" if row.profile_m3 else ""
        seed = f"{row.seed_m3 / 1e6:,.1f}" if row.seed_m3 else "—"
        ratio = f"{row.ratio:.4f}" if row.ratio else "—"
        lines.append(
            f"| {row.code} | {row.name} | {row.source_page or ''} | {profile} | {seed} | {ratio} | "
            f"{row.feasible} | {row.opt_periods or 0} | {row.opt_below if row.opt_below is not None else '—'} |"
        )
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
