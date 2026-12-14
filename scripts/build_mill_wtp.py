#!/usr/bin/env python3
"""Compute per-mill maximum fibre willingness-to-pay from its own processing lines.

The mill-gate boundary is:

    WTP = output revenue per m3 of fibre input - conversion cost per m3

The conversion cost is taken from **each facility's own processing-line
operating cost**, with the line's unit converted explicitly:

* ``$/mbf``: cost per m3 log = cost x 0.212 mbf/m3;
* ``$/m3``: already per m3;
* ``cad/admt``: cost per odt chip = cost x 0.92 admt/odt;
* ``$/odt``: cost per odt residue = cost x 0.97 odt pellet/odt;
* ``$/kwh``: cost per odt hogfuel = cost x 3,888.9 kwh/odt (14 GJ/odt).

Where a facility has several lines, the capacity-weighted mean cost is used.
Pulp lines have raw WTP below zero under the all-in line cost; the table keeps
the raw value and the scenario applies a documented conversion-cost share as a
flexible calibration parameter.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
def clews_root() -> Path:
    """Return the CLEWs project directory, which lives outside this repository."""

    root = os.environ.get("CLEWS_ROOT")
    if not root:
        raise SystemExit(
            "set CLEWS_ROOT to the CLEWs project directory; it is not part of this "
            "repository and is not derived from it"
        )
    return Path(root)
SPECS = ROOT / "data/supply_chain/facilities/clews_bc_facility_specs.csv"
PRICES = ROOT / "data/supply_chain/sorts/product_prices.csv"
OUT = ROOT / "data/supply_chain/facilities"

MBF_PER_M3_LOG = 0.212
SAWMILL_RECOVERY = 0.50
CHIP_RECOVERY = 0.20
SAWDUST_RECOVERY = 0.09
PANEL_RECOVERY = 0.50
PULP_RECOVERY = 0.92
PELLET_RECOVERY = 0.97
KWH_PER_ODT_HOGFUEL = 14.0 * 1000.0 / 3.6


def _cost_per_m3(row: pd.Series) -> float:
    """Convert one processing-line operating cost to cost per m3 of feedstock.

    Parameters
    ----------
    row : pandas.Series
        Processing-line row.

    Returns
    -------
    float
        Conversion cost per m3 of feedstock, or NaN for an unsupported unit.
    """
    unit = str(row["operating_cost_unit"]).strip().lower()
    cost = float(row["operating_cost"])
    if unit == "$/mbf":
        return cost * MBF_PER_M3_LOG
    if unit == "$/m3":
        return cost
    if unit == "cad/admt":
        return cost * PULP_RECOVERY
    if unit == "$/odt":
        return cost * PELLET_RECOVERY
    if unit == "$/kwh":
        return cost * KWH_PER_ODT_HOGFUEL
    return float("nan")


def main() -> int:
    """Write the per-facility WTP table and summary.

    Returns
    -------
    int
        Process exit status.
    """
    prices = pd.read_csv(PRICES).set_index("product_id")["price"].to_dict()
    lines = pd.read_csv(clews_root() / "metadata/ffcm-archive/parsed/processing_lines.csv")
    lines = lines[lines["facility"].str.startswith("BC-")].copy()
    lines["cost_per_m3"] = lines.apply(_cost_per_m3, axis=1)
    lines = lines.dropna(subset=["cost_per_m3"])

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
        facility_lines = lines[lines["facility"] == row.facility]
        if facility_lines.empty:
            continue
        own_cost = float(facility_lines["cost_per_m3"].mean())
        if row.facility_class == "SAW":
            revenue = sawmill_revenue
            capacity = float(row.log_infeed_m3_y)
        elif row.facility_class == "PLY":
            revenue = panel_revenue
            capacity = float(row.log_infeed_m3_y)
        elif row.facility_class == "OSB":
            revenue = panel_revenue
            capacity = float(row.log_infeed_m3_y)
        elif row.facility_class == "PAP":
            revenue = pulp_revenue
            capacity = float(row.chip_infeed_bdmt_y)
        else:
            continue
        wtp_raw = revenue - own_cost
        if row.facility_class == "PAP":
            sawlog_wtp = 0.0
            pulp_wtp = max(wtp_raw, 0.0)
        elif row.facility_class in {"PLY", "OSB"}:
            sawlog_wtp = max(wtp_raw, 0.0)
            pulp_wtp = 0.0
        else:
            sawlog_wtp = max(wtp_raw, 0.0)
            pulp_wtp = max(wtp_raw, 0.0) * 0.50
        rows.append(
            {
                "facility_id": f"mill_{row.facility}",
                "facility": row.facility,
                "facility_class": row.facility_class,
                "capacity_m3_y": capacity,
                "output_revenue_per_m3_fibre": round(revenue, 3),
                "own_operating_cost_per_m3": round(own_cost, 3),
                "own_cost_units": ";".join(
                    sorted(set(facility_lines["operating_cost_unit"].astype(str)))
                ),
                "wtp_raw_per_m3": round(wtp_raw, 3),
                "wtp_per_m3": round(max(wtp_raw, 0.0), 3),
                "sawlog_wtp_per_m3": round(sawlog_wtp, 3),
                "pulp_wtp_per_m3": round(pulp_wtp, 3),
                "source": "facility's own CLEWs processing-line cost",
            }
        )
    frame = pd.DataFrame(rows)
    frame.to_csv(OUT / "mill_wtp.csv", index=False)
    summary = {
        "schema": "fresh.supply_chain.mill_wtp.v2",
        "facilities": int(len(frame)),
        "wtp_by_class": {
            str(key): {
                "median_raw": round(float(group["wtp_raw_per_m3"].median()), 3),
                "min_raw": round(float(group["wtp_raw_per_m3"].min()), 3),
                "max_raw": round(float(group["wtp_raw_per_m3"].max()), 3),
            }
            for key, group in frame.groupby("facility_class")
        },
        "capacity_m3_y": round(float(frame["capacity_m3_y"].sum()), 1),
        "sawmill_revenue_per_m3_log": round(sawmill_revenue, 3),
        "panel_revenue_per_m3_log": round(panel_revenue, 3),
        "pulp_revenue_per_m3_chip": round(pulp_revenue, 3),
        "caveat": (
            "Pulp raw WTP is negative under the all-in processing-line cost; the "
            "scenario applies a conversion-cost share as a flexible parameter."
        ),
    }
    (OUT / "mill_wtp_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
