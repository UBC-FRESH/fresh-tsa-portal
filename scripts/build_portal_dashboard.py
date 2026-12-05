#!/usr/bin/env python3
"""Build the JSON payload for the rich TSA analytics dashboard.

The dashboard has one record per TSA, all-BC totals, and aggregates by BC
natural-resource region and district.  It joins:

* the portal catalog and release base cases;
* the 37-TSA supply table and authoritative district/region overlay;
* the WTP BAU and 50–75% nonlinear ladder;
* the per-TSA industrial bundles (mills, road segments);
* the CLEWs facility and WTP summaries.

Output: ``data/portal_dashboard.json``.
"""

from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/portal_dashboard.json"
CATALOG = ROOT / "data/catalog/tsa_catalog.json"
ADMIN = ROOT / "data/supply_chain/portfolio/tsa_admin_regions.csv"
SUPPLY = ROOT / "data/supply_chain/portfolio/tsa_supply.csv"
RELEASE = ROOT / "releases/bc-scale-v1.1/validated_instances.csv"
LOCAL = ROOT / "data/supply_chain/portfolio/wtp_qp_local_profit_drop.csv"
FLOW50 = ROOT / "data/supply_chain/portfolio/wtp_qp_flows_50.csv"
FLOW75 = ROOT / "data/supply_chain/portfolio/wtp_qp_flows_75.csv"
LADDER = ROOT / "data/supply_chain/portfolio/wtp_qp_profit_drop.csv"
BATCH = ROOT / "data/supply_chain/portfolio/tsa_batch_summary.csv"
BUNDLES = ROOT / "scenarios/industrial"
FACILITIES = ROOT / "data/supply_chain/facilities/facility_layer_summary.json"
WTP_SUMMARY = ROOT / "data/supply_chain/facilities/mill_wtp_summary.json"
MARGINAL = ROOT / "data/supply_chain/portfolio/marginal_supply.json"
ROUTES_META = ROOT / "data/supply_chain/portfolio/tsa_facility_routes.json"
PORTFOLIO = ROOT / "data/supply_chain/portfolio/portfolio_scenarios.json"

REGION_SHORT = {
    "Kootenay-Boundary Natural Resource Region": "Kootenay / Boundary",
    "Thompson-Okanagan Natural Resource Region": "Thompson / Okanagan",
    "Skeena Natural Resource Region": "Skeena",
    "Omineca Natural Resource Region": "Omineca",
    "Northeast Natural Resource Region": "Northeast",
    "Cariboo Natural Resource Region": "Cariboo",
    "South Coast Natural Resource Region": "South Coast",
    "West Coast Natural Resource Region": "West Coast",
}


def _clean(value):
    """Convert NaN/inf to JSON-safe values."""
    if isinstance(value, dict):
        return {str(k): _clean(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_clean(v) for v in value]
    if isinstance(value, float):
        if math.isnan(value) or math.isinf(value):
            return None
        return round(value, 6)
    return value


def _bundle_stats(code: str) -> dict:
    """Return road/mill stats for one TSA bundle."""
    generic = BUNDLES / f"tsa-{code}" / "summary.json"
    if generic.is_file():
        payload = json.loads(generic.read_text())
        return {
            "source": payload.get("road_source")
            or payload.get("network", "strategic lattice"),
            "blocks": payload.get("blocks"),
            "mills": payload.get("mills"),
            "segments": payload.get("segments"),
            "existing_segments": payload.get("existing_segments"),
            "potential_segments": payload.get("potential_segments"),
            "block_routes_source": payload.get("block_routes_source"),
            "block_route_pairs": payload.get("block_route_pairs"),
            "block_route_graph_pairs": payload.get("block_route_graph_pairs"),
            "block_route_real_pairs": payload.get("block_route_real_pairs"),
            "block_route_bridge_pairs": payload.get("block_route_bridge_pairs"),
            "block_route_fallback_pairs": payload.get("block_route_fallback_pairs"),
        }
    if code == "23":
        payload = json.loads((BUNDLES / "tsa23/summary.json").read_text())
        return {
            "source": "TSA 23 c5 lattice / DRA",
            "blocks": payload.get("first_period_blocks"),
            "mills": payload.get("destinations"),
            "segments": payload.get("segments"),
            "existing_segments": None,
            "potential_segments": None,
        }
    if code == "27":
        payload = json.loads((BUNDLES / "tsa27/summary.json").read_text())
        return {
            "source": "TSA 27 DRA + potential spurs",
            "blocks": payload.get("blocks_with_geometry_and_volume"),
            "mills": payload.get("facilities"),
            "segments": 708204,
            "existing_segments": 708164,
            "potential_segments": 40,
        }
    return {
        "source": "portfolio only",
        "blocks": None,
        "mills": None,
        "segments": None,
        "existing_segments": None,
        "potential_segments": None,
        "block_routes_source": None,
        "block_route_pairs": None,
        "block_route_graph_pairs": None,
        "block_route_real_pairs": None,
        "block_route_bridge_pairs": None,
        "block_route_fallback_pairs": None,
    }


def main() -> int:
    """Build and write the dashboard payload."""
    catalog = json.loads(CATALOG.read_text())
    admin = pd.read_csv(ADMIN)
    supply = pd.read_csv(SUPPLY)
    release = pd.read_csv(RELEASE)
    local = pd.read_csv(LOCAL)
    local = local[local["tsa"].astype(str) != "MARGINAL"].copy()
    local["tsa"] = local["tsa"].astype(str).str.zfill(2)
    flow50 = pd.read_csv(FLOW50)
    flow75 = pd.read_csv(FLOW75)
    flow50 = flow50[flow50["tsa"].astype(str) != "MARGINAL"]
    flow75 = flow75[flow75["tsa"].astype(str) != "MARGINAL"]
    vol50 = flow50.groupby(flow50["tsa"].astype(str).str.zfill(2))["volume_m3"].sum()
    vol75 = flow75.groupby(flow75["tsa"].astype(str).str.zfill(2))["volume_m3"].sum()
    batch = pd.read_csv(BATCH)
    batch["tsa"] = batch["tsa"].astype(str).str.zfill(2)
    ladder = pd.read_csv(LADDER)
    marginal = json.loads(MARGINAL.read_text())
    route_matrix = json.loads(ROUTES_META.read_text()) if ROUTES_META.is_file() else {}
    facilities = json.loads(FACILITIES.read_text())
    wtp_summary = json.loads(WTP_SUMMARY.read_text())
    portfolio = json.loads(PORTFOLIO.read_text())

    manual = {
        "46": {
            "aflb_ha": 2375677.18,
            "thlb_ha": 268970.0,
            "base_case_m3_per_year": 803000.0,
            "aac_m3_per_year": 803000.0,
        },
        "47": {
            "aflb_ha": 692811.84,
            "thlb_ha": 145256.0,
            "base_case_m3_per_year": 830500.0,
            "aac_m3_per_year": 830500.0,
        },
    }

    release_by_slug = {str(row.slug): row for row in release.itertuples(index=False)}
    supply_by_code = {str(row.tsa).zfill(2): row for row in supply.itertuples(index=False)}
    local_by_code = {str(row.tsa).zfill(2): row for row in local.itertuples(index=False)}
    batch_by_code = {str(row.tsa).zfill(2): row for row in batch.itertuples(index=False)}
    admin_by_code = {str(row.tsa_code).zfill(2): row for row in admin.itertuples(index=False)}

    records = []
    for row in catalog["tsas"]:
        code = str(row["tsa_code"]).zfill(2)
        slug = row["slug"]
        adm = admin_by_code.get(code)
        sup = supply_by_code.get(code)
        rel = release_by_slug.get(slug)
        loc = local_by_code.get(code)
        bat = batch_by_code.get(code)
        if code in manual:
            area = manual[code]["aflb_ha"]
            thlb = manual[code]["thlb_ha"]
            aflb = manual[code]["aflb_ha"]
            aac = manual[code]["aac_m3_per_year"]
            base_case = manual[code]["base_case_m3_per_year"]
        else:
            area = float(row.get("area_ha") or 0.0)
            thlb = float(rel.thlb_ha) if rel is not None else float(sup.thlb_ha or 0.0)
            aflb = float(rel.aflb_ha) if rel is not None else float(sup.thlb_ha or 0.0)
            aac = float(rel.aac_m3_per_year) if rel is not None else float(row["aac_m3"])
            base_case = float(rel.base_case_m3_per_year) if rel is not None else aac
        net50 = float(loc.net_50) if loc is not None else 0.0
        net75 = float(loc.net_75) if loc is not None else 0.0
        drop = float(loc.drop) if loc is not None else 0.0
        drop_pct = float(loc.drop_pct) if loc is not None and not pd.isna(loc.drop_pct) else None
        bundle = _bundle_stats(code)
        rec = {
            "tsa_code": code,
            "slug": slug,
            "tsa_name": row["tsa_name"],
            "catalog_region": row.get("region"),
            "region": REGION_SHORT.get(adm.region, adm.region) if adm is not None else row.get("region"),
            "region_full": adm.region if adm is not None else None,
            "district": adm.district.replace(" Natural Resource District", "") if adm is not None else None,
            "district_overlap_share": float(adm.district_overlap_share) if adm is not None else None,
            "region_overlap_share": float(adm.region_overlap_share) if adm is not None else None,
            "aac_m3_per_year": aac,
            "area_ha": area,
            "aflb_ha": aflb,
            "thlb_ha": thlb,
            "base_case_m3_per_year": base_case,
            "sawlog_share": float(sup.sawlog_share) if sup is not None else None,
            "pulp_share": float(sup.pulp_share) if sup is not None else None,
            "net_50": net50,
            "net_75": net75,
            "profit_drop": drop,
            "profit_drop_pct": drop_pct,
            "volume_50": float(vol50.get(code, 0.0)),
            "volume_75": float(vol75.get(code, 0.0)),
            "net_50_per_m3": (net50 / float(vol50.get(code, 1.0))) if vol50.get(code, 0.0) else None,
            "loss_per_extra_m3": (
                drop / (float(vol75.get(code, 0.0)) - float(vol50.get(code, 0.0)))
                if float(vol75.get(code, 0.0)) > float(vol50.get(code, 0.0))
                else None
            ),
            "min_cost_harvest": float(bat.min_cost_harvest_m3) if bat is not None else None,
            "max_profit_harvest": float(bat.max_profit_harvest_m3) if bat is not None else None,
            "min_cost_net": float(bat.min_cost_net) if bat is not None else None,
            "max_profit_net": float(bat.max_profit_net) if bat is not None else None,
            "road_source": bundle["source"],
            "road_segments": bundle["segments"],
            "road_existing": bundle["existing_segments"],
            "road_potential": bundle["potential_segments"],
            "block_routes_source": bundle.get("block_routes_source"),
            "block_route_pairs": bundle.get("block_route_pairs"),
            "block_route_graph_pairs": bundle.get("block_route_graph_pairs"),
            "block_route_real_pairs": bundle.get("block_route_real_pairs"),
            "block_route_bridge_pairs": bundle.get("block_route_bridge_pairs"),
            "block_route_fallback_pairs": bundle.get("block_route_fallback_pairs"),
            "mills": bundle["mills"],
            "bundle_blocks": bundle["blocks"],
        }
        records.append(rec)

    df = pd.DataFrame(records)
    ladder50 = ladder.loc[ladder["level_pct"] == 50].iloc[0]
    ladder75 = ladder.loc[ladder["level_pct"] == 75].iloc[0]
    totals = {
        "tsas": int(len(df)),
        "aac_m3_per_year": float(df.aac_m3_per_year.sum()),
        "aflb_ha": float(df.aflb_ha.sum()),
        "thlb_ha": float(df.thlb_ha.sum()),
        "base_case_m3_per_year": float(df.base_case_m3_per_year.sum()),
        "net_50": float(ladder50["net_revenue"]),
        "net_75": float(ladder75["net_revenue"]),
        "profit_drop": float(ladder75["profit_drop_vs_50"]),
        "producing_tsa_net_50": float(df.net_50.sum()),
        "producing_tsa_net_75": float(df.net_75.sum()),
        "producing_tsa_drop": float(df.profit_drop.sum()),
        "marginal_supply_bau": float(marginal["unconstrained_marginal_m3"]),
        "bau_net": float(marginal["unconstrained_net_revenue"]),
        "volume_50": float(df.volume_50.sum()),
        "volume_75": float(df.volume_75.sum()),
        "road_segments": int(df.road_segments.fillna(0).sum()),
        "mills": int(df.mills.fillna(0).sum()),
    }
    totals["profit_drop_pct"] = totals["profit_drop"] / totals["net_50"] * 100 if totals["net_50"] else None
    totals["net_75_pct_of_50"] = totals["net_75"] / totals["net_50"] * 100 if totals["net_50"] else None
    totals["marginal_net_50"] = totals["net_50"] - totals["producing_tsa_net_50"]
    totals["marginal_net_75"] = totals["net_75"] - totals["producing_tsa_net_75"]
    totals["marginal_drop"] = totals["profit_drop"] - totals["producing_tsa_drop"]

    def aggregate(group_col: str) -> list[dict]:
        rows = []
        for key, group in df.groupby(group_col, dropna=False):
            net50 = float(group.net_50.sum())
            net75 = float(group.net_75.sum())
            drop = float(group.profit_drop.sum())
            rows.append(
                {
                    group_col: key,
                    "region": (
                        str(group["region"].mode().iloc[0])
                        if group_col == "district"
                        else str(key)
                    ),
                    "tsas": int(len(group)),
                    "aac_m3_per_year": float(group.aac_m3_per_year.sum()),
                    "thlb_ha": float(group.thlb_ha.sum()),
                    "net_50": net50,
                    "net_75": net75,
                    "profit_drop": drop,
                    "profit_drop_pct": (drop / net50 * 100.0) if net50 else None,
                    "tsa_codes": sorted(group.tsa_code.tolist()),
                }
            )
        return sorted(rows, key=lambda item: item["aac_m3_per_year"], reverse=True)

    payload = {
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "totals": totals,
        "ladder": ladder.to_dict(orient="records"),
        "tsas": df.to_dict(orient="records"),
        "regions": aggregate("region"),
        "districts": aggregate("district"),
        "facilities": {
            "bc_facilities": facilities.get("bc_facilities"),
            "bc_processing_lines": facilities.get("bc_processing_lines"),
            "placed": facilities.get("placed"),
            "unplaced": facilities.get("unplaced"),
            "match_methods": facilities.get("match_methods"),
            "wtp_mills": wtp_summary.get("facilities"),
            "wtp_capacity_m3_y": wtp_summary.get("capacity_m3_y"),
            "wtp_by_class": wtp_summary.get("wtp_by_class"),
        },
        "roads": {
            "tsa23_segments": int(
                df.loc[df.tsa_code == "23", "road_segments"].fillna(0).sum()
            ),
            "tsa27_segments": int(
                df.loc[df.tsa_code == "27", "road_segments"].fillna(0).sum()
            ),
            "tsa27_potential_segments": int(
                df.loc[df.tsa_code == "27", "road_potential"].fillna(0).sum()
            ),
            "generic_bundles": int((~df.tsa_code.isin(["23", "27"])).sum()),
            "generic_segments": int(
                df.loc[~df.tsa_code.isin(["23", "27"]), "road_segments"]
                .fillna(0)
                .sum()
            ),
            "real_road_bundles": int(
                df.loc[~df.tsa_code.isin(["23", "27"]), "road_source"]
                .str.contains("DRA/FTEN|potential-only", regex=True)
                .sum()
            ),
            "potential_only_bundles": int(
                df.loc[~df.tsa_code.isin(["23", "27"]), "road_source"]
                .str.contains("potential-only", regex=True)
                .sum()
            ),
            "strategic_bundles": int(
                df.loc[~df.tsa_code.isin(["23", "27"]), "road_source"]
                .str.contains("strategic lattice", regex=True)
                .sum()
            ),
            "real_route_bundles": int(
                df.loc[~df.tsa_code.isin(["23", "27"]), "block_routes_source"]
                .fillna("")
                .str.startswith("real")
                .sum()
            ),
            "real_route_pairs": int(
                df.loc[~df.tsa_code.isin(["23", "27"]), "block_route_graph_pairs"]
                .fillna(0)
                .sum()
            ),
            "bridge_route_pairs": int(
                df.loc[~df.tsa_code.isin(["23", "27"]), "block_route_bridge_pairs"]
                .fillna(0)
                .sum()
            ),
            "fallback_route_pairs": int(
                df.loc[~df.tsa_code.isin(["23", "27"]), "block_route_fallback_pairs"]
                .fillna(0)
                .sum()
            ),
        },
        "route_matrix": route_matrix,
        "marginal_supply": {
            "model": marginal.get("model", "linear"),
            "source": marginal.get("source", "calibrated"),
            "tranche_count": marginal.get("tranche_count"),
            "tranche_cap_m3": marginal.get("tranche_cap_m3"),
            "potential_m3": marginal.get("potential_m3"),
            "m0": marginal.get("marginal_m0"),
            "k": marginal.get("marginal_k"),
            "bau_m3": marginal.get("unconstrained_marginal_m3"),
            "bau_net": marginal.get("unconstrained_net_revenue"),
            "calibration": marginal.get("calibration"),
        },
        "portfolio": portfolio.get("scenarios"),
        "marginal_balance": {
            "net_50": totals["marginal_net_50"],
            "net_75": totals["marginal_net_75"],
            "drop": totals["marginal_drop"],
            "note": "Difference between the provincial ladder and the sum of producing-TSA profits; it is the continuous marginal supply.",
        },
        "links": {
            "region_district_contacts": "https://www2.gov.bc.ca/gov/content/industry/forestry/managing-our-forest-resources/ministry-of-forests-lands-and-natural-resource-operations-region-district-contacts",
            "region_district_layer": "WHSE_ADMIN_BOUNDARIES.ADM_NR_DISTRICTS_SPG",
        },
        "method_notes": [
            "The 50% BAU is the squared-deviation WTP QP reference at 22.5M m3/yr using the 37 real NTHLB/partial-TSA tranches and the full-TSA TSA-facility route matrix; the tranche cap is 50,000 m3/yr.",
            "The 55-75% levels are squared-deviation nonlinear targets, not hard equality constraints.",
            "The 33 generic industrial bundles use DRA/FTEN graphs plus potential spurs; TSAs 04, 08, and 43 use potential-only lattices.",
            "Region and district assignments are the dominant polygon overlap with the BC natural-resource district layer.",
            "TSA 46/47 use the published GBR AAC benchmarks; their legal AAC determinations are not public.",
            "Per-TSA min-cost/max-profit are log-gate screening results; the WTP ladder is the mill-gate accounting case.",
        ],
    }
    OUT.write_text(json.dumps(_clean(payload), indent=2) + "\n")
    print(json.dumps({"path": str(OUT), "tsas": len(df), "aac": totals["aac_m3_per_year"], "regions": len(payload["regions"]), "districts": len(payload["districts"])}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
