#!/usr/bin/env python3
"""Calibrate a continuous marginal fibre supply to land the unconstrained
max-profit harvest exactly on 22.5M m3/yr.

The marginal supply has the net-margin curve ``m0*s - 0.5*k*s^2``.  The script
first solves the base WTP LP without the marginal supply, then bisects ``m0``
until the QP uses exactly the residual needed for 22.5M m3/yr.  The resulting
run is the unconstrained BAU reference.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/supply_chain/portfolio"
TARGET = 22_500_000.0
K = 1e-4


def main() -> int:
    """Calibrate and write the marginal supply parameters.

    Returns
    -------
    int
        Process exit status.
    """
    spec = importlib.util.spec_from_file_location("wtp", ROOT / "scripts/run_wtp_scenarios.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    supply = pd.read_csv(module.SUPPLY)
    facilities = module._facilities(0.38)
    keys, _distances, costs = module._variables(supply, facilities)
    _base_flows, base = module._solve_qp(
        supply,
        facilities,
        keys,
        costs,
        bid_share=0.624,
        target=None,
        penalty=1e-3,
        marginal_m0=None,
    )
    base_harvest = float(base["harvest_m3"])
    gap = TARGET - base_harvest
    print(f"base harvest {base_harvest:,.1f}; residual gap {gap:,.1f}")

    low, high = 0.0, 200.0
    history = []
    for _ in range(32):
        mid = (low + high) / 2.0
        _flows, summary = module._solve_qp(
            supply,
            facilities,
            keys,
            costs,
            bid_share=0.624,
            target=None,
            penalty=1e-3,
            marginal_m0=mid,
            marginal_k=K,
        )
        marginal = float(summary.get("marginal_m3", 0.0))
        history.append({"m0": mid, "marginal_m3": marginal})
        if marginal < gap:
            low = mid
        else:
            high = mid
    m0 = (low + high) / 2.0
    flows, summary = module._solve_qp(
        supply,
        facilities,
        keys,
        costs,
        bid_share=0.624,
        target=None,
        penalty=1e-3,
        marginal_m0=m0,
        marginal_k=K,
    )
    payload = {
        "schema": "fresh.supply_chain.marginal_supply.v1",
        "bid_share": 0.624,
        "cost_share": 0.38,
        "penalty": 1e-3,
        "marginal_k": K,
        "marginal_m0": m0,
        "base_harvest_m3": base_harvest,
        "residual_gap_m3": gap,
        "base_net_revenue": base["net_revenue"],
        "unconstrained_harvest_m3": summary["harvest_m3"],
        "unconstrained_marginal_m3": summary["marginal_m3"],
        "unconstrained_net_revenue": summary["net_revenue"],
        "harvest_gap_m3": summary["harvest_m3"] - TARGET,
        "profit_gap_vs_base": summary["net_revenue"] - base["net_revenue"],
        "history": history,
    }
    (OUT / "marginal_supply.json").write_text(json.dumps(payload, indent=2) + "\n")
    flows.to_csv(OUT / "wtp_bau_unconstrained.csv", index=False)
    print(json.dumps({k: payload[k] for k in (
        "marginal_m0", "base_harvest_m3", "residual_gap_m3",
        "unconstrained_harvest_m3", "unconstrained_marginal_m3",
        "unconstrained_net_revenue", "harvest_gap_m3", "profit_gap_vs_base"
    )}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
