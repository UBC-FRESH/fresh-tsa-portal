#!/usr/bin/env python3
"""Write WS4 base-case targets using weighted goal-programming semantics.

Level aspirations are minimum-only. Flat base cases also get a dominant even-flow
band.

Ending inventory is expressed as a **non-declining-yield (NDY) flow target on
managed growing stock over the final periods**, not as an arbitrary final-stock
floor. The purpose is to stop a deterministic optimizer from harvesting
consequence-free volume in the last periods of a finite horizon: the NDY target
requires the stock series to be non-declining over the closing window, which is
the same formulation the WS4 reference uses (``ndy(periods-9, periods, -1)`` on
the growing-stock features over the last ten periods; the project default here is
the final five periods).

``--keep-floor`` retains the legacy 90% final-stock level target for provenance.
"""

from __future__ import annotations

import argparse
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


def build_targets(
    code: str, profile: dict, ndy_window: int, keep_floor: bool
) -> list[dict]:
    annual = profile["annual_m3"]
    periods = len(annual) // PERIOD
    targets: list[dict] = []
    for period in range(periods):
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
                "flow_end_period": periods,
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
    start = max(1, periods - ndy_window + 1)
    targets.append(
        {
            "account": STOCK,
            "period": 1,
            "year": PERIOD,
            "period_width": PERIOD,
            "flow": "ndy",
            "flow_start_period": start,
            "flow_end_period": periods,
            "minimum": 0.0,
            "maximum": None,
            "min_weight": 10.0,
            "max_weight": 1.0,
            "normalization": "auto",
            "priority": 1,
            "shape": "linear",
            "active": True,
            "notes": (
                f"Ending-inventory NDY: managed growing stock must not decline over "
                f"periods {start}-{periods} (final {periods - start + 1} periods). "
                "Mitigates deterministic end-of-horizon drawdown."
            ),
        }
    )
    if keep_floor:
        stock = initial_stock(code)
        if stock is not None:
            targets.append(
                {
                    "account": STOCK,
                    "period": periods,
                    "year": periods * PERIOD,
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
                    "notes": "Legacy final managed growing stock floor: 90% of initial stock.",
                }
            )
    return targets


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codes", nargs="*", default=None, help="TSA codes to write")
    parser.add_argument("--out-name", default="base_case.yaml")
    parser.add_argument("--ndy-window", type=int, default=5, help="final periods covered")
    parser.add_argument("--keep-floor", action="store_true")
    args = parser.parse_args()

    written = []
    for profile_path in sorted(PROFILES.glob("tsa-*.json")):
        code = profile_path.stem[4:]
        if args.codes and code not in {c.zfill(2) for c in args.codes}:
            continue
        profile = json.loads(profile_path.read_text())
        targets = build_targets(code, profile, args.ndy_window, args.keep_floor)
        out = INST / f"tsa-{code}" / "ws4" / "targets" / args.out_name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(yaml.safe_dump({"targets": targets}, sort_keys=False))
        written.append((code, len(targets), out))
        print(code, profile["tsa_name"], "targets", len(targets), "->", out)
    print(json.dumps({"written": len(written), "ndy_window": args.ndy_window}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
