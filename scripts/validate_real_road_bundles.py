#!/usr/bin/env python3
"""Validate block-to-mill connectivity for the real-road TSA bundles.

The WS4 route builder checks reachability when it creates a fixture, but the
attached bundle files can drift.  This script rebuilds the undirected graph from
``road_network/segments.csv`` and checks that every block spur reaches at least
one destination vertex.

Output: ``data/supply_chain/portfolio/road_validation.json``.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BUNDLES = ROOT / "scenarios/industrial"
OUT = ROOT / "data/supply_chain/portfolio/road_validation.json"


def _find(parent: dict[int, int], node: int) -> int:
    parent.setdefault(node, node)
    while parent[node] != node:
        parent[node] = parent[parent[node]]
        node = parent[node]
    return node


def _union(parent: dict[int, int], a: int, b: int) -> None:
    ra, rb = _find(parent, a), _find(parent, b)
    if ra != rb:
        parent[rb] = ra


def validate_bundle(path: Path) -> dict:
    network = path / "road_network"
    segments = pd.read_csv(network / "segments.csv")
    destinations = pd.read_csv(network / "destinations.csv")
    linkages = pd.read_csv(network / "linkages.csv")
    parent: dict[int, int] = {}
    for row in segments.itertuples(index=False):
        _union(parent, int(row.from_vertex), int(row.to_vertex))
    destination_roots = {
        _find(parent, int(vertex)) for vertex in destinations["vertex_id"]
    }
    linked = 0
    connected = 0
    for row in linkages.itertuples(index=False):
        linked += 1
        if _find(parent, int(row.vertex_id)) in destination_roots:
            connected += 1
    summary = json.loads((path / "summary.json").read_text())
    return {
        "tsa": summary.get("tsa"),
        "name": summary.get("name"),
        "road_source": summary.get("road_source"),
        "segments": int(len(segments)),
        "destinations": int(len(destinations)),
        "blocks_linked": linked,
        "blocks_connected": connected,
        "connected": linked > 0 and linked == connected,
    }


def main() -> int:
    results = []
    for path in sorted(BUNDLES.glob("tsa-[0-9][0-9]")):
        summary_path = path / "summary.json"
        if not summary_path.is_file():
            continue
        summary = json.loads(summary_path.read_text())
        source = str(summary.get("road_source", ""))
        if (
            "DRA/FTEN" not in source
            and "potential-only" not in source
            and summary.get("road_scope") != "TSA boundary"
        ):
            continue
        results.append(validate_bundle(path))
    payload = {
        "schema": "fresh.supply_chain.road_validation.v1",
        "road_scope": "TSA boundary",
        "linkage_scope": "40-block demand sample per bundle",
        "bundles": len(results),
        "blocks_checked": sum(row["blocks_linked"] for row in results),
        "blocks_connected": sum(row["blocks_connected"] for row in results),
        "all_connected": all(row["connected"] for row in results),
        "failures": [row for row in results if not row["connected"]],
        "results": results,
    }
    OUT.write_text(json.dumps(payload, indent=2) + "\n")
    print(
        json.dumps(
            {key: payload[key] for key in ("bundles", "blocks_checked", "blocks_connected", "all_connected")},
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
