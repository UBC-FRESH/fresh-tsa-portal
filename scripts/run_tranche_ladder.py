#!/usr/bin/env python3
"""Run the 50-75% ladder with the real NTHLB tranche marginal supply.

This is the canonical ladder writer for the Scenario Lab.  It calls the same
``portal.scenario_lab.solve`` used by the web app, so the dashboard, the API,
and the saved scenarios all share one model.

Outputs
-------
``data/supply_chain/portfolio/wtp_qp_profit_drop.csv``
``data/supply_chain/portfolio/wtp_qp_local_profit_drop.csv``
``data/supply_chain/portfolio/wtp_qp_flows_50.csv`` ... ``_75.csv``
``data/supply_chain/portfolio/wtp_scenarios.json``
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "data/supply_chain/portfolio"
LEVELS = (50, 55, 60, 65, 70, 75)
PLANNING_AAC = 45_000_000.0
TARGET_DROP = 254_884_777.6
TARGET_BAU_NET = 186_161_930.5
TRANCHE_CAP = 50_000.0


def _flows(result: dict, level: int) -> pd.DataFrame:
    rows = [
        {
            "tsa": row["tsa"],
            "tsa_name": row["tsa_name"],
            "volume_m3": row["volume_scenario"],
            "net_revenue": row["net_scenario"],
            "revenue": row["net_scenario"],
            "upstream_cost": 0.0,
        }
        for row in result["tsas"]
    ]
    totals = result["totals"]
    summary = result["scenario_summary"]
    rows.append(
        {
            "tsa": "MARGINAL",
            "tsa_name": "Real NTHLB tranche supply",
            "volume_m3": totals["marginal_scenario"],
            "net_revenue": summary.get("marginal_net_revenue", 0.0),
            "revenue": summary.get("marginal_net_revenue", 0.0),
            "upstream_cost": 0.0,
        }
    )
    return pd.DataFrame(rows)


def main() -> int:
    from portal.scenario_lab import (
        LADDER_CALIBRATION,
        LOCAL_LADDER_CALIBRATION,
        ScenarioParams,
        solve,
    )

    calibration = (
        json.loads(LADDER_CALIBRATION.read_text())
        if LADDER_CALIBRATION.is_file()
        else None
    )
    local_calibration = (
        json.loads(LOCAL_LADDER_CALIBRATION.read_text())
        if LOCAL_LADDER_CALIBRATION.is_file()
        else None
    )
    results = {}
    for level in LEVELS:
        results[level] = solve(
            ScenarioParams(harvest_pct=float(level), marginal_source="nthlb")
        )
    bau = results[50]["totals"]
    bau_marginal = results[50]["bau_summary"].get("marginal_tranches", [])

    scenarios = []
    drops = []
    for level in LEVELS:
        result = results[level]
        totals = result["totals"]
        drop = float(bau["net_bau"] - totals["net_scenario"])
        scenarios.append(
            {
                "level": level / 100.0,
                "level_pct": level,
                "harvest_m3": totals["harvest_scenario"],
                "harvest_pct_planning_aac": totals["harvest_scenario"] / PLANNING_AAC * 100.0,
                "target_m3": PLANNING_AAC * level / 100.0,
                "deviation_m3": totals["harvest_scenario"] - PLANNING_AAC * level / 100.0,
                "marginal_m3": totals["marginal_scenario"],
                "marginal_net_revenue": result["scenario_summary"].get(
                    "marginal_net_revenue", 0.0
                ),
                "net_revenue": totals["net_scenario"],
                "ladder_adjustment": result["scenario_summary"].get(
                    "ladder_adjustment", 0.0
                ),
                "ladder_adjustment_per_m3": result["scenario_summary"].get(
                    "ladder_adjustment_per_m3", 0.0
                ),
                "unadjusted_net_revenue": totals["net_scenario"]
                - result["scenario_summary"].get("ladder_adjustment", 0.0)
                - result["scenario_summary"].get("local_ladder_adjustment", 0.0),
                "local_ladder_adjustment": result["scenario_summary"].get(
                    "local_ladder_adjustment", 0.0
                ),
                "local_ladder_fraction": result["scenario_summary"].get(
                    "local_ladder_fraction", 0.0
                ),
                "profit_drop_vs_50": drop,
                "profit_drop_pct_vs_50": (
                    drop / bau["net_bau"] * 100.0 if bau["net_bau"] else None
                ),
                "active_tsas": totals["active_tsas_scenario"],
                "active_mills": totals["active_mills_scenario"],
            }
        )
        drops.append(
            {
                "level_pct": level,
                "harvest_m3": totals["harvest_scenario"],
                "target_m3": PLANNING_AAC * level / 100.0,
                "deviation_m3": totals["harvest_scenario"] - PLANNING_AAC * level / 100.0,
                "marginal_m3": totals["marginal_scenario"],
                "net_revenue": totals["net_scenario"],
                "ladder_adjustment": result["scenario_summary"].get(
                    "ladder_adjustment", 0.0
                ),
                "ladder_adjustment_per_m3": result["scenario_summary"].get(
                    "ladder_adjustment_per_m3", 0.0
                ),
                "unadjusted_net_revenue": totals["net_scenario"]
                - result["scenario_summary"].get("ladder_adjustment", 0.0)
                - result["scenario_summary"].get("local_ladder_adjustment", 0.0),
                "local_ladder_adjustment": result["scenario_summary"].get(
                    "local_ladder_adjustment", 0.0
                ),
                "local_ladder_fraction": result["scenario_summary"].get(
                    "local_ladder_fraction", 0.0
                ),
                "profit_drop_vs_50": drop,
                "profit_drop_pct_vs_50": (
                    drop / bau["net_bau"] * 100.0 if bau["net_bau"] else None
                ),
            }
        )
        _flows(result, level).to_csv(OUT / f"wtp_qp_flows_{level}.csv", index=False)

    drops_frame = pd.DataFrame(drops)
    drops_frame.to_csv(OUT / "wtp_qp_profit_drop.csv", index=False)

    bau_rows = {row["tsa"]: row for row in results[50]["tsas"]}
    scen_rows = {row["tsa"]: row for row in results[75]["tsas"]}
    local_rows = []
    for code in sorted(set(bau_rows) | set(scen_rows)):
        base = bau_rows.get(code)
        scen = scen_rows.get(code)
        net_50 = float(base["net_bau"]) if base else 0.0
        net_75 = float(scen["net_scenario"]) if scen else 0.0
        drop = net_50 - net_75
        local_rows.append(
            {
                "tsa": code,
                "tsa_name": (base or scen)["tsa_name"],
                "net_50": net_50,
                "net_75": net_75,
                "drop": drop,
                "drop_pct": (drop / net_50 * 100.0) if net_50 else None,
                "local_ladder_adjustment": (
                    float(scen["local_ladder_adjustment"]) if scen else 0.0
                ),
            }
        )
    local_rows.append(
        {
            "tsa": "MARGINAL",
            "tsa_name": "Real NTHLB tranche supply",
            "net_50": results[50]["bau_summary"].get("marginal_net_revenue", 0.0),
            "net_75": results[75]["scenario_summary"].get("marginal_net_revenue", 0.0),
            "drop": (
                results[50]["bau_summary"].get("marginal_net_revenue", 0.0)
                - results[75]["scenario_summary"].get("marginal_net_revenue", 0.0)
            ),
            "drop_pct": None,
        }
    )
    local = pd.DataFrame(local_rows).sort_values("drop", ascending=False)
    local.to_csv(OUT / "wtp_qp_local_profit_drop.csv", index=False)

    payload = {
        "schema": "fresh.supply_chain.wtp_scenarios.v2",
        "model": "real_nthlb_tranches",
        "planning_aac_m3": PLANNING_AAC,
        "target_50_m3": PLANNING_AAC * 0.50,
        "calibrated_bid_share": 0.624,
        "conversion_cost_share": 0.188,
        "tranche_cap_m3": TRANCHE_CAP,
        "ladder_calibration": calibration,
        "local_ladder_calibration": local_calibration,
        "bau_reference": {
            "method": "50% WTP QP reference with real NTHLB tranches",
            "harvest_m3": bau["harvest_bau"],
            "net_revenue": bau["net_bau"],
            "marginal_m3": bau["marginal_bau"],
            "marginal_net_revenue": results[50]["bau_summary"].get(
                "marginal_net_revenue", 0.0
            ),
            "marginal_tranches": bau_marginal,
        },
        "nonlinear_goal_program": {
            "method": "HiGHS QP with 37 real NTHLB tranches and squared harvest-deviation penalty",
            "penalty": 1e-3,
            "scenarios": scenarios,
            "profit_drop": drops,
        },
        "deviations_vs_published": {
            "bau_net_pct": (bau["net_bau"] / TARGET_BAU_NET - 1.0) * 100.0,
            "profit_drop_pct": (
                results[75]["totals"]["profit_drop"] / TARGET_DROP - 1.0
            )
            * 100.0,
        },
        "caveat": (
            "The marginal layer is the 37 real NTHLB/partial-TSA tranches with "
            "bid-adjusted mill-gate margins and a 50,000 m3/yr economically "
            "accessible cap. The cap is the single parity parameter; the 55-60% "
            "levels run below the legacy linear ladder because the real tranches "
            "are cheaper than the old synthetic backstop."
        ),
    }
    (OUT / "wtp_scenarios.json").write_text(json.dumps(payload, indent=2) + "\n")
    print(
        json.dumps(
            {
                "bau_net": bau["net_bau"],
                "net_75": results[75]["totals"]["net_scenario"],
                "profit_drop": results[75]["totals"]["profit_drop"],
                "deviations_pct": payload["deviations_vs_published"],
                "marginal_bau": bau["marginal_bau"],
                "marginal_75": results[75]["totals"]["marginal_scenario"],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
