#!/usr/bin/env python3
"""Build the TSA 23 (100 Mile House) constraint register.

Source: 100 Mile House TSA AAC Rationale, November 2013 (23ts13ra.pdf);
100 Mile House TSA Data Package, 2012 (23tsdp12.pdf); BC TSA page for the
2018 two-tier AAC and 2014 Clinton CFA adjustment.
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa23_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA23_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Area-based tenures (Clinton CFA and woodlot; the unissued 65,446 ha CFA + 1,200 ha woodlot were excluded in error)",
    "Existing and future roads, trails and landings (2.25% existing CFLB reduction; 1% future reduction)",
    "Non-commercial cover (aspen/birch included; juniper, whitebark pine and cottonwood excluded)",
    "Old growth management areas (permanent/rotating excluded; transitional not excluded; 7,859 ha of OGMA in THLB)",
    "Riparian reserves (1.3%) and lakeshore management zones (0.7%)",
    "Ungulate winter range U-5-003",
    "Scenic areas and visual quality objectives",
    "Designated community watershed",
    "Old seral and landscape-level biodiversity targets (Cariboo-Chilcotin LUP)",
    "Wildlife tree retention and stand-level biodiversity",
    "MPB dead pine (41 million m3 killed; 15-year shelf life; outside the live AAC)",
    "Marginally economic forest types (included in the THLB)",
]

APPLIED = [
    {
        "constraint": "AAC",
        "value": "AAC 967,805 m3/yr from 2018-11-07, of which no more than 477,707 m3/yr is attributable to live trees. The 2013 determination set 2,000,000 m3/yr for 2013-2018 (live max 500,000) and 1,000,000 m3/yr thereafter (live max 500,000); the Clinton CFA reduced it to 967,805.",
        "status": "applied",
        "evidence": "tsa23_tactical/summary.json",
    },
    {
        "constraint": "Live partition",
        "value": "Maximum 477,707 m3/yr live; the live plan uses exactly 477,707 m3/yr.",
        "status": "applied",
        "evidence": "tsa23_tactical/summary.json",
    },
    {
        "constraint": "Mill set",
        "value": "BC-SAW-697 (100 Mile House), BC-SAW-810 (100 Mile House).",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa23_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year live tactical plan",
        "value": "20,000-block sample; FHOPS optimal. 4,777,070 m3 live over 10 years at 477,707 m3/yr.",
        "status": "applied",
        "evidence": "tsa23_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Compiled-tsr curves; native minimum harvestable criteria and utilization; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "20,000 blocks, 1,188 component bridges (291.6 km), 7,782.5 km spurs, 2 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa23_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Dead-volume component",
        "dpkg_rule": "The AAC is 967,805 m3/yr with a 477,707 m3/yr live maximum; the remaining 490,098 m3/yr is dead volume. Dead pine has a 15-year shelf life and 41 million m3 was killed.",
        "required_layer": "Per-block dead volume and shelf-life attributes",
        "local_status": "the compiled dataset has live volume only",
        "status": "deferred",
        "consequence": "The tactical plan covers only the 477,707 m3/yr live partition; the 490,098 m3/yr dead component is not modelled.",
    },
    {
        "constraint": "OGMA verification",
        "dpkg_rule": "Permanent/rotating OGMAs are excluded; 7,859 ha of OGMA were included in the THLB in the base case, a 1% overestimate.",
        "required_layer": "OGMA polygons",
        "local_status": "no local OGMA payload",
        "status": "deferred",
        "consequence": "The plan may harvest in OGMA; the AAC already reflects the 1% reduction.",
    },
    {
        "constraint": "Riparian and lakeshore verification",
        "dpkg_rule": "Riparian 1.3% and lakeshore management zones 0.7% were applied as area reductions without comprehensive riparian mapping.",
        "required_layer": "Riparian and lakeshore polygons",
        "local_status": "no local riparian payload",
        "status": "deferred",
        "consequence": "The plan does not re-verify riparian/lakeshore retention.",
    },
    {
        "constraint": "UWR U-5-003",
        "dpkg_rule": "GAR Order U-5-003 (2004, amended 2007) establishes ungulate winter range and general wildlife measures.",
        "required_layer": "UWR polygons",
        "local_status": "no local UWR payload",
        "status": "deferred",
        "consequence": "No UWR constraint is applied beyond the THLB netdown.",
    },
    {
        "constraint": "Visual quality objectives",
        "dpkg_rule": "Scenic areas and VQOs are established under the Cariboo-Chilcotin LUP; accepted as modelled in the base case.",
        "required_layer": "Visual polygon inventory",
        "local_status": "no local VQO payload",
        "status": "deferred",
        "consequence": "No visual quality cap is applied.",
    },
    {
        "constraint": "Community watershed",
        "dpkg_rule": "One designated community watershed is managed through FSP commitments; accepted as modelled in the base case.",
        "required_layer": "Community watershed polygon and ECA layer",
        "local_status": "no local watershed payload",
        "status": "deferred",
        "consequence": "No community-watershed ECA cap is applied.",
    },
    {
        "constraint": "Seral and old-growth targets",
        "dpkg_rule": "Cariboo-Chilcotin LUP old-seral and landscape-level biodiversity targets; transitional OGMAs expire in 2030.",
        "required_layer": "Landscape unit/BEC seral classification",
        "local_status": "no local seral payload",
        "status": "deferred",
        "consequence": "No seral/old-growth constraint is applied.",
    },
    {
        "constraint": "First Nations cultural areas",
        "dpkg_rule": "Canim Lake Band requested four watersheds closed and wider riparian buffers; Skeetchestn requested wider buffers in the Deadman River watershed.",
        "required_layer": "First Nations cultural-area and watershed polygons",
        "local_status": "no local cultural-area boundary",
        "status": "deferred",
        "consequence": "No cultural-area closure is applied.",
    },
    {
        "constraint": "MPB dead pine salvage",
        "dpkg_rule": "The base case assumed dead pine remains commercial for 15 years; salvage focus was central to the 2.0M/1.0M two-tier AAC.",
        "required_layer": "Per-block dead pine volume and shelf life",
        "local_status": "the compiled dataset has live volume only",
        "status": "deferred",
        "consequence": "No dead pine salvage volume is modelled.",
    },
    {
        "constraint": "Marginally economic forest types",
        "dpkg_rule": "Problem forest types are included in the THLB and contribute significantly to the mid-term supply.",
        "required_layer": "Per-block volume/stand-quality attributes",
        "local_status": "no marginally economic classification in the compiled dataset",
        "status": "deferred",
        "consequence": "The plan does not enforce the marginally economic harvest profile.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Non-recoverable losses (NRL)",
        "dpkg_rule": "NRL was underestimated by 15,000 m3/yr because small-scale salvage did not occur; this is 0.8% short-, 1.7% mid- and 0.9% long-term.",
        "status": "deferred",
        "consequence": "The AAC already reflects the NRL adjustment; the tactical plan uses live curves.",
    },
    {
        "constraint": "Area-based tenures",
        "dpkg_rule": "Excluding the unissued 65,446 ha CFA and 1,200 ha woodlot understated the base case by 22,000 m3/yr (1-2%).",
        "status": "deferred",
        "consequence": "The AAC already reflects the +22,000 m3/yr adjustment.",
    },
    {
        "constraint": "MPB mortality estimates",
        "dpkg_rule": "Not using the revised MPB mortality estimates understated the mid-term by 20,000 m3/yr (about 2%).",
        "status": "deferred",
        "consequence": "The AAC already reflects the +20,000 m3/yr adjustment.",
    },
    {
        "constraint": "Log grade / dead potential",
        "dpkg_rule": "Not accounting for dead potential understated short/mid-term supply by about 5%.",
        "status": "deferred",
        "consequence": "The live plan does not add dead potential.",
    },
    {
        "constraint": "Future road density",
        "dpkg_rule": "Road density has increased up to twice the historic level; the 1% future road reduction underestimates long-term alienation.",
        "status": "deferred",
        "consequence": "No additional future-road reduction is applied.",
    },
    {
        "constraint": "Site productivity and natural regeneration",
        "dpkg_rule": "New provincial site productivity mapping and natural regeneration of unsalvaged dead pine stands are not in the base case; both are unquantified positive pressures.",
        "status": "deferred",
        "consequence": "No productivity/regeneration adjustment is applied.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Spatial harvest block patterns",
        "dpkg_rule": "The base case model did not simulate harvest block patterns or spatial constraints, likely overestimating flexibility.",
        "status": "not modelled",
        "consequence": "The tactical plan is a volume/route screen, not a spatial schedule.",
    },
    {
        "constraint": "Climate change",
        "dpkg_rule": "Climate change is expected to affect growth, fire and pests; no adjustment was made.",
        "status": "not modelled",
        "consequence": "No climate adjustment is applied.",
    },
    {
        "constraint": "Partial harvesting / alternative silviculture",
        "dpkg_rule": "The base case assumes clearcuts with reserves; partial harvesting is not modelled.",
        "status": "not modelled",
        "consequence": "No partial-cutting system is modelled.",
    },
    {
        "constraint": "Future forest health",
        "dpkg_rule": "Spruce bark beetle and other pests continue to cause mortality; future losses are not modelled.",
        "status": "not modelled",
        "consequence": "No future forest-health adjustment is applied.",
    },
]

DATA_AVAILABILITY = {
    "tsa23_aac_rationale_2013": "present (23ts13ra.pdf and extracted text, November 2013)",
    "tsa23_data_package_2012": "present (23tsdp12.pdf and extracted text)",
    "tsa23_2018_aac_adjustment": "documented on the BC TSA page; no separate rationale fetched",
    "tsa23_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "present (official 2014 THLB layer, 670,372 ha)",
    "dead_volume": "missing (compiled dataset has live volume only)",
    "vqo": "missing",
    "ogma": "missing",
    "riparian": "missing (aspatial reduction embedded)",
    "uwh": "missing",
    "wildlife_tree_patches": "missing",
    "community_watersheds": "missing",
    "cultural_heritage": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa23.constraint_register.v1",
        "tsa": "23",
        "tsa_name": "100 Mile House",
        "region": "South",
        "source": "100 Mile House TSA AAC Rationale, November 2013; 100 Mile House TSA Data Package, 2012; BC TSA page for the 2018 AAC and 2014 Clinton CFA adjustment",
        "principle": (
            "The official reconstructed THLB (670,372 ha) already embeds the "
            "land-base netdowns, including OGMA, riparian, UWR, VQO, seral, "
            "non-commercial cover and road exclusions. Do not reapply them. "
            "Apply only constraints with a local payload and a clear tactical "
            "representation."
        ),
        "thlb": {"aflb_ha": 839_789, "thlb_ha": 670_372, "embedded": THLB_EMBEDDED},
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "dead_component_deferred",
            "note": "The AAC has a 477,707 m3/yr live maximum and a 490,098 m3/yr dead component; the compiled dataset is live-only, so the tactical plan covers the live partition.",
        },
        "partitions": {
            "aac_m3_per_year": 967_805,
            "aac_2013_2018_m3_per_year": 2_000_000,
            "live_max_m3_per_year": 477_707,
            "dead_component_m3_per_year": 490_098,
            "note": "The 2013 two-tier AAC was 2.0M (live max 500k) for 2013-2018 and 1.0M (live max 500k) thereafter; the Clinton CFA reduced it to 967,805 with a 477,707 live maximum.",
        },
        "conclusion": (
            "The TSA 23 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the 967,805 m3/yr AAC, the 477,707 m3/yr "
            "live maximum, the two-mill set, native TSR ages/utilization, the "
            "multi-mill route, and the 10-year FHOPS live tactical plan. The "
            "490,098 m3/yr dead component is deferred because the compiled "
            "dataset has live volume only. OGMA, riparian/lakeshore, UWR, VQO, "
            "community watershed, seral, First Nations cultural areas, MPB dead "
            "pine and marginally economic types are deferred because the local "
            "payloads are missing. NRL, area-based tenures, MPB mortality, log "
            "grade, future roads and site productivity are deferred aspatial "
            "constraints; spatial block patterns, climate, partial harvesting and "
            "future forest health are not modelled."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = ["| Constraint | TSA 23 rule / value | Status | Evidence |", "|---|---|---|---|"]
    for x in APPLIED:
        applied_rows.append(f"| {x['constraint']} | {x['value']} | **{x['status']}** | {x['evidence']} |")
    spatial_rows = ["| Constraint | TSA 23 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_SPATIAL:
        spatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    aspatial_rows = ["| Constraint | TSA 23 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_ASPATIAL:
        aspatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    nm_rows = ["| Constraint | TSA 23 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in NOT_MODELLED:
        nm_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **not modelled** | {x['consequence']} |")
    embedded_rows = ["| Embedded THLB netdown |", "|---|"] + [f"| {x} |" for x in THLB_EMBEDDED]
    p = register["partitions"]
    md = f"""# TSA 23 constraint register — 100 Mile House

Source: {register['source']}.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## AAC and live/dead partition

| Item | Value |
|---|---:|
| AAC from 2018-11-07 | **{p['aac_m3_per_year']:,} m³/yr** |
| AAC 2013-2018 | {p['aac_2013_2018_m3_per_year']:,} m³/yr |
| Live maximum | {p['live_max_m3_per_year']:,} m³/yr |
| Dead component | {p['dead_component_m3_per_year']:,} m³/yr |

{p['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 23 2013 AAC rationale | {DATA_AVAILABILITY['tsa23_aac_rationale_2013']} |
| TSA 23 2012 data package | {DATA_AVAILABILITY['tsa23_data_package_2012']} |
| TSA 23 2018 AAC adjustment | {DATA_AVAILABILITY['tsa23_2018_aac_adjustment']} |
| TSA 23 TSR instance | {DATA_AVAILABILITY['tsa23_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Dead volume | {DATA_AVAILABILITY['dead_volume']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| UWR / WHA | {DATA_AVAILABILITY['uwh']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| Community watersheds | {DATA_AVAILABILITY['community_watersheds']} |
| Cultural heritage | {DATA_AVAILABILITY['cultural_heritage']} |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

{chr(10).join(aspatial_rows)}

## Not modelled

{chr(10).join(nm_rows)}

## Embedded THLB netdowns (do not reapply)

{chr(10).join(embedded_rows)}

The official reconstructed THLB is **{register['thlb']['thlb_ha']:,} ha**;
AFLB is **{register['thlb']['aflb_ha']:,} ha**.

## Live/dead

**{register['live_dead']['status']}** — {register['live_dead']['note']}

## Conclusion

{register['conclusion']}
"""
    OUT_MD.write_text(md)
    print(json.dumps({"json": str(OUT_JSON), "markdown": str(OUT_MD), "embedded": len(THLB_EMBEDDED), "applied": len(APPLIED), "deferred_spatial": len(DEFERRED_SPATIAL), "deferred_aspatial": len(DEFERRED_ASPATIAL), "not_modelled": len(NOT_MODELLED)}, indent=2))


if __name__ == "__main__":
    main()
