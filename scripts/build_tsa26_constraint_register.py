#!/usr/bin/env python3
"""Build the TSA 26 (Quesnel) constraint register.

Sources: AAC Rationale for the Quesnel TSA, June 2017; Quesnel TSA Data
Package, 2015; BC TSA page for the 2024 Three Rivers CFA adjustment.
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa26_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA26_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Non-Crown land, private land, Indian reserves, woodlots and the Three Rivers CFA area (2024)",
    "Existing roads, trails and landings (15,354 ha)",
    "Future roads (3,670 ha over the analysis horizon)",
    "Economic operability and steep slopes (8,071 ha; >40% in the west, >70% in the east)",
    "Old growth management areas (83,881 ha; Permanent-Static and former Permanent-Rotating; Transition OGMA salvage until 2030)",
    "Visual quality objectives (66,144 ha visually sensitive area; 6.5% of the THLB)",
    "Mule deer winter range (1.2% of the THLB; UWR/GAR 2004; selection systems)",
    "Caribou habitat (Itcha-Ilgachuz and mountain caribou WHAs; restricted areas and 25% of the enhanced conventional WHA excluded)",
    "Other wildlife habitat (blue heron core/buffer, pelican WHA access, moose/grizzly LUO measures, fisher/marten biodiversity)",
    "Riparian reserves, riparian management zones, critical fish habitat and lakeshore management areas",
    "Recreation and historic trails (50 m LUO management zones at 85% basal area; Nuxalk-Carrier Grease Trail 200 m buffer not fully accounted)",
    "Cultural heritage and archaeological resources (overlaid with riparian reserves and wildlife tree retention; no additional netdown)",
    "Non-forest, non-productive forest, alpine and low-productivity/problem forest types",
]

APPLIED = [
    {
        "constraint": "AAC",
        "value": "AAC 2,537,081 m3/yr from 2024-09-01 after the Three Rivers CFA. The tactical plan uses the live conifer partition of 1,207,150 m3/yr (2017: 1,250,000 less the 42,850 CFA conifer allocation).",
        "status": "applied",
        "evidence": "tsa26_tactical/summary.json",
    },
    {
        "constraint": "Mill set",
        "value": "BC-SAW-1253 (Quesnel, West Fraser) and BC-SAW-1387 (Hixon, Dunkley Lumber).",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa26_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "20,000-block sample; FHOPS optimal. 12,071,500 m3 over 10 years at 1,207,150 m3/yr.",
        "status": "applied",
        "evidence": "tsa26_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Compiled-tsr curves; native minimum harvestable criteria and utilization; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "20,000 blocks, 2,159 component bridges (548.5 km), 16,782.9 km spurs, 2 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa26_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Dead conifer partition",
        "dpkg_rule": "The 2017 AAC attributes 1,230,000 m3/yr to dead trees; after the CFA the residual is 1,212,931 m3/yr. Dead pine is assumed to fall over 15 years, with the majority gone five years into the forecast; the base case assumes dead pine is commercially viable only for the first five years.",
        "required_layer": "Per-block dead volume and decay/shelf-life attributes",
        "local_status": "the compiled-tsr is a live-volume model; dead volume is not separately attributed",
        "status": "deferred",
        "consequence": "The dead partition is not planned; the 10-year plan covers live conifer only.",
    },
    {
        "constraint": "Deciduous-leading partition",
        "dpkg_rule": "The 2017 AAC caps deciduous-leading stand volume at 127,000 m3/yr; after the CFA the residual is 117,000 m3/yr. The partition prevents overharvest of conifer stands.",
        "required_layer": "Per-block deciduous volume and species profile",
        "local_status": "species-leading is present (AT/AC/ACT/EP) but deciduous-leading stands are excluded from the live conifer candidate pool",
        "status": "deferred",
        "consequence": "The deciduous partition is not planned; deciduous-leading stands are reserved from this live conifer run.",
    },
    {
        "constraint": "OGMA and old-seral spatial",
        "dpkg_rule": "83,881 ha of Permanent-Static and former Permanent-Rotating OGMAs were excluded; Transition OGMAs with >50% dead volume remain salvageable until 2030. Sixteen landscape unit/BEC units are in mature-plus-old deficit.",
        "required_layer": "OGMA and old-seral polygons",
        "local_status": "no local OGMA payload",
        "status": "deferred",
        "consequence": "Old-seral recruitment and Transition OGMA salvage are not modelled.",
    },
    {
        "constraint": "Visual quality objectives",
        "dpkg_rule": "VQOs were established under the CCLUP; 66,144 ha (6.5% of the THLB) is visually sensitive. Disturbance limits were exceeded for about 40% of retention/partial-retention areas and 19% of modification areas during the MPB salvage period.",
        "required_layer": "Visual polygon inventory and VQO classes",
        "local_status": "no local VQO payload",
        "status": "deferred",
        "consequence": "No visual disturbance cap is applied.",
    },
    {
        "constraint": "Mule deer winter range",
        "dpkg_rule": "MDWR is legally designated UWR (2004) with GWM (2007); 1.2% of the THLB. Selection systems are prescribed by snowpack zone and stand structure.",
        "required_layer": "MDWR/UWR polygons and snowpack zones",
        "local_status": "no local MDWR payload",
        "status": "deferred",
        "consequence": "Selection harvesting in MDWR is not modelled.",
    },
    {
        "constraint": "Caribou habitat",
        "dpkg_rule": "Itcha-Ilgachuz northern caribou and mountain caribou WHAs are legally established; restricted areas and 25% of the enhanced conventional WHA were excluded. Group selection, irregular shelterwood or clearcut with reserves are prescribed.",
        "required_layer": "Caribou WHA polygons and GWM classes",
        "local_status": "no local caribou payload",
        "status": "deferred",
        "consequence": "Caribou habitat and silvicultural systems are not re-verified spatially.",
    },
    {
        "constraint": "Other wildlife habitat",
        "dpkg_rule": "Blue heron core/buffer, American white pelican WHA access restrictions, moose high-value wetlands, grizzly critical foraging habitat, fisher and marten habitat are managed through the LUO, CCLUP and FSPs.",
        "required_layer": "Wildlife habitat polygons",
        "local_status": "no local wildlife payload",
        "status": "deferred",
        "consequence": "Wildlife constraints are not re-verified spatially.",
    },
    {
        "constraint": "Riparian and community watersheds",
        "dpkg_rule": "Riparian reserves/management zones, critical fish habitat and lakeshore management areas are embedded in the THLB. The cumulative effects assessment found elevated riparian and streamflow risk in central watersheds and the Cottonwood system.",
        "required_layer": "Riparian, watershed and ECA polygons",
        "local_status": "no local riparian/watershed payload",
        "status": "deferred",
        "consequence": "No community-watershed ECA or riparian buffer is re-verified.",
    },
    {
        "constraint": "Recreation trails and cultural heritage",
        "dpkg_rule": "The LUO defines 50 m management zones on regionally important trails (85% basal area). The Nuxalk-Carrier Grease Trail has a 200 m buffer that was not fully accounted (about 979 ha / 0.1% of THLB). Known archaeological sites are assumed to overlap riparian/WTR reserves.",
        "required_layer": "Trail, CHR and archaeological polygons",
        "local_status": "no local trail/CHR payload",
        "status": "deferred",
        "consequence": "Trail buffers and cultural heritage sites are not re-verified spatially.",
    },
    {
        "constraint": "Adjacency, cutblock size and patch size",
        "dpkg_rule": "FPPR sections 64/65 require green-up and limit cutblocks to 60 ha, but Quesnel licensees hold exemptions. CCLUP patch-size targets apply.",
        "required_layer": "Harvest history and adjacency polygons",
        "local_status": "no local adjacency payload",
        "status": "deferred",
        "consequence": "No green-up or patch-size constraint is applied; the plan may exceed operational adjacency limits.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Non-pine partition",
        "dpkg_rule": "The pre-2017 AAC included a 650,000 m3/yr non-pine partition. The 2017 determination replaced the partition structure with live conifer, dead and deciduous partitions.",
        "status": "deferred",
        "consequence": "The historical non-pine partition is not enforced.",
    },
    {
        "constraint": "MPB unsalvaged losses",
        "dpkg_rule": "Unsalvaged losses are 128,526 m3/yr in the base case, reflected by disturbing that volume each year.",
        "status": "deferred",
        "consequence": "No unsalvaged-loss deduction is applied to the tactical plan.",
    },
    {
        "constraint": "Spruce beetle",
        "dpkg_rule": "Spruce beetle losses are increasing in cruise data but were not significant in the overview flight record; the base case has no explicit spruce-beetle adjustment.",
        "status": "deferred",
        "consequence": "No spruce-beetle mortality or shelf-life adjustment is applied.",
    },
    {
        "constraint": "Grade 4 and waste",
        "dpkg_rule": "Grade 4 cut-control credit has no cap; the draft fibre strategy recommends a 100,000 m3/yr cap. Waste assessment shifts from cruise-based to scale-based as live harvest increases.",
        "status": "deferred",
        "consequence": "No grade 4 or waste adjustment is applied.",
    },
    {
        "constraint": "Genetic gain and managed-stand yield",
        "dpkg_rule": "Managed-stand yields include genetic gain and OAF1; the base case uses VDYP for natural stands and managed-stand curves for regenerated stands.",
        "status": "deferred",
        "consequence": "The compiled curves already embed the assumptions; no additional gain is applied.",
    },
    {
        "constraint": "Climate change and cumulative effects",
        "dpkg_rule": "Climate change is expected to affect ecosystems and disturbance; the cumulative effects assessment identifies hydrological recovery and ECA as priorities.",
        "status": "deferred",
        "consequence": "No climate or cumulative-effects adjustment is applied.",
    },
    {
        "constraint": "Harvest performance and undercut",
        "dpkg_rule": "About 4.5 million m3 of potential harvest accumulated after the 2011 apportionment; recent harvest has been below 3.0 million m3/yr.",
        "status": "deferred",
        "consequence": "The tactical plan does not model the undercut or the transition from salvage to live harvest.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Partial harvesting / alternative silviculture",
        "dpkg_rule": "The base case assumes clearcuts with reserves; selection and shelterwood systems in MDWR and caribou WHAs are represented only through area netdowns.",
        "status": "not modelled",
        "consequence": "No partial-cutting system is modelled.",
    },
    {
        "constraint": "Future forest health",
        "dpkg_rule": "Future forest health and disturbance are not modelled beyond existing conditions.",
        "status": "not modelled",
        "consequence": "No future forest-health adjustment is applied.",
    },
    {
        "constraint": "Carbon objectives",
        "dpkg_rule": "No forest management objectives for carbon were modelled.",
        "status": "not modelled",
        "consequence": "No carbon objective is included.",
    },
    {
        "constraint": "Community watershed ECA",
        "dpkg_rule": "Community watershed constraints are managed through LUO/FSP requirements; no separate ECA model is applied.",
        "status": "not modelled",
        "consequence": "No community-watershed ECA cap is applied.",
    },
]

DATA_AVAILABILITY = {
    "tsa26_aac_rationale_2017": "present (quesnel_tsa_rationale.pdf and extracted text, June 2017)",
    "tsa26_data_package_2015": "present (26ts15dp.pdf and extracted text, 2015)",
    "tsa26_2024_cfa_adjustment": "documented on the BC TSA page and in the Three Rivers CFA announcement; no separate partition order fetched, so the partition split is inferred",
    "tsa26_tsr_instance": "present (compiled-tsr, base_case_tsr)",
    "spatial_thlb": "present: official stand-level THLB overlay (1,020,699 ha); model universe 134,955 rows",
    "dead_volume": "not separately attributed; the compiled-tsr is a live-volume model",
    "deciduous": "species-leading present (AT/AC/ACT/EP); deciduous-leading stands excluded from the live conifer pool",
    "ogma": "missing",
    "vqo": "missing",
    "mdwr": "missing",
    "caribou": "missing",
    "other_wildlife": "missing",
    "riparian": "missing",
    "watersheds": "missing",
    "trails": "missing",
    "cultural_heritage": "missing",
    "adjacency": "missing",
}

PARTITIONS = {
    "aac_m3_per_year": 2_537_081,
    "aac_2017_m3_per_year": 2_607_000,
    "live_conifer_2017_m3_per_year": 1_250_000,
    "dead_2017_m3_per_year": 1_230_000,
    "deciduous_2017_m3_per_year": 127_000,
    "cfa_conifer_m3_per_year": 42_850,
    "cfa_deciduous_m3_per_year": 10_000,
    "cfa_dead_residual_m3_per_year": 17_069,
    "live_conifer_adopted_m3_per_year": 1_207_150,
    "dead_adopted_m3_per_year": 1_212_931,
    "deciduous_adopted_m3_per_year": 117_000,
    "note": (
        "The 2024 Three Rivers CFA reduced the TSA AAC by 69,919 m3/yr. The CFA "
        "carries 42,850 m3/yr conifer and 10,000 m3/yr deciduous; the residual "
        "17,069 m3/yr is attributed to the dead-tree partition. This gives live "
        "conifer 1,250,000 - 42,850 = 1,207,150, deciduous 127,000 - 10,000 = "
        "117,000 and dead 1,230,000 - 17,069 = 1,212,931, which sum to "
        "2,537,081. The partition-level split is inferred, not published."
    ),
}


def main() -> None:
    register = {
        "schema": "fresh.tsa26.constraint_register.v1",
        "tsa": "26",
        "tsa_name": "Quesnel",
        "region": "South",
        "source": "AAC Rationale for the Quesnel TSA, June 2017; Quesnel TSA Data Package, 2015; BC TSA page for the 2024 Three Rivers CFA adjustment",
        "principle": (
            "The official reconstructed THLB (1,020,699 ha) already embeds the "
            "land-base netdowns, including non-Crown land, roads, operability, "
            "OGMA, VQO, mule deer and caribou habitat, riparian areas, trails, "
            "cultural heritage and non-productive forest. Do not reapply them. "
            "Apply only constraints with a local payload and a clear tactical "
            "representation."
        ),
        "thlb": {
            "aflb_ha": 1_375_613,
            "thlb_ha": 1_020_699,
            "embedded": THLB_EMBEDDED,
        },
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "live_conifer_plan_dead_and_deciduous_deferred",
            "note": (
                "The 10-year plan covers the live conifer partition only "
                "(1,207,150 m3/yr). The dead conifer partition (1,212,931) has "
                "a five-year shelf life and is deferred; the deciduous-leading "
                "partition (117,000) is deferred and deciduous-leading stands "
                "are excluded from the live conifer candidate pool."
            ),
        },
        "partitions": PARTITIONS,
        "conclusion": (
            "The TSA 26 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the 2024 CFA-adjusted live conifer "
            "partition (1,207,150 m3/yr), the two-mill set, native TSR ages and "
            "utilization, the multi-mill route, and the 10-year FHOPS tactical "
            "plan. The dead conifer partition (1,212,931 m3/yr), the "
            "deciduous-leading partition (117,000 m3/yr), OGMA/old-seral, VQO, "
            "mule deer, caribou, other wildlife, riparian/community watersheds, "
            "trails/cultural heritage and adjacency are deferred because the "
            "local payloads are missing. Non-pine partition, MPB unsalvaged "
            "losses, spruce beetle, grade 4/waste, genetic gain, climate/"
            "cumulative effects and harvest performance are deferred aspatial "
            "constraints; partial harvesting, future forest health, carbon and "
            "community-watershed ECA are not modelled. The partition-level CFA "
            "split is inferred from the 69,919 m3/yr reduction and the CFA's "
            "42,850 conifer + 10,000 deciduous allocation."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = ["| Constraint | TSA 26 rule / value | Status | Evidence |", "|---|---|---|---|"]
    for x in APPLIED:
        applied_rows.append(f"| {x['constraint']} | {x['value']} | **{x['status']}** | {x['evidence']} |")
    spatial_rows = ["| Constraint | TSA 26 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_SPATIAL:
        spatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    aspatial_rows = ["| Constraint | TSA 26 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_ASPATIAL:
        aspatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    nm_rows = ["| Constraint | TSA 26 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in NOT_MODELLED:
        nm_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **not modelled** | {x['consequence']} |")
    embedded_rows = ["| Embedded THLB netdown |", "|---|"] + [f"| {x} |" for x in THLB_EMBEDDED]
    p = PARTITIONS
    md = f"""# TSA 26 constraint register — Quesnel

Source: {register['source']}.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## AAC and partitions

| Item | Value |
|---|---:|
| AAC from 2024-09-01 | **{p['aac_m3_per_year']:,} m³/yr** |
| 2017 AAC | {p['aac_2017_m3_per_year']:,} m³/yr |
| 2017 live conifer | {p['live_conifer_2017_m3_per_year']:,} m³/yr |
| 2017 dead | {p['dead_2017_m3_per_year']:,} m³/yr |
| 2017 deciduous-leading | {p['deciduous_2017_m3_per_year']:,} m³/yr |
| Three Rivers CFA conifer | {p['cfa_conifer_m3_per_year']:,} m³/yr |
| Three Rivers CFA deciduous | {p['cfa_deciduous_m3_per_year']:,} m³/yr |
| Residual dead reduction | {p['cfa_dead_residual_m3_per_year']:,} m³/yr |
| Adopted live conifer | **{p['live_conifer_adopted_m3_per_year']:,} m³/yr** |
| Adopted dead | {p['dead_adopted_m3_per_year']:,} m³/yr |
| Adopted deciduous-leading | {p['deciduous_adopted_m3_per_year']:,} m³/yr |

{p['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 26 2017 AAC rationale | {DATA_AVAILABILITY['tsa26_aac_rationale_2017']} |
| TSA 26 2015 data package | {DATA_AVAILABILITY['tsa26_data_package_2015']} |
| TSA 26 2024 CFA adjustment | {DATA_AVAILABILITY['tsa26_2024_cfa_adjustment']} |
| TSA 26 TSR instance | {DATA_AVAILABILITY['tsa26_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Dead volume | {DATA_AVAILABILITY['dead_volume']} |
| Deciduous | {DATA_AVAILABILITY['deciduous']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| Mule deer winter range | {DATA_AVAILABILITY['mdwr']} |
| Caribou | {DATA_AVAILABILITY['caribou']} |
| Other wildlife | {DATA_AVAILABILITY['other_wildlife']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| Watersheds | {DATA_AVAILABILITY['watersheds']} |
| Trails | {DATA_AVAILABILITY['trails']} |
| Cultural heritage | {DATA_AVAILABILITY['cultural_heritage']} |
| Adjacency | {DATA_AVAILABILITY['adjacency']} |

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
    print(json.dumps({
        "json": str(OUT_JSON),
        "markdown": str(OUT_MD),
        "embedded": len(THLB_EMBEDDED),
        "applied": len(APPLIED),
        "deferred_spatial": len(DEFERRED_SPATIAL),
        "deferred_aspatial": len(DEFERRED_ASPATIAL),
        "not_modelled": len(NOT_MODELLED),
    }, indent=2))


if __name__ == "__main__":
    main()
