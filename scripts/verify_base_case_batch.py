#!/usr/bin/env python3
"""Verify the batch of TSA base-case targets, seeds and optimization runs."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
INST = ROOT.parent / "tsa-instances-consistent"
OUT = ROOT / "data" / "tsr" / "base_case_verification.csv"


def main() -> None:
    rows = []
    for profile_path in sorted((ROOT / "data" / "tsr" / "base_case_profiles").glob("tsa-*.json")):
        code = profile_path.stem[4:]
        profile = json.loads(profile_path.read_text())
        ws4 = INST / f"tsa-{code}" / "ws4"
        targets_path = ws4 / "targets" / "base_case.yaml"
        seed_summary = ws4 / "schedules" / "base_case_seed.summary.json"
        opt_targets = ws4 / "runs" / "base_case_opt" / "report_targets.csv"
        target_count = 0
        widths = set()
        if targets_path.exists():
            data = yaml.safe_load(targets_path.read_text()) or {}
            targets = data.get("targets", [])
            target_count = len(targets)
            widths = {int(t.get("period_width", 1)) for t in targets}
        seed = json.loads(seed_summary.read_text()) if seed_summary.exists() else {}
        opt = pd.read_csv(opt_targets) if opt_targets.exists() else pd.DataFrame()
        rows.append(
            {
                "tsa_code": code,
                "tsa_name": profile["tsa_name"],
                "profile_total_m3": round(sum(profile["annual_m3"]), 3),
                "targets": target_count,
                "period_widths": ",".join(str(x) for x in sorted(widths)),
                "seed_total_m3": seed.get("scheduled_total_m3"),
                "seed_feasible": seed.get("feasible"),
                "opt_targets": len(opt),
                "opt_met_or_above": int((opt["status"].isin(["met", "above"]).sum())) if len(opt) else 0,
                "opt_below": int((opt["status"] == "below").sum()) if len(opt) else 0,
            }
        )
    frame = pd.DataFrame(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(OUT, index=False)
    print(frame.to_string(index=False))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
