#!/usr/bin/env python3
"""Re-check the joint bid/cost calibration against the real marginal layer.

The original joint grid in ``scripts/calibrate_wtp.py`` targets the LP harvest
without the marginal supply.  Once the real NTHLB layer is added, marginal
fibre substitutes some inframarginal volume, so the LP base plus ``m0/k`` is not
the same as the QP unconstrained BAU.  This script evaluates the candidate
pairs with the QP itself and records the accepted pair.

Output: ``data/supply_chain/portfolio/wtp_recalibration.json``.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "data/supply_chain/portfolio"
TARGET_HARVEST = 22_500_000.0
TARGET_BAU_NET = 186_161_930.5
TARGET_DROP = 254_884_777.6
PLANNING_AAC = 45_000_000.0
CANDIDATES = [(0.624, 0.38), (0.621, 0.37)]


def _wtp_module():
    spec = importlib.util.spec_from_file_location(
        "wtp", ROOT / "scripts/run_wtp_scenarios.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    from portal.scenario_lab import ScenarioParams, solve

    wtp = _wtp_module()
    supply = pd.read_csv(wtp.SUPPLY)
    marginal = json.loads((OUT / "marginal_supply.json").read_text())
    m0 = float(marginal["marginal_m0"])
    k = float(marginal["marginal_k"])
    records = []
    for bid_share, cost_share in CANDIDATES:
        facilities = wtp._facilities(cost_share)
        keys, _distances, costs = wtp._variables(supply, facilities)
        _flows, unconstrained = wtp._solve_qp(
            supply,
            facilities,
            keys,
            costs,
            bid_share=bid_share,
            target=None,
            penalty=1e-3,
            marginal_m0=m0,
            marginal_k=k,
        )
        totals = solve(
            ScenarioParams(
                harvest_pct=75.0,
                bid_share=bid_share,
                cost_share=cost_share,
                marginal_source="nthlb",
            )
        )["totals"]
        harvest = float(unconstrained["harvest_m3"])
        record = {
            "bid_share": bid_share,
            "cost_share": cost_share,
            "unconstrained_bau_m3": harvest,
            "unconstrained_bau_pct_of_45m": harvest / PLANNING_AAC * 100.0,
            "bau_net_cad": float(totals["net_bau"]),
            "net_75_cad": float(totals["net_scenario"]),
            "profit_drop_cad": float(totals["profit_drop"]),
        }
        record["accepted"] = (
            abs(harvest - TARGET_HARVEST) <= 0.001 * PLANNING_AAC
            and abs(totals["profit_drop"] - TARGET_DROP) / TARGET_DROP < 0.01
        )
        records.append(record)
    accepted = next((row for row in records if row["accepted"]), records[0])
    payload = {
        "schema": "fresh.supply_chain.wtp_recalibration.v1",
        "real_marginal_source": "data/supply_chain/portfolio/real_marginal_supply.json",
        "target": {
            "bau_harvest_m3": TARGET_HARVEST,
            "bau_harvest_pct_of_45m": 50.0,
            "bau_net_cad": TARGET_BAU_NET,
            "profit_drop_cad": TARGET_DROP,
        },
        "accepted": accepted,
        "deviations_pct": {
            "bau_net": (accepted["bau_net_cad"] / TARGET_BAU_NET - 1.0) * 100.0,
            "profit_drop": (accepted["profit_drop_cad"] / TARGET_DROP - 1.0) * 100.0,
            "bau_harvest_of_45m": accepted["unconstrained_bau_pct_of_45m"] - 50.0,
        },
        "candidates": records,
        "method": (
            "The QP is evaluated with the real marginal layer. The accepted pair "
            "must keep the unconstrained BAU within 0.1% of 22.5M m3/yr and the "
            "75% profit drop within 1% of the published estimate."
        ),
    }
    (OUT / "wtp_recalibration.json").write_text(json.dumps(payload, indent=2) + "\n")
    print(json.dumps({key: payload[key] for key in ("accepted", "deviations_pct")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
