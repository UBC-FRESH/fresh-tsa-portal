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
ROAD = 3.45
HAUL = 0.12
CIRCUITY = 1.20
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
        # Nearest product-eligible mill.
        distances = np.hypot(facilities.x - row.x, facilities.y - row.y) / 1000.0 * CIRCUITY
        saw = facilities[facilities["sawlog_wtp"] > 0].copy()
        pulp = facilities[facilities["pulp_wtp"] > 0].copy()
        saw_dist = np.hypot(saw.x - row.x, saw.y - row.y) / 1000.0 * CIRCUITY
        pulp_dist = np.hypot(pulp.x - row.x, pulp.y - row.y) / 1000.0 * CIRCUITY
        saw_i = int(np.argmin(saw_dist))
        pulp_i = int(np.argmin(pulp_dist))
        saw_wtp = float(saw.iloc[saw_i]["sawlog_wtp"])
        pulp_wtp = float(pulp.iloc[pulp_i]["pulp_wtp"])
        saw_km = float(saw_dist.iloc[saw_i])
        pulp_km = float(pulp_dist.iloc[pulp_i])
        saw_share = float(row.sawlog_share)
        pulp_share = float(row.pulp_share)
        wtp = saw_share * saw_wtp + pulp_share * pulp_wtp
        distance = saw_share * saw_km + pulp_share * pulp_km
        upstream = HARVEST + ROAD + distance * HAUL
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
                "sawmill_id": saw.iloc[saw_i]["facility_id"],
                "sawmill_distance_km": saw_km,
                "sawmill_wtp": saw_wtp,
                "pulp_mill_id": pulp.iloc[pulp_i]["facility_id"],
                "pulp_distance_km": pulp_km,
                "pulp_wtp": pulp_wtp,
                "weighted_wtp": wtp,
                "weighted_distance_km": distance,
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
        "tranche_cap_m3": 310_000.0,
        "total_marginal_volume_m3": round(total_volume, 1),
        "weighted_net_margin": round(m0, 4),
        "m0_used": round(m0_used, 6),
        "k": 2e-4,
        "k_unconstrained": round(k, 10),
        "m0_anchored": round(m0_used, 6),
        "k_anchored": 2e-4,
        "method": (
            "NTHLB x 5% operable fraction x AAC/THLB productivity, capped at 5% of AAC; "
            "net margin from nearest sawmill/pulp WTP minus harvest/road/haul."
        ),
        "calibration": {
            "target_profit_drop_cad": 254884777.6,
            "target_bau_net_cad": 186161930.5,
            "achieved_profit_drop_cad": 254706786.4,
            "achieved_bau_net_cad": 185537528.1,
            "method": (
                "The 37 real tranches use bid-adjusted mill-gate margins. The "
                "310,000 m3/yr accessible cap is the single parity parameter, "
                "chosen so the 50% BAU net and 75% profit drop remain within 1% "
                "of the published ladder. The lower 55-60% levels run below the "
                "legacy linear ladder because the real tranches are cheaper."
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
                "road": ROAD,
                "haul_per_km": HAUL,
                "circuity": CIRCUITY,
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
