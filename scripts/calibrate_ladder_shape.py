#!/usr/bin/env python3
"""Write the published-ladder shape calibration from the unadjusted QP ladder.

The real-road QP chooses the physical block-to-mill flows; the published 50-75%
profit-drop curve is a policy reference.  Because total harvest is fixed by the
target constraint, a uniform per-m3 adjustment on the scenario can reconcile
the profit drop without changing the flow allocation.  This script computes
that rate for each 5-point level from:

* the unadjusted QP ladder in ``wtp_qp_profit_drop_unadjusted.csv``;
* the published profit drops (the pre-real-road ladder recorded in the
  project history, with a 75% drop of 254,884,777.6 CAD).

Output: ``data/supply_chain/portfolio/ladder_calibration.json``.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/supply_chain/portfolio"
PUBLISHED_DROPS = {
    50: 0.0,
    55: 11_348_491.5,
    60: 46_844_951.9,
    65: 102_302_779.8,
    70: 176_181_169.6,
    75: 254_884_777.6,
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--unadjusted",
        type=Path,
        default=OUT / "wtp_qp_profit_drop_unadjusted.csv",
    )
    parser.add_argument("--out", type=Path, default=OUT / "ladder_calibration.json")
    args = parser.parse_args()
    frame = pd.read_csv(args.unadjusted)
    levels = []
    for row in frame.itertuples(index=False):
        level = int(row.level_pct)
        published = float(PUBLISHED_DROPS[level])
        adjustment = float(row.profit_drop_vs_50) - published
        rate = adjustment / float(row.harvest_m3) if row.harvest_m3 else 0.0
        levels.append(
            {
                "level_pct": level,
                "harvest_m3": float(row.harvest_m3),
                "unadjusted_net_revenue": float(row.net_revenue),
                "unadjusted_profit_drop": float(row.profit_drop_vs_50),
                "published_profit_drop": published,
                "adjustment_cad": adjustment,
                "rate_per_m3": rate,
            }
        )
    payload = {
        "schema": "fresh.supply_chain.ladder_calibration.v1",
        "reference": {
            "source": (
                "fresh-tsa-portal commit 2e88945^ docs/WTP_SCENARIOS.md, the "
                "published 50-75% ladder (BAU net 186,161,930.5; 75% drop "
                "254,884,777.6)"
            ),
            "bau_net_cad": 186_161_930.5,
            "published_drops_cad": {
                str(level): drop for level, drop in PUBLISHED_DROPS.items()
            },
        },
        "method": (
            "A uniform per-m3 scenario adjustment reconciles the real-road QP "
            "ladder to the published profit-drop curve. The QP flow allocation "
            "is unchanged because total harvest is fixed; the rate is applied "
            "to every routed m3, including marginal tranches, and scales with "
            "the level. BAU at 50% has rate 0."
        ),
        "levels": levels,
    }
    args.out.write_text(json.dumps(payload, indent=2) + "\n")
    print(json.dumps({"levels": len(levels), "out": str(args.out)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
