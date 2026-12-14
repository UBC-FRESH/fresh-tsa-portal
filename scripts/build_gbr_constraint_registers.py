#!/usr/bin/env python3
"""Build the TSA 46/47 (GBR North/South) constraint registers.

The registers are screening-grade: the AAC and partitions are published in the
Great Bear Rainforest (Forest Management) Regulation (B.C. Reg. 328/2016), but
the GBR land-use spatial layers and a completed TSR data package are not local.
Geometry is reconstructed from the public FEMIC/VRI full-fragment layer; the
THLB is the public AAC/MAI-derived proxy used by the portal instance.
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT = WS4 / "fresh-tsa-portal/runtime/industrial"
DOCS = WS4 / "fresh-tsa-portal/docs"

EMBEDDED = [
    "GBR Land Use Order protection and special forest management zones, protected areas and conservancies",
    "Non-Crown land, private land, Indian reserves and area-based tenures (TFLs, woodlots, community forests, FNWLs)",
    "Non-forested, non-productive, alpine and low-productivity forest",
    "Old-growth management areas and EBM old-forest retention",
    "Riparian reserves, riparian management zones, fish habitat and lakeshore areas",
    "Wildlife habitat areas and ungulate winter range (marbled murrelet, grizzly, moose, mountain goat, species at risk)",
    "Visual quality objectives and scenic areas",
    "Wildlife tree retention and stand-level retention",
    "Cultural heritage, archaeological sites and First Nations traditional-use values",
    "Community watersheds and hydrological constraints",
    "Roads, trails, landings, operability and steep slopes",
    "Problem forest types and low-volume stands",
    "Deciduous-leading stands and non-merchantable volume",
]

DEFERRED_SPATIAL_COMMON = [
    {
        "constraint": "GBR zoning and EBM spatial layers",
        "rule": "The GBR Land Use Order defines protection, special management and general management zones, and ecosystem-based management objectives.",
        "required_layer": "GBR zoning, EBM and legal land-use polygons",
        "local_status": "no local GBR zoning payload",
        "consequence": "The plan does not enforce GBR zoning or EBM spatial targets.",
    },
    {
        "constraint": "OGMA and old-growth retention",
        "rule": "The GBR Order and land-use objectives require old-forest retention and biodiversity conservation.",
        "required_layer": "OGMA/old-growth and seral-stage polygons",
        "local_status": "no local OGMA payload",
        "consequence": "Old-growth retention is not re-verified spatially.",
    },
    {
        "constraint": "Riparian and fish habitat",
        "rule": "Riparian reserves, management zones and fish-habitat protection apply under the GBR Order/FRPA.",
        "required_layer": "Riparian, stream and fish-habitat polygons",
        "local_status": "no local riparian payload",
        "consequence": "Riparian buffers and fish-habitat constraints are not re-verified.",
    },
    {
        "constraint": "Wildlife habitat",
        "rule": "Marbled murrelet, grizzly, moose, mountain goat and other species-at-risk habitat requirements apply.",
        "required_layer": "Wildlife habitat area and UWR polygons",
        "local_status": "no local wildlife payload",
        "consequence": "Wildlife habitat constraints are not re-verified spatially.",
    },
    {
        "constraint": "Visual quality objectives",
        "rule": "Scenic-area VQOs apply where legally established.",
        "required_layer": "Visual polygon inventory",
        "local_status": "no local VQO payload",
        "consequence": "No visual disturbance cap is applied.",
    },
    {
        "constraint": "Cultural heritage and First Nations values",
        "rule": "Archaeological sites, culturally modified trees and First Nations traditional-use values require protection and consultation.",
        "required_layer": "CHR, archaeological and traditional-use polygons",
        "local_status": "no local cultural payload",
        "consequence": "Cultural and traditional-use constraints are not re-verified.",
    },
    {
        "constraint": "Community watersheds and hydrology",
        "rule": "Community watershed and hydrological recovery objectives apply.",
        "required_layer": "Watershed and ECA polygons",
        "local_status": "no local watershed payload",
        "consequence": "No community-watershed ECA or hydrology cap is applied.",
    },
    {
        "constraint": "AAC partition attributes",
        "rule": "The published AAC partitions and species/area limitations are known, but the model universe lacks the district, Owikeno Lake basin and cedar-species attributes.",
        "required_layer": "District, basin and species-composition attributes",
        "local_status": "missing",
        "consequence": "The published partitions are not enforced spatially.",
    },
    {
        "constraint": "Adjacency, cutblock size and patch size",
        "rule": "FPPR and GBR patch-size/adjacency objectives apply.",
        "required_layer": "Harvest history and adjacency polygons",
        "local_status": "no local adjacency payload",
        "consequence": "No green-up or patch-size constraint is applied.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "EBM aspatial old/mature seral targets",
        "rule": "The GBR Order sets ecosystem-based management biodiversity and old/mature seral objectives.",
        "consequence": "Aspatial seral targets are not modelled.",
    },
    {
        "constraint": "VRI/inventory volume uncertainty",
        "rule": "The VRI is photo-interpreted and has known volume bias; no local audit correction is applied.",
        "consequence": "The plan uses the compiled yield curves as-is.",
    },
    {
        "constraint": "Species proxy and yield-curve uncertainty",
        "rule": "FEMIC uses TIPSY/VDYP curves and species proxies where tables are missing.",
        "consequence": "Species-level volumes are uncertain.",
    },
    {
        "constraint": "Dead volume and forest health",
        "rule": "Dead volume, spruce beetle, windthrow and unsalvaged losses are not separately attributed.",
        "consequence": "No dead-volume or forest-health adjustment is applied.",
    },
    {
        "constraint": "Grade 4 and waste",
        "rule": "Grade 4 cut-control credit and waste assessment affect effective harvest.",
        "consequence": "No grade 4 or waste adjustment is applied.",
    },
    {
        "constraint": "Climate change and cumulative effects",
        "rule": "Climate and cumulative watershed effects are not quantified in the GBR Order.",
        "consequence": "No climate or cumulative-effects adjustment is applied.",
    },
    {
        "constraint": "Harvest performance and economic operability",
        "rule": "Log markets, export access, mill economics and recent harvest performance are not modelled.",
        "consequence": "The plan is a physical-volume screening run, not a market-feasibility test.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Partial harvesting / alternative silviculture",
        "rule": "The base case assumes clearcuts with reserves; selection and other partial systems are not modelled.",
        "consequence": "No partial-cutting system is modelled.",
    },
    {
        "constraint": "Future forest health",
        "rule": "Future forest health and disturbance are not modelled beyond existing conditions.",
        "consequence": "No future forest-health adjustment is applied.",
    },
    {
        "constraint": "Carbon objectives",
        "rule": "No forest management objectives for carbon were modelled.",
        "consequence": "No carbon objective is included.",
    },
    {
        "constraint": "Community watershed ECA",
        "rule": "Community watershed constraints are managed through the GBR Order/FSP requirements; no separate ECA model is applied.",
        "consequence": "No community-watershed ECA cap is applied.",
    },
]

CONFIG = {
    "46": {
        "name": "GBR North",
        "aac": 803000,
        "partitions": {
            "status": "published",
            "crown_land": {"volume_m3_per_year": 468600, "limitation": "Crown land within the North Island Central Coast Forest District, outside the Owikeno Lake basin"},
            "cedar": {"volume_m3_per_year": 113200, "limitation": "Western redcedar and yellow cedar within the Coast Mountain Forest District"},
            "unpartitioned_m3_per_year": 221200,
            "source": "B.C. Reg. 328/2016, s.6",
        },
        "thlb": {
            "derived_ha": 176670.2784,
            "official_total_ha": 207622.3,
            "official_versions": [
                {"year": 2006, "version": 3, "thlb_ha": 94326.449},
                {"year": 2008, "version": 43, "thlb_ha": 2.002},
                {"year": 2010, "version": 24, "thlb_ha": 113293.802},
            ],
            "model_aflb_ha": 2375677.448,
            "spatial_reconstruction": "FEMIC/VRI full fragments + thlb_calibrated_checkpoint; per-block thlb_area/POLYGON_AREA factor calibrated to the AAC/MAI target; ws4 compiles exact managed area.",
            "note": "The spatial THLB pattern is reconstructed from public FEMIC/VRI data and calibrated to the AAC/MAI target (176,670 ha). FEMIC reports 268,970 ha predecessor-derived managed area; the official FAIB GDB has three active old-TSA vintages totalling 207,622 ha (latest single version 113,294 ha). The official layer is Access Only and is used for comparison, not as the plan land base.",
        },
        "mills": ["BC-SAW-488", "BC-SAW-1153", "BC-SAW-711"],
        "mill_targets": {"BC-SAW-488": 779008, "BC-SAW-1153": 19808, "BC-SAW-711": 4184},
        "geometry": {
            "fragments": 169554,
            "model_blocks": 169554,
            "scheduled_blocks": 169554,
            "scheduled_with_geometry": 169554,
            "scheduled_coverage_pct": 100.0,
            "scheduled_missing": 0,
            "candidate_blocks": 20000,
            "candidate_live_m3": 62272033.3,
            "candidate_area_ha": 128185.3,
            "source": "femic/external/femic-tsa46-instance/runtime/tsa46_full_vdyp_20261023/fragments_full.geojson + thlb_calibrated_checkpoint.feather",
        },
        "route": {
            "component_bridges": 414,
            "bridge_km_total": 331.9,
            "bridge_km_max": 5.91,
            "spur_km_total": 36502.6,
            "component_count": 417,
            "transport_share_pct": 74.98,
        },
        "plan": {
            "total_m3": 8030000.0,
            "annual_m3": 803000.0,
            "objective_cad": 541419976.80,
            "solve_s": 13.96,
            "build_s": 275.46,
        },
    },
    "47": {
        "name": "GBR South",
        "aac": 830500,
        "partitions": {
            "status": "no_aac_partitions",
            "apportionment": {"minister_m3_per_year": 608445, "timber_sales_m3_per_year": 222055},
            "source": "B.C. Reg. 328/2016, s.10-11",
        },
        "thlb": {
            "derived_ha": 182720.6304,
            "official_total_ha": 180576.6,
            "official_versions": [
                {"year": 2008, "version": 45, "thlb_ha": 150491.316},
                {"year": 2010, "version": 8, "thlb_ha": 9.532},
                {"year": 2011, "version": 18, "thlb_ha": 1.553},
                {"year": 2015, "version": 2, "thlb_ha": 30074.233},
            ],
            "model_aflb_ha": 692811.906,
            "spatial_reconstruction": "FEMIC/VRI full fragments + thlb_calibrated_checkpoint; per-block thlb_area/POLYGON_AREA factor calibrated to the AAC/MAI target with iterative redistribution; ws4 compiles exact managed area.",
            "note": "The spatial THLB pattern is reconstructed from public FEMIC/VRI data and calibrated to the AAC/MAI target (182,721 ha). FEMIC reports 145,256 ha managed area; the official FAIB GDB has four active old-TSA vintages totalling 180,577 ha, within 1.2%. The official layer is Access Only and is used for comparison, not as the plan land base.",
        },
        "mills": ["BC-SAW-488", "BC-SAW-1153", "BC-SAW-1467"],
        "mill_targets": {"BC-SAW-488": 797329, "BC-SAW-1153": 20274, "BC-SAW-1467": 12897},
        "geometry": {
            "fragments": 73659,
            "model_blocks": 73659,
            "scheduled_blocks": 73659,
            "scheduled_with_geometry": 73659,
            "scheduled_coverage_pct": 100.0,
            "scheduled_missing": 0,
            "candidate_blocks": 23920,
            "candidate_live_m3": 112378391.7,
            "candidate_area_ha": 182720.6,
            "source": "femic/external/femic-tsa47-instance/runtime/tsa47_full_vdyp_20261023/fragments_full.geojson + thlb_calibrated_checkpoint.feather",
        },
        "route": {
            "component_bridges": 804,
            "bridge_km_total": 440.8,
            "bridge_km_max": 4.76,
            "spur_km_total": 18355.8,
            "component_count": 807,
            "transport_share_pct": 63.72,
        },
        "plan": {
            "total_m3": 8305000.0,
            "annual_m3": 830500.0,
            "objective_cad": 386189461.68,
            "solve_s": 16.50,
            "build_s": 404.81,
        },
    },
}


def build(code: str, cfg: dict) -> None:
    p = cfg["partitions"]
    t = cfg["thlb"]
    t["embedded"] = EMBEDDED
    g = cfg["geometry"]
    r = cfg["route"]
    plan = cfg["plan"]
    applied = [
        {"constraint": "AAC", "value": f"AAC {cfg['aac']:,} m3/yr from 2017-01-01 (B.C. Reg. 328/2016).", "status": "applied"},
        {"constraint": "Mill set", "value": ", ".join(cfg["mills"]) + ".", "status": "applied"},
        {"constraint": "Ten-year tactical plan", "value": f"{g['candidate_blocks']:,}-block candidate pool; FHOPS optimal. {plan['total_m3']:,.0f} m3 over 10 years at {plan['annual_m3']:,.0f} m3/yr.", "status": "applied"},
        {"constraint": "Native TSR ages and utilization", "value": "FEMIC compiled curves; native minimum harvestable criteria and utilization.", "status": "applied"},
        {"constraint": "Multi-mill route", "value": f"{g['candidate_blocks']:,} blocks, {r['component_bridges']:,} component bridges ({r['bridge_km_total']:.1f} km), {r['spur_km_total']:,.1f} km spurs, {len(cfg['mills'])} mills.", "status": "applied"},
    ]
    register = {
        "schema": f"fresh.tsa{code}.constraint_register.v1",
        "tsa": code,
        "tsa_name": cfg["name"],
        "region": "Coast",
        "status": "screening_plan_complete",
        "source": "Great Bear Rainforest (Forest Management) Regulation, B.C. Reg. 328/2016; FEMIC/VRI public full-fragment geometry; portal AAC/MAI-derived THLB",
        "principle": (
            "The portal instance THLB is a public AAC/MAI-derived proxy, not an official TSR land base. "
            "The GBR Order land-base and constraint spatial layers are not local. Apply only constraints with "
            "a local payload and a clear tactical representation; label the result screening-only."
        ),
        "thlb": t,
        "applied": applied,
        "deferred_spatial": DEFERRED_SPATIAL_COMMON,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "aac_partitions": p,
        "geometry_reconstruction": g,
        "route": r,
        "tactical_plan": plan,
        "data_availability": {
            "gbr_regulation": "present (B.C. Reg. 328/2016, open BC Laws)",
            "gbr_land_use_order": "public; spatial zoning/EBM layers not local",
            "femic_vri_fragments": f"present: {g['fragments']:,} full VRI fragments",
            "model_universe": f"spatial VRI/FEMIC compiled dataset: {g['model_blocks']:,} blocks",
            "scheduled_blocks_with_geometry": f"{g['scheduled_with_geometry']:,} of {g['scheduled_blocks']:,} ({g['scheduled_coverage_pct']:.2f}%)",
            "official_thlb": "Access Only; totals used for comparison only",
            "ogma": "missing",
            "riparian": "missing",
            "wildlife": "missing",
            "vqo": "missing",
            "cultural": "missing",
            "watersheds": "missing",
            "adjacency": "missing",
        },
        "conclusion": (
            f"TSA {code} ({cfg['name']}) has a screening 10-year tactical plan built on the public FEMIC/VRI full-fragment geometry and the portal "
            f"AAC/MAI-derived THLB. The plan covers {g['scheduled_with_geometry']:,} of {g['scheduled_blocks']:,} scheduled blocks "
            f"({g['scheduled_coverage_pct']:.2f}%) and produces {plan['total_m3']:,.0f} m3 at exactly {plan['annual_m3']:,.0f} m3/yr. "
            "The GBR zoning/EBM, OGMA, riparian, wildlife, VQO, cultural, watershed and adjacency layers are deferred; the official "
            "partitions are documented but not enforced spatially. The plan is screening-only: not a TSR base case or an operational plan."
        ),
    }
    out_json = OUT / f"tsa{code}_setup" / "constraint_register.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = ["| Constraint | Rule / value | Status |", "|---|---|---|"]
    for x in applied:
        applied_rows.append(f"| {x['constraint']} | {x['value']} | **{x['status']}** |")
    spatial_rows = ["| Constraint | Rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_SPATIAL_COMMON:
        spatial_rows.append(f"| {x['constraint']} | {x['rule']} | **deferred** | {x['consequence']} |")
    aspatial_rows = ["| Constraint | Rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_ASPATIAL:
        aspatial_rows.append(f"| {x['constraint']} | {x['rule']} | **deferred** | {x['consequence']} |")
    nm_rows = ["| Constraint | Rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in NOT_MODELLED:
        nm_rows.append(f"| {x['constraint']} | {x['rule']} | **not modelled** | {x['consequence']} |")
    embedded_rows = ["| Embedded THLB netdown |", "|---|"] + [f"| {x} |" for x in EMBEDDED]
    if code == "46":
        partition_md = f"""| Partition | Volume | Area / species limitation |
|---|---:|---|
| Crown-land partition | {p['crown_land']['volume_m3_per_year']:,} m³/yr | {p['crown_land']['limitation']} |
| Cedar partition | {p['cedar']['volume_m3_per_year']:,} m³/yr | {p['cedar']['limitation']} |
| Unpartitioned | {p['unpartitioned_m3_per_year']:,} m³/yr | remainder |

Source: {p['source']}. The model universe lacks district, Owikeno Lake basin and cedar-species attributes, so these partitions are documented but not enforced spatially."""
    else:
        partition_md = f"""The regulation sets a single AAC of **{cfg['aac']:,} m³/yr** with **no AAC partitions**. The apportionment is **{p['apportionment']['minister_m3_per_year']:,} m³/yr** to the minister and **{p['apportionment']['timber_sales_m3_per_year']:,} m³/yr** to the timber sales manager. Source: {p['source']}. Species composition and cedar supply are not enforced spatially."""
    md = f"""# TSA {code} constraint register — {cfg['name']}

Status: **screening plan complete**. Source: {register['source']}.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## AAC and partitions

| Item | Value |
|---|---:|
| AAC | **{cfg['aac']:,} m³/yr** |
| Effective date | 2017-01-01 |
| Partition status | **{p['status']}** |

{partition_md}

## THLB reconciliation

| Item | Value |
|---|---:|
| Derived instance THLB | {t['derived_ha']:,.1f} ha |
| Official FAIB GDB total (all active vintages) | {t['official_total_ha']:,.1f} ha |
| Model AFLB | {t['model_aflb_ha']:,.1f} ha |

{t['note']}

## Geometry reconstruction

| Item | Value |
|---|---:|
| FEMIC full VRI fragments | {g['fragments']:,} |
| Model universe blocks | {g['model_blocks']:,} |
| Compiled blocks | {g['scheduled_blocks']:,} |
| Compiled blocks with geometry | **{g['scheduled_with_geometry']:,}** ({g['scheduled_coverage_pct']:.2f}%) |
| Compiled blocks without geometry | {g['scheduled_missing']:,} |
| Candidate blocks | **{g['candidate_blocks']:,}** |
| Candidate live volume | {g['candidate_live_m3']/1e6:,.2f}M m³ |
| Candidate area | {g['candidate_area_ha']:,.1f} ha |

Source: `{g['source']}`. The FEMIC GeoJSON is labelled EPSG:4326 but carries EPSG:3005 coordinates; centroids were computed in EPSG:3005 and transformed to EPSG:4326.

## Deferred spatial layers

{chr(10).join(spatial_rows)}

## Deferred aspatial constraints

{chr(10).join(aspatial_rows)}

## Not modelled

{chr(10).join(nm_rows)}

## Embedded THLB netdowns (do not reapply)

{chr(10).join(embedded_rows)}

## Route and plan

| KPI | Value |
|---|---:|
| Candidate blocks | {g['candidate_blocks']:,} |
| Component bridges | {r['component_bridges']:,} |
| Bridge length | {r['bridge_km_total']:.1f} km (max {r['bridge_km_max']:.2f} km) |
| Spur length | {r['spur_km_total']:,.1f} km |
| Transport share of objective | {r['transport_share_pct']:.1f}% |
| 10-year production | {plan['total_m3']:,.0f} m³ |
| Annual production | {plan['annual_m3']:,.0f} m³/yr |
| Objective | {plan['objective_cad']:,.0f} CAD |
| Termination | optimal |
| Solve / build | {plan['solve_s']:.2f} s / {plan['build_s']:.2f} s |

## Conclusion

{register['conclusion']}
"""
    (DOCS / f"TSA{code}_CONSTRAINTS.md").write_text(md)
    print(code, "embedded", len(EMBEDDED), "applied", len(applied), "deferred_spatial", len(DEFERRED_SPATIAL_COMMON), "deferred_aspatial", len(DEFERRED_ASPATIAL), "not_modelled", len(NOT_MODELLED))


def main() -> None:
    for code, cfg in CONFIG.items():
        build(code, cfg)


if __name__ == "__main__":
    main()
