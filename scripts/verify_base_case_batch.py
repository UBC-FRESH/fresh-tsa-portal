#!/usr/bin/env python3
"""Verify state-watch base-case runs, level targets, and the 90% stock floor."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
INST = ROOT.parent / "tsa-instances-consistent"
OUT = ROOT / "data" / "tsr" / "base_case_verification.csv"
ACCOUNT = "product.HarvestedVolume.managed.Total.CC"
STOCK = "feature.Yield.managed.Total"


def main() -> None:
    rows = []
    for profile_path in sorted((ROOT / "data" / "tsr" / "base_case_profiles").glob("tsa-*.json")):
        code = profile_path.stem[4:]
        profile = json.loads(profile_path.read_text())
        ws4 = INST / f"tsa-{code}" / "ws4"
        targets_path = ws4 / "targets" / "base_case.yaml"
        run = ws4 / "runs" / "base_case_state_seeded"
        summary_path = run / "summary.json"
        accounts_path = run / "account_values.csv"
        targets = []
        if targets_path.exists():
            targets = (yaml.safe_load(targets_path.read_text()) or {}).get("targets", [])
        summary = json.loads(summary_path.read_text()) if summary_path.exists() else {}
        levels_below = 0
        flow_ok = None
        flow_max_deviation = None
        stock_ok = None
        stock_ratio = None
        if accounts_path.exists():
            frame = pd.read_csv(accounts_path)
            harvest = frame[frame["account"] == ACCOUNT]
            by_offset = harvest.groupby("offset")["value"].sum()
            level_targets = [t for t in targets if not t.get("flow") and t.get("account") == ACCOUNT]
            for target in level_targets:
                p = int(target["period"])
                width = int(target.get("period_width", 1))
                value = float(by_offset.reindex(range((p - 1) * width, p * width)).fillna(0).sum())
                if value < float(target["minimum"]) * 0.99:
                    levels_below += 1
            flow_targets = [t for t in targets if t.get("flow") and t.get("account") == ACCOUNT]
            if flow_targets:
                flow_ok = True
                flow_max_deviation = 0.0
                for target in flow_targets:
                    width = int(target.get("period_width", 1))
                    start = int(target.get("flow_start_period", 1))
                    end = int(target.get("flow_end_period", 20))
                    values = [
                        float(by_offset.reindex(range((p - 1) * width, p * width)).fillna(0).sum())
                        for p in range(start, end + 1)
                    ]
                    if target["flow"] == "even":
                        ref_period = int(target.get("flow_reference_period", end))
                        ref_value = float(
                            by_offset.reindex(
                                range((ref_period - 1) * width, ref_period * width)
                            ).fillna(0).sum()
                        )
                        if ref_value <= 0:
                            ok = False
                            deviation = float("inf")
                        else:
                            deviation = max(abs(100.0 * (v - ref_value) / ref_value) for v in values)
                            limit = max(
                                abs(float(target.get("minimum", 0.0))),
                                abs(float(target.get("maximum", 0.0) or 0.0)),
                            )
                            ok = deviation <= limit + 1e-9
                    elif target["flow"] == "ndy":
                        deviation = max(
                            [
                                100.0 * (values[i - 1] - values[i]) / values[i - 1]
                                for i in range(1, len(values))
                                if values[i - 1] > 0 and values[i] < values[i - 1]
                            ]
                            or [0.0]
                        )
                        ok = all(values[i] >= values[i - 1] - 1e-6 for i in range(1, len(values)))
                    else:
                        ok = False
                        deviation = float("inf")
                    flow_ok = flow_ok and ok
                    flow_max_deviation = max(flow_max_deviation, deviation)
            final_stock = float(
                frame[(frame["offset"] == 199) & (frame["account"] == STOCK)]["value"].sum()
            )
            initial_stock = float(
                frame[(frame["offset"] == -1) & (frame["account"] == STOCK)]["value"].sum()
            )
            stock_ratio = final_stock / initial_stock if initial_stock else None
            stock_ok = stock_ratio is not None and stock_ratio >= 0.90
        seed_path = ws4 / "schedules" / "base_case_seed.summary.json"
        seed = json.loads(seed_path.read_text()) if seed_path.exists() else {}
        seed_total = seed.get("scheduled_total_m3")
        seed_ratio = seed_total / sum(profile["annual_m3"]) if seed_total else None
        rows.append(
            {
                "tsa_code": code,
                "tsa_name": profile["tsa_name"],
                "run_id": "base_case_state_seeded",
                "run_type": "seeded_state_refinement",
                "engine": summary.get("engine"),
                "metaheuristic": summary.get("metaheuristic"),
                "iterations": summary.get("iterations"),
                "objective": summary.get("verified_objective"),
                "exact_match": summary.get("exact_match"),
                "targets": len(targets),
                "levels_below": levels_below,
                "flow_ok": flow_ok,
                "flow_max_deviation_pct": (
                    round(flow_max_deviation, 4) if flow_max_deviation is not None else None
                ),
                "stock_ok": stock_ok,
                "final_stock_ratio": round(stock_ratio, 5) if stock_ratio is not None else None,
                "seed_total_m3": seed_total,
                "seed_ratio": round(seed_ratio, 5) if seed_ratio is not None else None,
            }
        )
    frame = pd.DataFrame(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(OUT, index=False)
    print(frame.to_string(index=False))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
