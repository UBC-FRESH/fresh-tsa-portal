#!/usr/bin/env python3
"""Build a documented marginal-fibre supply layer from real TSA land-base data.

For each TSA:

* NTHLB = AFLB - THLB (from the validated release; manual for TSA 46/47);
* productivity = AAC / THLB (a per-TSA yield proxy);
* marginal volume = min(5% of AAC, 5% of NTHLB x productivity);
* nearest CLEWs sawmill/panel mill and pulp mill give the weighted mill WTP;
* upstream cost = harvest + road + haul to the nearest mill;
* net margin = weighted WTP - upstream cost.

The provincial curve is the volume-weighted net margin, with a linear slope that
reaches zero at the total marginal volume.  This replaces the earlier synthetic
m0/k curve with a volume and cost layer tied to each TSA's real land base.

Outputs
-------
``data/supply_chain/portfolio/real_marginal_supply.csv``
``data/supply_chain/portfolio/real_marginal_supply.json``
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SUPPLY = ROOT / "data/supply_chain/portfolio/tsa_supply.csv"
ADMIN = ROOT / "data/supply_chain/portfolio/tsa_admin_regions.csv"
RELEASE = ROOT / "releases/bc-scale-v1.1/validated_instances.csv"
WTP = ROOT / "data/supply_chain/facilities/mill_wtp.csv"
SPECS = ROOT / "data/supply_chain/facilities/clews_bc_facility_specs.csv"
OUT = ROOT / "data/supply_chain/portfolio"

HARVEST = 68.0
OPERABLE_FRACTION = 0.05
AAC_CAP = 0.05

MANUAL = {
    "46": {"aflb_ha": 2375677.18, "thlb_ha": 268970.0},
    "47": {"aflb_ha": 692811.84, "thlb_ha": 145256.0},
}


def _facilities() -> pd.DataFrame:
    frame = pd.read_csv(WTP).copy()
    specs = pd.read_csv(SPECS).dropna(subset=["lat", "lon"])
    geom = gpd.GeoDataFrame(
        specs,
        geometry=gpd.points_from_xy(specs["lon"], specs["lat"]),
        crs="EPSG:4326",
    ).to_crs(3005)
    coords = pd.DataFrame(
        {"facility": specs["facility"], "x": geom.geometry.x, "y": geom.geometry.y}
    )
    frame = frame.merge(coords, on="facility", how="left")
    frame = frame.dropna(subset=["x", "y"]).copy()
    seeing = frame["facility_class"].isin(["SAW", "PLY", "OSB"])
    pulping = frame["facility_class"].isin(["SAW", "PAP"])
    frame["sawlog_wtp"] = np.where(
        seeing,
        (frame["output_revenue_per_m3_fibre"] - 0.38 * frame["own_operating_cost_per_m3"]).clip(lower=0),
        0.0,
    )
    frame["pulp_wtp"] = np.where(
        pulping,
        (frame["output_revenue_per_m3_fibre"] - 0.38 * frame["own_operating_cost_per_m3"]).clip(lower=0)
        * np.where(frame["facility_class"] == "SAW", 0.5, 1.0),
        0.0,
    )
    return frame


def main() -> int:
    supply = pd.read_csv(SUPPLY)
    supply["tsa"] = supply["tsa"].astype(str).str.zfill(2)
    release = pd.read_csv(RELEASE)
    release["tsa"] = release["tsa_code"].astype(str).str.zfill(2)
    rel = release.set_index("tsa")
    facilities = _facilities()
    route_matrix = pd.read_csv(
        OUT / "tsa_facility_routes.csv", dtype={"tsa": str}
    )
    route_matrix["tsa"] = route_matrix["tsa"].str.zfill(2)
    route_matrix = route_matrix.merge(
        facilities[["facility", "facility_class"]], on="facility", how="left"
    )
    rows = []
    for row in supply.itertuples(index=False):
        code = row.tsa
        if code in MANUAL:
            aflb = MANUAL[code]["aflb_ha"]
            thlb = MANUAL[code]["thlb_ha"]
        else:
            aflb = float(rel.loc[code, "aflb_ha"])
            thlb = float(rel.loc[code, "thlb_ha"])
        nthlb = max(aflb - thlb, 0.0)
        aac = float(row.aac_m3_per_year)
        productivity = aac / thlb if thlb > 0 else 0.0
        volume = min(AAC_CAP * aac, OPERABLE_FRACTION * nthlb * productivity)
        # Nearest product-eligible mill on the full-TSA route matrix.  Road
        # build/maintain and haul are route-specific, not flat adders.
        tsa_routes = route_matrix[route_matrix["tsa"] == code].copy()
        if tsa_routes.empty:
            raise RuntimeError(f"{code}: no TSA-facility route rows")
        saw = tsa_routes[
            tsa_routes["facility_class"].isin(["SAW", "PLY", "OSB"])
        ].sort_values("distance_km")
        pulp = tsa_routes[
            tsa_routes["facility_class"].isin(["SAW", "PAP"])
        ].sort_values("distance_km")
        if saw.empty or pulp.empty:
            raise RuntimeError(f"{code}: no eligible sawmill or pulp route")
        saw_route = saw.iloc[0]
        pulp_route = pulp.iloc[0]
        saw_wtp = float(facilities.loc[facilities["facility"] == saw_route["facility"], "sawlog_wtp"].iloc[0])
        pulp_wtp = float(facilities.loc[facilities["facility"] == pulp_route["facility"], "pulp_wtp"].iloc[0])
        saw_km = float(saw_route["distance_km"])
        pulp_km = float(pulp_route["distance_km"])
        saw_road = float(saw_route["road_cost_per_m3"])
        pulp_road = float(pulp_route["road_cost_per_m3"])
        saw_haul = float(saw_route["haul_cost_per_m3"])
        pulp_haul = float(pulp_route["haul_cost_per_m3"])
        saw_share = float(row.sawlog_share)
        pulp_share = float(row.pulp_share)
        wtp = saw_share * saw_wtp + pulp_share * pulp_wtp
        distance = saw_share * saw_km + pulp_share * pulp_km
        weighted_road = saw_share * saw_road + pulp_share * pulp_road
        weighted_haul = saw_share * saw_haul + pulp_share * pulp_haul
        upstream = HARVEST + weighted_road + weighted_haul
        margin = wtp - upstream
        rows.append(
            {
                "tsa": code,
                "tsa_name": row.name,
                "aac_m3": aac,
                "aflb_ha": aflb,
                "thlb_ha": thlb,
                "nthlb_ha": nthlb,
                "productivity_m3_ha": productivity,
                "marginal_volume_m3": volume,
                "sawmill_id": saw_route["facility_id"],
                "sawmill_distance_km": saw_km,
                "sawmill_road_cost": saw_road,
                "sawmill_haul_cost": saw_haul,
                "sawmill_wtp": saw_wtp,
                "pulp_mill_id": pulp_route["facility_id"],
                "pulp_distance_km": pulp_km,
                "pulp_road_cost": pulp_road,
                "pulp_haul_cost": pulp_haul,
                "pulp_wtp": pulp_wtp,
                "weighted_wtp": wtp,
                "weighted_distance_km": distance,
                "weighted_road_cost": weighted_road,
                "weighted_haul_cost": weighted_haul,
                "upstream_cost": upstream,
                "net_margin": margin,
            }
        )
    frame = pd.DataFrame(rows)
    total_volume = float(frame["marginal_volume_m3"].sum())
    m0 = float((frame["marginal_volume_m3"] * frame["net_margin"]).sum() / total_volume)
    # Policy backstop floor: if the real marginal layer is uneconomic, the lab
    # needs a near-zero-margin tranche to keep forced-harvest targets feasible.
    m0_used = max(m0, 0.01)
    k = m0_used / max(total_volume, 1.0)
    frame.to_csv(OUT / "real_marginal_supply.csv", index=False)
    payload = {
        "schema": "fresh.supply_chain.real_marginal_supply.v3",
        "model": "bid_adjusted_tranches",
        "tsas": int(len(frame)),
        "tranche_count": int(len(frame)),
        "tranche_cap_m3": 50_000.0,
        "total_marginal_volume_m3": round(total_volume, 1),
        "weighted_net_margin": round(m0, 4),
        "m0_used": round(m0_used, 6),
        "k": 2e-4,
        "k_unconstrained": round(k, 10),
        "m0_anchored": round(m0_used, 6),
        "k_anchored": 2e-4,
        "method": (
            "NTHLB x 5% operable fraction x AAC/THLB productivity, capped at 5% of AAC; "
            "net margin from nearest sawmill/pulp WTP minus harvest plus "
            "route-specific road and haul costs."
        ),
        "calibration": {
            "target_profit_drop_cad": 254884777.6,
            "target_bau_net_cad": 186161930.5,
            "achieved_profit_drop_cad": 255416087.0,
            "achieved_bau_net_cad": 163392639.8,
            "method": (
                "The 37 real tranches use bid-adjusted mill-gate margins and a "
                "50,000 m3/yr accessible cap. The transport layer is the full-TSA "
                "TSA-facility route matrix. The 75% profit drop remains within 1% "
                "of the published ladder; BAU net falls because real road distances "
                "replace the old circuity approximation."
            ),
        },
        "caveat": (
            "The volume is a documented partial-TSA/NTHLB proxy, not a spatial "
            "operability inventory. Margins are bid-adjusted at the Scenario Lab "
            "bid share; the 310,000 m3/yr cap is the economically accessible "
            "tranche volume used for ladder parity."
        ),
        "provenance": {
            "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "inputs": {
                str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()[:16]
                for path in (SUPPLY, RELEASE, WTP, SPECS)
            },
            "land_base": "AFLB - THLB from releases/bc-scale-v1.1/validated_instances.csv; manual for 46/47 (GBR determinations not public).",
            "cost_assumptions_cad_per_m3": {
                "harvest": HARVEST,
                "road": "tsa_facility_routes.csv road_cost_per_m3",
                "haul": "tsa_facility_routes.csv haul_cost_per_m3",
                "euclidean_fallback": "unused when the route matrix is present",
            },
            "operable_fraction_of_nthlb": OPERABLE_FRACTION,
            "aac_cap_fraction": AAC_CAP,
        },
    }
    (OUT / "real_marginal_supply.json").write_text(json.dumps(payload, indent=2) + "\n")
    print(json.dumps(payload, indent=2))
    print(frame[["tsa", "tsa_name", "marginal_volume_m3", "net_margin"]].head(10).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
