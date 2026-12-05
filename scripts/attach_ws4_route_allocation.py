#!/usr/bin/env python3
"""Attach the LP route-cost allocation to every bundle's WS4 route config.

Reads ``block_routes.csv`` and ``blocks.csv``, writes
``road_network/route_cost_allocation.csv`` with fixed build/maintain costs and
a per-m3 haul rate, then rewrites ``route.yaml`` to:

* point at the allocation table;
* use ``allocated_build``, ``allocated_maintain``, and ``allocated_haul``
  route account kinds.

The script is idempotent and covers the route-only TSA 46/47 bundles as well as
the 35 industrial LP bundles.

Usage:
    python scripts/attach_ws4_route_allocation.py --all
    python scripts/attach_ws4_route_allocation.py --tsas 46,47
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
BUNDLES = ROOT / "scenarios/industrial"
KIND_MAP = {
    "build": "allocated_build",
    "maintain": "allocated_maintain",
    "haul": "allocated_haul",
}


def attach(bundle: Path) -> dict:
    routes_path = bundle / "block_routes.csv"
    blocks_path = bundle / "blocks.csv"
    summary_path = bundle / "summary.json"
    if not routes_path.is_file() or not blocks_path.is_file() or not summary_path.is_file():
        return {"bundle": bundle.name, "status": "skipped"}
    routes = pd.read_csv(routes_path)
    blocks = pd.read_csv(blocks_path)
    required = {"block_id", "facility", "build_cost_per_m3", "maintain_cost_per_m3", "haul_cost_per_m3"}
    missing = required - set(routes.columns)
    if missing:
        raise ValueError(f"{bundle}: block routes missing {', '.join(sorted(missing))}")
    volume = blocks.set_index("block_id")["volume_m3"]
    allocation = routes[
        [
            "block_id",
            "facility",
            "build_cost_per_m3",
            "maintain_cost_per_m3",
            "haul_cost_per_m3",
        ]
    ].copy()
    allocation["destination"] = "destination.mill_" + allocation["facility"].astype(str)
    allocation["volume_m3"] = allocation["block_id"].map(volume)
    allocation["build_cost_cad"] = (
        allocation["build_cost_per_m3"] * allocation["volume_m3"]
    )
    allocation["maintain_cost_cad"] = (
        allocation["maintain_cost_per_m3"] * allocation["volume_m3"]
    )
    allocation = allocation[
        [
            "block_id",
            "destination",
            "volume_m3",
            "build_cost_cad",
            "maintain_cost_cad",
            "haul_cost_per_m3",
        ]
    ]
    allocation_path = bundle / "road_network/route_cost_allocation.csv"
    allocation_path.parent.mkdir(parents=True, exist_ok=True)
    allocation.to_csv(allocation_path, index=False)

    config_path = bundle / "route.yaml"
    config = yaml.safe_load(config_path.read_text()) or {}
    route = config.setdefault("route", {})
    route["cost_allocation"] = "road_network/route_cost_allocation.csv"
    mapped = 0
    for account in config.get("route_accounts", []):
        kind = str(account.get("kind", ""))
        if kind in KIND_MAP:
            account["kind"] = KIND_MAP[kind]
            mapped += 1
    config_path.write_text(yaml.safe_dump(config, sort_keys=False))

    summary = json.loads(summary_path.read_text())
    summary["ws4_route_cost_allocation"] = "road_network/route_cost_allocation.csv"
    summary["ws4_route_cost_pairs"] = int(len(allocation))
    summary_path.write_text(json.dumps(summary, indent=2) + "\n")
    return {
        "bundle": bundle.name,
        "status": "attached",
        "pairs": int(len(allocation)),
        "route_accounts": mapped,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tsas", help="Comma-separated TSA numbers.")
    parser.add_argument("--all", action="store_true", help="Attach every bundle.")
    args = parser.parse_args()
    if args.tsas:
        wanted = {int(item) for item in args.tsas.split(",") if item.strip()}
        paths = [
            path
            for path in sorted(BUNDLES.glob("tsa-[0-9][0-9]"))
            if int(path.name.split("-")[1]) in wanted
        ]
    else:
        paths = sorted(BUNDLES.glob("tsa-[0-9][0-9]"))
    results = [attach(path) for path in paths]
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
