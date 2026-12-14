#!/usr/bin/env python3
"""Build the portal log-sort and price tables.

The log sorts follow the TSA 27 operational-pilot split: a sawlog stream and a
pulp stream.  The mill-gate prices are the pilot's explicit placeholders; the
finished-product prices are the CLEWs BC-mini market values, retained as
cross-checks rather than as a calibrated 2026 price forecast.

Outputs
-------
``data/supply_chain/sorts/log_sorts.csv``
``data/supply_chain/sorts/product_prices.csv``
``data/supply_chain/sorts/sort_recovery.csv``
"""

from __future__ import annotations

import json
import os
from pathlib import Path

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
TSA27 = ROOT.parent / "femic/external/femic-tsa27-instance/runtime/operational_pilot/cost_assumptions.csv"
OUT = ROOT / "data/supply_chain/sorts"


def main() -> int:
    """Write the sort and price tables.

    Returns
    -------
    int
        Process exit status.
    """
    OUT.mkdir(parents=True, exist_ok=True)
    costs = pd.read_csv(TSA27).set_index("category")["value_cad_2026"]
    market = pd.read_csv(
        clews_root() / "metadata/ffcm-archive/prototype-inputs/bc-mini/market.csv"
    ).set_index("product_commodity_id")

    sorts = pd.DataFrame(
        [
            {
                "sort_id": "sawlog",
                "product_id": "sawlog",
                "species_group": "mixed_conifer",
                "grade": "sawlog",
                "description": "Merchantable conifer sawlog, delivered to a sawmill or plywood/veneer mill.",
                "source": "TSA 27 operational pilot (femic-tsa27-instance)",
            },
            {
                "sort_id": "pulp",
                "product_id": "pulp",
                "species_group": "mixed_conifer",
                "grade": "pulp",
                "description": "Pulp log / chip stream delivered to a sawmill or pulp mill.",
                "source": "TSA 27 operational pilot (femic-tsa27-instance)",
            },
        ]
    )
    sorts.to_csv(OUT / "log_sorts.csv", index=False)

    prices = pd.DataFrame(
        [
            {
                "product_id": "sawlog",
                "price": float(costs["sawlog_price_per_m3"]),
                "unit": "CAD_per_m3",
                "vintage": "2026",
                "basis": "mill-gate log price",
                "source": "TSA 27 operational pilot placeholder",
            },
            {
                "product_id": "pulp",
                "price": float(costs["pulp_price_per_m3"]),
                "unit": "CAD_per_m3",
                "vintage": "2026",
                "basis": "mill-gate log price",
                "source": "TSA 27 operational pilot placeholder",
            },
            {
                "product_id": "lumber",
                "price": float(market.loc["lumber", "price"]),
                "unit": "CAD_per_m3",
                "vintage": "diagnostic",
                "basis": "finished product",
                "source": "CLEWs BC-mini market.csv (synthetic diagnostic)",
            },
            {
                "product_id": "pulp_product",
                "price": float(market.loc["pulp", "price"]),
                "unit": "CAD_per_odt",
                "vintage": "diagnostic",
                "basis": "finished product",
                "source": "CLEWs BC-mini market.csv (synthetic diagnostic)",
            },
            {
                "product_id": "pellets",
                "price": float(market.loc["pellets", "price"]),
                "unit": "CAD_per_odt",
                "vintage": "diagnostic",
                "basis": "finished product",
                "source": "CLEWs BC-mini market.csv (synthetic diagnostic)",
            },
            {
                "product_id": "bioenergy",
                "price": float(market.loc["bioenergy", "price"]),
                "unit": "CAD_per_GJ",
                "vintage": "diagnostic",
                "basis": "finished product",
                "source": "CLEWs BC-mini market.csv (synthetic diagnostic)",
            },
            {
                "product_id": "plywood_panel",
                "price": 350.0,
                "unit": "CAD_per_m3",
                "vintage": "placeholder",
                "basis": "finished product",
                "source": "Portal placeholder; no public BC panel price was acquired",
            },
        ]
    )
    prices.to_csv(OUT / "product_prices.csv", index=False)

    recovery = pd.DataFrame(
        [
            {
                "species_group": "conifer",
                "sawlog_share": 0.70,
                "pulp_share": 0.30,
                "source": "Portfolio planning assumption; TSA 27 pilot used a comparable two-sort split",
            },
            {
                "species_group": "hardwood",
                "sawlog_share": 0.00,
                "pulp_share": 1.00,
                "source": "Portfolio planning assumption; hardwood defaults to the pulp stream",
            },
        ]
    )
    recovery.to_csv(OUT / "sort_recovery.csv", index=False)

    summary = {
        "schema": "fresh.supply_chain.sorts.v1",
        "sorts": len(sorts),
        "prices": len(prices),
        "recovery_rows": len(recovery),
        "caveat": (
            "Sawlog and pulp prices are placeholders from the TSA 27 pilot. "
            "Finished-product prices are CLEWs diagnostic values, not 2026 forecasts."
        ),
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
