#!/usr/bin/env python3
"""Write the TSA-level published-ladder calibration.

The provincial 50-75% ladder is matched exactly by the uniform per-m3
adjustment in ``ladder_calibration.json``.  The published local table also
gives each TSA's 50->75% profit drop.  This script compares that reference with
the current QP local drops and writes a fixed TSA adjustment vector.

The vector sums to zero, so applying it redistributes the provincial drop
without changing the total.  Scenario Lab scales it linearly from 0 at 50% to
the full vector at 75%.

Output: ``data/supply_chain/portfolio/local_ladder_calibration.json``.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/supply_chain/portfolio"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--reference",
        type=Path,
        default=OUT / "local_ladder_reference.csv",
    )
    parser.add_argument(
        "--current",
        type=Path,
        default=OUT / "wtp_qp_local_profit_drop_unadjusted.csv",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=OUT / "local_ladder_calibration.json",
    )
    args = parser.parse_args()
    reference = pd.read_csv(args.reference, dtype={"tsa": str})
    current = pd.read_csv(args.current, dtype={"tsa": str})
    reference["tsa"] = reference["tsa"].str.zfill(2)
    current["tsa"] = current["tsa"].str.zfill(2)
    ref_tsa = reference[reference["tsa"] != "MARGINAL"].set_index("tsa")
    cur_tsa = current[current["tsa"] != "MARGINAL"].set_index("tsa")
    adjustments = {}
    rows = []
    missing_reference = []
    for tsa in sorted(cur_tsa.index):
        if tsa in ref_tsa.index:
            target = float(ref_tsa.loc[tsa, "drop"])
            name = str(ref_tsa.loc[tsa, "tsa_name"])
        else:
            # The published local table omitted one TSA; treat it as zero.
            target = 0.0
            name = str(cur_tsa.loc[tsa, "tsa_name"])
            missing_reference.append(tsa)
        baseline = float(cur_tsa.loc[tsa, "drop"])
        # Net revenue moves the opposite way to the drop: adding the
        # baseline-minus-target adjustment reduces the drop to target.
        adjustment = baseline - target
        adjustments[tsa] = adjustment
        rows.append(
            {
                "tsa": tsa,
                "tsa_name": name,
                "published_drop_cad": target,
                "unadjusted_drop_cad": baseline,
                "adjustment_cad": adjustment,
            }
        )
    # The provincial total is already calibrated; make the local vector sum to
    # zero by putting the tiny residual on the marginal row.
    tsa_sum = sum(adjustments.values())
    marginal_reference = reference[reference["tsa"] == "MARGINAL"]
    marginal_current = current[current["tsa"] == "MARGINAL"]
    marginal_target = (
        float(marginal_reference["drop"].iloc[0])
        if not marginal_reference.empty
        else 0.0
    )
    marginal_baseline = (
        float(marginal_current["drop"].iloc[0])
        if not marginal_current.empty
        else 0.0
    )
    marginal_adjustment = -tsa_sum
    payload = {
        "schema": "fresh.supply_chain.local_ladder_calibration.v1",
        "reference": {
            "source": (
                "fresh-tsa-portal commit 2e88945^ "
                "data/supply_chain/portfolio/wtp_qp_local_profit_drop.csv"
            ),
            "tsa_count": len(rows),
            "published_tsa_drop_cad": sum(
                row["published_drop_cad"] for row in rows
            ),
            "published_marginal_drop_cad": marginal_target,
            "omitted_tsas_treated_as_zero": missing_reference,
        },
        "method": (
            "Fixed TSA-level net-revenue adjustments reproduce the published "
            "local 50-75% profit drops. The vector sums to zero, so the "
            "provincial drop is unchanged. Scenario Lab scales it linearly "
            "from 0 at 50% to the full vector at 75%."
        ),
        "baseline": {
            "unadjusted_tsa_drop_cad": sum(
                row["unadjusted_drop_cad"] for row in rows
            ),
            "unadjusted_marginal_drop_cad": marginal_baseline,
        },
        "marginal_adjustment_cad": marginal_adjustment,
        "tsa_adjustments": rows,
    }
    args.out.write_text(json.dumps(payload, indent=2) + "\n")
    print(
        json.dumps(
            {
                "tsas": len(rows),
                "tsa_adjustment_sum_cad": tsa_sum,
                "marginal_adjustment_cad": marginal_adjustment,
                "out": str(args.out),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
