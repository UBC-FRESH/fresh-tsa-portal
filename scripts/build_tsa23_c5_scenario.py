#!/usr/bin/env python3
"""Build the TSA 23 c5 lattice-road scenario.

The c5 network already exists in ``fresh-road/examples/tsa23_c5_network``:
465,263 segments, 72,299 vertices, 102,128 block linkages, and three 100 Mile
House mill destinations.  This script attaches the portal's validated TSA 23
base-case first-period blocks to that network and writes the WS4 route config
and schedule.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
INSTANCE = ROOT.parent / "tsa-instances-consistent/tsa-23"
SCHEDULE = INSTANCE / "ws4/runs/base_case_tsr/schedule.csv"
C5 = ROOT.parent / "fresh-road/examples/tsa23_c5_network/route_fixture"
OUT = ROOT / "scenarios/industrial/tsa23"


def main() -> int:
    """Write the schedule, route config, and summary.

    Returns
    -------
    int
        Process exit status.
    """
    OUT.mkdir(parents=True, exist_ok=True)
    schedule = pd.read_csv(SCHEDULE)
    linkages = pd.read_csv(C5 / "linkages.csv")
    linked = set(linkages["block_id"].astype(int))
    first = schedule[schedule["offset"] == 0].copy()
    first = first[first["block_id"].astype(int).isin(linked)]
    pilot = first[["block_id", "treatment", "offset"]].copy()
    pilot.to_csv(OUT / "pilot_schedule.csv", index=False)

    route_accounts = []
    duplicate_accounts = []
    for mill, code in (
        ("MILL_95_LBR", "LBR"),
        ("MILL_694_LGH", "LGH"),
        ("MILL_733_LGH", "LGH"),
    ):
        destination = f"destination.{mill}"
        for kind in ("build", "maintain", "haul"):
            route_accounts.append(
                {
                    "destination": destination,
                    "kind": kind,
                    "account": f"route.{mill}.{kind}",
                }
            )
            duplicate_accounts.append(
                {"master": f"route.{mill}.{kind}", "target": f"route.Total.{kind}"}
            )
        route_accounts.append(
            {
                "destination": destination,
                "kind": "volume",
                "account": f"product.{mill}.Yield",
                "product": "product.HarvestedVolume.managed.Total.CC",
            }
        )
    route_config = {
        "route": {
            "segments": os.path.relpath(C5 / "segments.csv", OUT),
            "vertices": os.path.relpath(C5 / "vertices.csv", OUT),
            "destinations": os.path.relpath(C5 / "destinations.csv", OUT),
            "linkages": os.path.relpath(C5 / "linkages.csv", OUT),
            "initial_roads": "all",
        },
        "route_accounts": route_accounts,
        "duplicate_accounts": duplicate_accounts,
    }
    (OUT / "route.yaml").write_text(yaml.safe_dump(route_config, sort_keys=False))
    summary = {
        "schema": "fresh.supply_chain.tsa23_c5.v1",
        "network": str(C5),
        "segments": int(len(pd.read_csv(C5 / "segments.csv"))),
        "vertices": int(len(pd.read_csv(C5 / "vertices.csv"))),
        "linkages": int(len(linkages)),
        "destinations": 3,
        "first_period_blocks": int(len(first)),
        "pilot_blocks": int(len(pilot)),
        "note": "All first-period portal TSA 23 blocks are linked in the c5 network.",
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
