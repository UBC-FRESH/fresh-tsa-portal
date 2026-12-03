#!/usr/bin/env python3
"""Build mill-economics values and a mill-margin max-profit scenario.

The log-gate pilot uses CAD 95/m3 sawlog and CAD 45/m3 pulp.  This script adds
the licensee's finished-product view: CLEWs recovery coefficients (lumber,
chips, sawdust, plywood/veneer) times the finished-product price table, minus
the CLEWs operating cost.  The result is a net mill-gate value per m3 of log.

Outputs
-------
``data/supply_chain/facilities/mill_economics.csv``
``scenarios/industrial/tsa27/scenario_max_profit_mill_margin.yaml``
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
PRICES = ROOT / "data/supply_chain/sorts/product_prices.csv"
SCENARIO = ROOT / "scenarios/industrial/tsa27/scenario_max_profit.yaml"
SPECS = ROOT / "scenarios/industrial/tsa27/facility_specs.csv"
OUT = ROOT / "data/supply_chain/facilities"


def main() -> int:
    """Write the mill-economics table and scenario variant.

    Returns
    -------
    int
        Process exit status.
    """
    prices = pd.read_csv(PRICES).set_index("product_id")["price"].to_dict()
    specs = pd.read_csv(SPECS)

    # CLEWs BC-mini technology flows for an interior sawmill, converted to a
    # per-m3-of-log basis.  Operating cost is the CLEWs $/mbf value converted
    # with 0.212 mbf per m3 of log.
    sawmill_revenue = (
        0.50 * prices["lumber"]
        + 0.20 * prices["pulp_product"]
        + 0.09 * prices["pellets"]
    )
    sawmill_cost = 155.852787 * 0.212
    plywood_revenue = 0.50 * prices["plywood_panel"] + 0.20 * prices["pulp_product"]
    plywood_cost = 195.183426 * 0.212

    rows = []
    for row in specs.itertuples(index=False):
        if row.facility_class == "SAW":
            sawlog_value = sawmill_revenue - sawmill_cost
            pulp_value = 25.0
        elif row.facility_class == "PLY":
            sawlog_value = plywood_revenue - plywood_cost
            pulp_value = 0.0
        elif row.facility_class == "OSB":
            sawlog_value = 150.0
            pulp_value = 0.0
        elif row.facility_class == "PAP":
            sawlog_value = 0.0
            pulp_value = 45.0
        else:
            continue
        rows.append(
            {
                "facility_id": f"mill_{row.facility}",
                "facility_class": row.facility_class,
                "sawlog_net_value_per_m3": round(sawlog_value, 3),
                "pulp_net_value_per_m3": round(pulp_value, 3),
                "sawmill_gross_revenue_per_m3_log": round(sawmill_revenue, 3),
                "sawmill_operating_cost_per_m3_log": round(sawmill_cost, 3),
                "source": "CLEWs BC-mini technology flows and market prices; TSA 27 facility specs",
            }
        )
    economics = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    economics.to_csv(OUT / "mill_economics.csv", index=False)

    scenario = yaml.safe_load(SCENARIO.read_text())
    values = economics.set_index("facility_id")
    for row in scenario["facility_demand"]:
        facility = values.loc[row["facility_id"]]
        row["value_per_m3"] = round(
            float(facility["sawlog_net_value_per_m3"])
            if row["product_id"] == "sawlog"
            else float(facility["pulp_net_value_per_m3"]),
            3,
        )
    output = SCENARIO.parent / "scenario_max_profit_mill_margin.yaml"
    output.write_text(yaml.safe_dump(scenario, sort_keys=False))

    summary = {
        "schema": "fresh.supply_chain.mill_economics.v1",
        "facilities": int(len(economics)),
        "sawmill_gross_revenue_per_m3_log": round(sawmill_revenue, 3),
        "sawmill_operating_cost_per_m3_log": round(sawmill_cost, 3),
        "sawmill_net_value_per_m3_log": round(sawmill_revenue - sawmill_cost, 3),
        "plywood_net_value_per_m3_log": round(plywood_revenue - plywood_cost, 3),
        "pulp_net_value_per_m3": 25.0,
        "note": "Net values are planning estimates, not mill-contract prices.",
    }
    (OUT / "mill_economics_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
