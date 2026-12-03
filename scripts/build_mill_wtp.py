#!/usr/bin/env python3
"""Compute per-mill maximum fibre willingness-to-pay (WTP).

The mill-gate boundary is:

    WTP = output revenue per m3 of fibre input - conversion cost per m3

Downstream lumber/pulp/panel sales and production are outside the model after
this point.  The forest-side objective is the payment for fibre delivered to the
mill gate, net of harvest, road, and haul costs.

Recovery and conversion assumptions
-----------------------------------
Sawmill: 0.50 m3 lumber + 0.20 odt chips + 0.09 odt sawdust per m3 log;
conversion cost is the median CLEWs processing-line cost converted at
0.212 mbf/m3.

Plywood/OSB: 0.50 m3 panel + 0.20 odt chips per m3 log; conversion cost is the
median CLEWs processing-line cost converted at 0.212 mbf/m3.

Pulp: 0.92 odt pulp per odt chip; conversion cost is the CLEWs BC-mini
technology value (35 CAD/odt chip).  The processing-line operating cost is
treated as an all-in cost and is not used as a conversion cost.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SPECS = ROOT / "data/supply_chain/facilities/clews_bc_facility_specs.csv"
PRICES = ROOT / "data/supply_chain/sorts/product_prices.csv"
OUT = ROOT / "data/supply_chain/facilities"

MBF_PER_M3_LOG = 0.212
SAWMILL_RECOVERY = 0.50
CHIP_RECOVERY = 0.20
SAWDUST_RECOVERY = 0.09
PANEL_RECOVERY = 0.50
PULP_RECOVERY = 0.92
PULP_CONVERSION_COST = 35.0


def main() -> int:
    """Write ``mill_wtp.csv`` and its summary.

    Returns
    -------
    int
        Process exit status.
    """
    prices = pd.read_csv(PRICES).set_index("product_id")["price"].to_dict()
    specs = pd.read_csv(SPECS).dropna(subset=["lat", "lon"]).copy()
    sawmill_revenue = (
        SAWMILL_RECOVERY * prices["lumber"]
        + CHIP_RECOVERY * prices["pulp_product"]
        + SAWDUST_RECOVERY * prices["pellets"]
    )
    panel_revenue = PANEL_RECOVERY * prices["plywood_panel"] + CHIP_RECOVERY * prices[
        "pulp_product"
    ]
    pulp_revenue = PULP_RECOVERY * prices["pulp_product"]

    rows = []
    for row in specs.itertuples(index=False):
        if row.facility_class == "SAW":
            revenue = sawmill_revenue
            conversion = 155.852787 * MBF_PER_M3_LOG
            capacity = float(row.log_infeed_m3_y)
        elif row.facility_class == "PLY":
            revenue = panel_revenue
            conversion = 195.183426 * MBF_PER_M3_LOG
            capacity = float(row.log_infeed_m3_y)
        elif row.facility_class == "OSB":
            revenue = panel_revenue
            conversion = 145.493656 * MBF_PER_M3_LOG
            capacity = float(row.log_infeed_m3_y)
        elif row.facility_class == "PAP":
            revenue = pulp_revenue
            conversion = PULP_CONVERSION_COST
            capacity = float(row.chip_infeed_bdmt_y)
        else:
            continue
        wtp = max(revenue - conversion, 0.0)
        if row.facility_class == "PAP":
            sawlog_wtp = 0.0
            pulp_wtp = wtp
        elif row.facility_class in {"PLY", "OSB"}:
            sawlog_wtp = wtp
            pulp_wtp = 0.0
        else:
            sawlog_wtp = wtp
            # Pulp logs at a sawmill do not earn the full lumber recovery.
            pulp_wtp = wtp * 0.50
        rows.append(
            {
                "facility_id": f"mill_{row.facility}",
                "facility": row.facility,
                "facility_class": row.facility_class,
                "capacity_m3_y": capacity,
                "output_revenue_per_m3_fibre": round(revenue, 3),
                "conversion_cost_per_m3_fibre": round(conversion, 3),
                "wtp_per_m3": round(wtp, 3),
                "sawlog_wtp_per_m3": round(sawlog_wtp, 3),
                "pulp_wtp_per_m3": round(pulp_wtp, 3),
                "source": "CLEWs processing lines, BC-mini technology flows, portal price table",
            }
        )
    frame = pd.DataFrame(rows)
    frame.to_csv(OUT / "mill_wtp.csv", index=False)
    summary = {
        "schema": "fresh.supply_chain.mill_wtp.v1",
        "facilities": int(len(frame)),
        "wtp_by_class": {
            str(key): round(float(value), 3)
            for key, value in frame.groupby("facility_class")["wtp_per_m3"].median().items()
        },
        "capacity_m3_y": round(float(frame["capacity_m3_y"].sum()), 1),
        "sawmill_revenue_per_m3_log": round(sawmill_revenue, 3),
        "panel_revenue_per_m3_log": round(panel_revenue, 3),
        "pulp_revenue_per_m3_chip": round(pulp_revenue, 3),
        "caveat": (
            "Pulp conversion cost uses the CLEWs BC-mini technology value; "
            "the processing-line cost is treated as an all-in cost."
        ),
    }
    (OUT / "mill_wtp_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
