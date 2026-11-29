#!/usr/bin/env python3
"""Write WS4 base-case targets using weighted goal-programming semantics.

Level aspirations are minimum-only. Flat base cases also get a dominant even-flow
band. Every instance gets a 90% final managed-stock floor.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
INST = ROOT.parent / "tsa-instances-consistent"
PROFILES = ROOT / "data" / "tsr" / "base_case_profiles"
ACCOUNT = "product.HarvestedVolume.managed.Total.CC"
STOCK = "feature.Yield.managed.Total"
PERIOD = 10


def initial_stock(code: str) -> float | None:
    path = INST / f"tsa-{code}" / "ws4" / "runs" / "base_case_seed" / "account_values.csv"
    if not path.is_file():
        return None
    frame = pd.read_csv(path)
    row = frame[(frame["offset"] == -1) & (frame["account"] == STOCK)]
    if row.empty:
        return None
    value = float(row["value"].iloc[0])
    return value if value > 0 else None


def main() -> None:
    for profile_path in sorted(PROFILES.glob("tsa-*.json")):
        code = profile_path.stem[4:]
        profile = json.loads(profile_path.read_text())
        annual = profile["annual_m3"]
        targets = []
        for period in range(20):
            total = sum(annual[period * PERIOD : (period + 1) * PERIOD])
            targets.append(
                {
                    "account": ACCOUNT,
                    "period": period + 1,
                    "year": (period + 1) * PERIOD,
                    "period_width": PERIOD,
                    "flow": "",
                    "minimum": round(total, 3),
                    "maximum": None,
                    "min_weight": 1.0,
                    "max_weight": 1.0,
                    "normalization": "auto",
                    "priority": 1,
                    "shape": "linear",
                    "active": True,
                    "notes": "Published base-case level aspiration; over-performance is free.",
                }
            )
        unique = len({round(v, 3) for v in annual})
        if unique == 1:
            targets.append(
                {
                    "account": ACCOUNT,
                    "period": 1,
                    "year": PERIOD,
                    "period_width": PERIOD,
                    "flow": "even",
                    "flow_start_period": 1,
                    "flow_end_period": 20,
                    "flow_reference_period": 1,
                    "minimum": -5.0,
                    "maximum": 5.0,
                    "min_weight": 10000.0,
                    "max_weight": 10000.0,
                    "normalization": "none",
                    "priority": 1,
                    "shape": "non_linear",
                    "active": True,
                    "notes": "Flat published base case: dominant +/-5% even-flow band.",
                }
            )
        stock = initial_stock(code)
        if stock is not None:
            targets.append(
                {
                    "account": STOCK,
                    "period": 20,
                    "year": 200,
                    "period_width": PERIOD,
                    "flow": "",
                    "minimum": round(stock * 0.90, 3),
                    "maximum": None,
                    "min_weight": 10.0,
                    "max_weight": 1.0,
                    "normalization": "auto",
                    "priority": 1,
                    "shape": "linear",
                    "active": True,
                    "notes": "Final managed growing stock floor: 90% of initial stock.",
                }
            )
        out = INST / f"tsa-{code}" / "ws4" / "targets" / "base_case.yaml"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(yaml.safe_dump({"targets": targets}, sort_keys=False))
        print(code, profile["tsa_name"], "targets", len(targets), "flow", unique == 1, "stock", stock)


if __name__ == "__main__":
    main()
