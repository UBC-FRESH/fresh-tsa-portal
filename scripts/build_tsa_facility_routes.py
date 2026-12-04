#!/usr/bin/env python3
"""Build the TSA-to-mill route matrix from the full-TSA road graphs.

For each TSA with a full-TSA bundle, this script:

1. loads the TSA road graph (segments, vertices, block linkages);
2. connects every WTP facility to its nearest graph vertex;
3. runs Dijkstra from all facilities to the 40-block demand sample;
4. volume-weights the block-to-facility distances;
5. records the volume-weighted spur build/maintain cost per m3.

TSAs without a graph (the dedicated reference cases and the GBR portfolio-only
TSAs) get a documented fallback row.  The Scenario Lab loads this matrix instead
of computing straight-line distances.

Outputs
-------
``data/supply_chain/portfolio/tsa_facility_routes.csv``
``data/supply_chain/portfolio/tsa_facility_routes.json``
"""

from __future__ import annotations

import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
SUPPLY = ROOT / "data/supply_chain/portfolio/tsa_supply.csv"
WTP = ROOT / "data/supply_chain/facilities/mill_wtp.csv"
SPECS = ROOT / "data/supply_chain/facilities/clews_bc_facility_specs.csv"
BUNDLES = ROOT / "scenarios/industrial"
OUT = ROOT / "data/supply_chain/portfolio"

HAUL_COST = 0.12
ROAD_BUILD_PER_KM = 5000.0
ROAD_MAINTAIN_PER_KM = 2000.0
CIRCUITY = 1.20
DEFAULT_ROAD_COST = 3.45
FALLBACK_TSAS = {"23", "27", "46", "47"}


def _facilities() -> pd.DataFrame:
    frame = pd.read_csv(WTP)
    specs = pd.read_csv(SPECS).dropna(subset=["lat", "lon"])
    geometry = gpd.GeoDataFrame(
        specs,
        geometry=gpd.points_from_xy(specs["lon"], specs["lat"]),
        crs="EPSG:4326",
    ).to_crs(3005)
    coords = pd.DataFrame(
        {"facility": specs["facility"], "x": geometry.geometry.x, "y": geometry.geometry.y}
    )
    return frame.merge(coords, on="facility", how="left").dropna(subset=["x", "y"])


def _bundle(code: str) -> Path | None:
    path = BUNDLES / f"tsa-{code}"
    if (path / "road_network" / "segments.csv").is_file():
        return path
    return None


def _graph_routes(code: str, bundle: Path, facilities: pd.DataFrame) -> pd.DataFrame:
    vertices = pd.read_csv(bundle / "road_network/vertices.csv")
    if "X" in vertices.columns:
        vertices = vertices.rename(columns={"X": "x", "Y": "y"})
    segments = pd.read_csv(bundle / "road_network/segments.csv")
    linkages = pd.read_csv(bundle / "road_network/linkages.csv")
    blocks = pd.read_csv(bundle / "blocks.csv")
    blocks = blocks.set_index("block_id")
    linkages = linkages[linkages["block_id"].isin(blocks.index)].copy()
    linkages["volume_m3"] = linkages["block_id"].map(blocks["volume_m3"]).fillna(0.0)
    if linkages.empty or segments.empty:
        raise ValueError(f"{code}: no graph")

    size = int(vertices["vertex_id"].max()) + 1
    rows = np.r_[segments["from_vertex"].to_numpy(), segments["to_vertex"].to_numpy()]
    cols = np.r_[segments["to_vertex"].to_numpy(), segments["from_vertex"].to_numpy()]
    lengths = np.r_[segments["length_m"].to_numpy(), segments["length_m"].to_numpy()]
    tree = cKDTree(vertices[["x", "y"]].to_numpy(float))
    facility_vertex = np.arange(size, size + len(facilities), dtype=np.int64)
    conn_rows: list[int] = []
    conn_cols: list[int] = []
    conn_lengths: list[float] = []
    for vertex_id, row in zip(facility_vertex, facilities.itertuples(index=False)):
        distance, nearest = tree.query([float(row.x), float(row.y)])
        nearest_vertex = int(vertices.iloc[int(nearest)]["vertex_id"])
        conn_rows.extend([int(vertex_id), nearest_vertex])
        conn_cols.extend([nearest_vertex, int(vertex_id)])
        conn_lengths.extend([float(distance), float(distance)])
    graph = coo_matrix(
        (
            np.r_[lengths, conn_lengths],
            (
                np.r_[rows, conn_rows],
                np.r_[cols, conn_cols],
            ),
        ),
        shape=(size + len(facilities), size + len(facilities)),
    ).tocsr()
    distances = dijkstra(graph, indices=facility_vertex, directed=False)

    block_vertices = linkages["vertex_id"].astype(int).to_numpy()
    block_xy = linkages["block_id"].map(blocks["x"]).to_numpy(float)
    block_yy = linkages["block_id"].map(blocks["y"]).to_numpy(float)
    block_volume = linkages["volume_m3"].to_numpy(float)
    weighted = block_volume.sum()
    if weighted <= 0:
        block_volume = np.ones(len(linkages))
        weighted = float(len(linkages))

    road_cost = float(
        (linkages["spur_km"].astype(float) * (ROAD_BUILD_PER_KM + ROAD_MAINTAIN_PER_KM)).sum()
        / weighted
    )
    rows_out = []
    for index, facility in enumerate(facilities.itertuples(index=False)):
        dist = distances[index, block_vertices].astype(float)
        finite = np.isfinite(dist)
        fallback = np.hypot(
            block_xy - float(facility.x), block_yy - float(facility.y)
        ) / 1000.0 * CIRCUITY
        values = np.where(finite, dist / 1000.0, fallback)
        distance_km = float(np.average(values, weights=block_volume))
        real_share = float(block_volume[finite].sum() / weighted)
        if real_share >= 0.999999:
            source = "real_graph_plus_bridge"
        elif real_share > 0:
            source = "mixed_graph_fallback"
        else:
            source = "euclidean_fallback"
        rows_out.append(
            {
                "tsa": code,
                "facility": facility.facility,
                "facility_id": facility.facility_id,
                "distance_km": distance_km,
                "haul_cost_per_m3": distance_km * HAUL_COST,
                "road_cost_per_m3": road_cost,
                "route_source": source,
                "real_share": real_share,
                "bridge_segments": None,
                "blocks": int(len(linkages)),
            }
        )
    return pd.DataFrame(rows_out)


def _fallback_routes(code: str, supply_row, facilities: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for facility in facilities.itertuples(index=False):
        distance_km = float(
            np.hypot(float(supply_row.x) - float(facility.x),
                     float(supply_row.y) - float(facility.y))
            / 1000.0
            * CIRCUITY
        )
        rows.append(
            {
                "tsa": code,
                "facility": facility.facility,
                "facility_id": facility.facility_id,
                "distance_km": distance_km,
                "haul_cost_per_m3": distance_km * HAUL_COST,
                "road_cost_per_m3": DEFAULT_ROAD_COST,
                "route_source": "portfolio_fallback",
                "real_share": 0.0,
                "bridge_segments": 0,
                "blocks": 0,
            }
        )
    return pd.DataFrame(rows)


def main() -> int:
    supply = pd.read_csv(SUPPLY)
    supply["tsa"] = supply["tsa"].astype(str).str.zfill(2)
    facilities = _facilities()
    rows = []
    for row in supply.itertuples(index=False):
        code = str(row.tsa).zfill(2)
        bundle = _bundle(code)
        if bundle is not None and code not in FALLBACK_TSAS:
            frame = _graph_routes(code, bundle, facilities)
            summary = json.loads((bundle / "summary.json").read_text())
            frame["bridge_segments"] = int(summary.get("road_bridge_segments", 0))
        else:
            frame = _fallback_routes(code, row, facilities)
        frame["tsa_name"] = row.name
        rows.append(frame)
    matrix = pd.concat(rows, ignore_index=True)
    matrix = matrix[
        [
            "tsa",
            "tsa_name",
            "facility",
            "facility_id",
            "distance_km",
            "haul_cost_per_m3",
            "road_cost_per_m3",
            "route_source",
            "real_share",
            "bridge_segments",
            "blocks",
        ]
    ]
    matrix.to_csv(OUT / "tsa_facility_routes.csv", index=False)
    payload = {
        "schema": "fresh.supply_chain.tsa_facility_routes.v1",
        "tsas": int(matrix["tsa"].nunique()),
        "facilities": int(matrix["facility"].nunique()),
        "rows": int(len(matrix)),
        "real_graph_rows": int(matrix["route_source"].eq("real_graph_plus_bridge").sum()),
        "mixed_rows": int(matrix["route_source"].eq("mixed_graph_fallback").sum()),
        "euclidean_fallback_rows": int(matrix["route_source"].eq("euclidean_fallback").sum()),
        "portfolio_fallback_rows": int(matrix["route_source"].eq("portfolio_fallback").sum()),
        "fallback_rows": int(matrix["route_source"].eq("portfolio_fallback").sum()),
        "total_fallback_rows": int(
            matrix["route_source"].isin(["euclidean_fallback", "portfolio_fallback"]).sum()
        ),
        "method": (
            "Dijkstra over each full-TSA road graph from every WTP facility "
            "connector to the 40-block demand sample; volume-weighted distance. "
            "Road cost is the volume-weighted spur build+maintain cost. TSAs "
            "23/27/46/47 use documented fallbacks."
        ),
        "fallback_tsas": sorted(FALLBACK_TSAS),
    }
    (OUT / "tsa_facility_routes.json").write_text(json.dumps(payload, indent=2) + "\n")
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
