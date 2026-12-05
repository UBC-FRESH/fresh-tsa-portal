#!/usr/bin/env python3
"""Reconcile WS4 route accounts with the LP's block-route cost allocation.

The industrial LP and Scenario Lab price a block-to-facility route with the
``block_routes.csv`` columns ``build_cost_per_m3``, ``maintain_cost_per_m3``,
and ``haul_cost_per_m3``.  WS4 consumes the same rates through
``route_cost_allocation.csv`` and resolves the ``allocated_build`` and
``allocated_maintain`` route account kinds.

This script checks a WS4 run against the bundle:

* every routed block/facility pair has the same per-m3 build, maintain, and
  haul rates as ``block_routes.csv``;
* the WS4 ``route.Total.build`` and ``route.Total.maintain`` accounts equal the
  sum of the allocation table, not a repeated physical-segment charge;
* the physical route cost report and the raw segment totals are recorded for
  context.

Usage:
    python scripts/reconcile_ws4_route_costs.py \
        --bundle scenarios/industrial/tsa-01 \
        --run 50=runtime/industrial/tsa-01/ws4_route_recon_50 \
        --run 75=runtime/industrial/tsa-01/ws4_route_recon_75
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/supply_chain/portfolio"


def _rates(run: Path) -> pd.DataFrame:
    allocation = pd.read_csv(run / "route_allocation_values.csv")
    allocation["facility"] = allocation["destination"].str.removeprefix(
        "destination.mill_"
    )
    return allocation


def _reconcile(bundle: Path, run: Path, level: int) -> tuple[dict, pd.DataFrame]:
    routes = pd.read_csv(bundle / "block_routes.csv")
    blocks = pd.read_csv(bundle / "blocks.csv").set_index("block_id")["volume_m3"]
    allocation = _rates(run)
    merged = allocation.merge(
        routes[
            [
                "block_id",
                "facility",
                "build_cost_per_m3",
                "maintain_cost_per_m3",
                "haul_cost_per_m3",
            ]
        ],
        on=["block_id", "facility"],
        suffixes=("_ws4", "_lp"),
        how="left",
        validate="one_to_one",
    )
    if merged["build_cost_per_m3_lp"].isna().any():
        missing = merged.loc[
            merged["build_cost_per_m3_lp"].isna(), ["block_id", "facility"]
        ]
        raise ValueError(f"{level}%: allocation rows missing from block_routes:\n{missing}")
    merged["bundle_volume_m3"] = merged["block_id"].map(blocks)
    merged["build_cost_cad_lp"] = (
        merged["build_cost_per_m3_lp"] * merged["bundle_volume_m3"]
    )
    merged["maintain_cost_cad_lp"] = (
        merged["maintain_cost_per_m3_lp"]
        * merged["bundle_volume_m3"]
        * merged["routed_years"]
    )
    merged["build_cost_cad_residual"] = merged["build_cost"] - merged["build_cost_cad_lp"]
    merged["maintain_cost_cad_residual"] = (
        merged["maintain_cost"] - merged["maintain_cost_cad_lp"]
    )
    merged["haul_cost_per_m3_residual"] = (
        merged["haul_cost_per_m3_ws4"] - merged["haul_cost_per_m3_lp"]
    )
    residuals = {
        "build_cost_cad": {
            "max_abs": float(merged["build_cost_cad_residual"].abs().max()),
            "mean_abs": float(merged["build_cost_cad_residual"].abs().mean()),
        },
        "maintain_cost_cad": {
            "max_abs": float(merged["maintain_cost_cad_residual"].abs().max()),
            "mean_abs": float(merged["maintain_cost_cad_residual"].abs().mean()),
        },
        "haul_cost_per_m3": {
            "max_abs": float(merged["haul_cost_per_m3_residual"].abs().max()),
            "mean_abs": float(merged["haul_cost_per_m3_residual"].abs().mean()),
        },
    }
    account_values = pd.read_csv(run / "account_values.csv")
    accounts = (
        account_values[account_values["account"].str.startswith("route.Total.")]
        .groupby("account")["value"]
        .sum()
        .to_dict()
    )
    allocation_build = float(allocation["build_cost"].sum())
    allocation_maintain = float(allocation["maintain_cost"].sum())
    allocation_haul = float(
        (allocation["volume_m3"] * allocation["haul_cost_per_m3"]).sum()
    )
    physical = pd.read_csv(run / "route_cost_report.csv")
    segments = pd.read_csv(bundle / "road_network/segments.csv")
    potential = segments[segments["source_kind"] != "existing"]
    duplicate_keys = int(
        allocation.duplicated(subset=["block_id", "destination"]).sum()
    )
    payload = {
        "level_pct": level,
        "run": str(run.relative_to(ROOT)),
        "pairs": int(len(merged)),
        "rates": residuals,
        "allocated_build_cad": allocation_build,
        "allocated_maintain_cad": allocation_maintain,
        "allocated_haul_cad": allocation_haul,
        "route_total_build_cad": float(accounts.get("route.Total.build", 0.0)),
        "route_total_maintain_cad": float(accounts.get("route.Total.maintain", 0.0)),
        "route_total_haul_cad": float(accounts.get("route.Total.haul", 0.0)),
        "build_account_residual_cad": float(
            accounts.get("route.Total.build", 0.0) - allocation_build
        ),
        "maintain_account_residual_cad": float(
            accounts.get("route.Total.maintain", 0.0) - allocation_maintain
        ),
        "haul_account_residual_cad": float(
            accounts.get("route.Total.haul", 0.0) - allocation_haul
        ),
        "duplicate_block_destination_rows": duplicate_keys,
        "physical_report_build_cad": float(physical["BUILD_EXPENSE"].sum()),
        "physical_report_maintain_cad": float(physical["MAINTAIN_EXPENSE"].sum()),
        "raw_potential_build_cad": float(potential["build_cost"].sum()),
        "raw_potential_maintain_cad": float(potential["maintain_cost"].sum()),
    }
    table = merged[
        [
            "block_id",
            "facility",
            "destination",
            "volume_m3",
            "routed_years",
            "build_cost_cad_lp",
            "build_cost",
            "maintain_cost_cad_lp",
            "maintain_cost",
            "haul_cost_per_m3_lp",
            "haul_cost_per_m3_ws4",
        ]
    ].rename(
        columns={
            "routed_years": "ws4_routed_years",
            "build_cost_cad_lp": "build_cost_cad_block_routes",
            "build_cost": "build_cost_cad_ws4",
            "maintain_cost_cad_lp": "maintain_cost_cad_block_routes",
            "maintain_cost": "maintain_cost_cad_ws4",
            "haul_cost_per_m3_lp": "haul_cost_per_m3_block_routes",
            "haul_cost_per_m3_ws4": "haul_cost_per_m3_ws4",
        }
    )
    table.insert(0, "level_pct", level)
    return payload, table


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument(
        "--run",
        action="append",
        required=True,
        help="LEVEL=RUN_DIR, for example 50=runtime/.../ws4_route_recon_50",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=OUT / "ws4_route_reconciliation.json",
    )
    args = parser.parse_args()
    payloads = []
    tables = []
    for item in args.run:
        level_text, path_text = item.split("=", 1)
        payload, table = _reconcile(
            args.bundle.resolve(), (ROOT / path_text).resolve(), int(level_text)
        )
        payloads.append(payload)
        tables.append(table)
    payload = {
        "schema": "fresh.supply_chain.ws4_route_reconciliation.v1",
        "bundle": str(args.bundle),
        "method": (
            "WS4 route accounts use route_cost_allocation.csv from block_routes.csv; "
            "allocated_build is charged once per block and destination and "
            "allocated_maintain is charged on each routed year. Physical segment "
            "costs remain in route_cost_report.csv for the road report only."
        ),
        "levels": payloads,
        "all_rates_match": all(
            level["rates"][name]["max_abs"] < 1e-9
            for level in payloads
            for name in level["rates"]
        ),
        "all_accounts_match": all(
            abs(level["build_account_residual_cad"]) < 1e-6
            and abs(level["maintain_account_residual_cad"]) < 1e-6
            and abs(level["haul_account_residual_cad"]) < 1e-6
            for level in payloads
        ),
        "no_duplicate_allocations": all(
            level["duplicate_block_destination_rows"] == 0 for level in payloads
        ),
        "allocated_costs_not_physical_segment_repeats": all(
            level["route_total_build_cad"] <= level["raw_potential_build_cad"] * 2
            and level["route_total_maintain_cad"]
            <= level["raw_potential_maintain_cad"] * 2
            for level in payloads
        ),
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2) + "\n")
    csv_path = args.out.with_suffix(".csv")
    pd.concat(tables, ignore_index=True).to_csv(csv_path, index=False)
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
