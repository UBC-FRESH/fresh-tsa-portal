#!/usr/bin/env python3
"""Build the TSA 27 (Revelstoke) constraint register.

Sources: Rationale for Allowable Annual Cut Determination, Revelstoke TSA,
July 2011; Revelstoke TSR #4 Data Package, November 2009; BC TSA instance
metadata for the 2022 Table 14 land-base target.
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa27_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA27_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "TFLs and non-TSA ownership classes (TFL 23, TFL 55, TFL 56, Mount Revelstoke and Glacier National Parks, private land, Indian reserves)",
    "Non-forested and non-productive forest (about 55% of the 527,005 ha analysis area)",
    "Caribou GAR order U-3-005 reserves (18,909 ha of status-quo and incremental reserves, plus inoperable caribou management areas)",
    "OGMA and MOGMA spatial biodiversity reserves under the Revelstoke Higher Level Plan Order (23,000 ha old and 11,000 ha mature-plus-old tightly constrained)",
    "Ungulate winter range U-4-001 for mule deer and moose (10-40% above the threshold age, maximum 40% below 21 years)",
    "Visual quality objectives (16,222 ha, about 28% of the THLB; legally established in 2000 and updated in 2007)",
    "Existing wildlife tree patches",
    "Future wildlife tree retention (7% default cutblock retention; 0.41% future yield reduction)",
    "Grizzly bear high-value avalanche chute buffers (50 m forested buffer under the RHLPO)",
    "Revelstoke Mountain Resort boundary (excluded)",
    "Problem forest types (balsam-leading >80% balsam; hemlock-leading >80% hemlock; included in the THLB but harvest-monitored)",
    "Deciduous-leading stands (included in the base case, but deciduous volume should be excluded; about a 3% short-term overestimate)",
    "Roads, trails, landings, operability/steep slopes, riparian reserves, community watersheds, cultural heritage and First Nations values",
]

APPLIED = [
    {
        "constraint": "AAC",
        "value": "AAC 225,000 m3/yr from 2011-07-28. The determination has no AAC partitions.",
        "status": "applied",
        "evidence": "tsa27_tactical/summary.json",
    },
    {
        "constraint": "Mill set",
        "value": "BC-SAW-281 (Revelstoke, Gorman/Downie), BC-SAW-1704 (Revelstoke, Joe Kozek), BC-SAW-704 (Malakwa, Hyde).",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa27_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "3,142-block candidate pool; FHOPS optimal. 2,250,000 m3 over 10 years at 225,000 m3/yr.",
        "status": "applied",
        "evidence": "tsa27_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Compiled-tsr curves; native minimum harvestable criteria and utilization; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "3,142 blocks, 102 component bridges (18.8 km), 3,215.0 km spurs, 3 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa27_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "OGMA and MOGMA spatial biodiversity",
        "dpkg_rule": "The RHLPO spatially defines old and mature-plus-old retention. OGMAs/MOGMAs are applied for the first 10 years, then aspatial forest-cover constraints. Within the THLB, 23,000 ha of old and 11,000 ha of mature-plus-old are tightly constrained.",
        "required_layer": "OGMA/MOGMA polygons and landscape-unit/BEC targets",
        "local_status": "no local OGMA/MOGMA payload",
        "status": "deferred",
        "consequence": "Old/mature-plus-old retention is not re-verified spatially.",
    },
    {
        "constraint": "Caribou reserves",
        "dpkg_rule": "GAR order U-3-005 (2009, amended 2010) established status-quo and incremental no-harvest reserves for the Revelstoke-Shuswap herd, excluding 18,909 ha from the THLB.",
        "required_layer": "Caribou reserve polygons and GAR classes",
        "local_status": "no local caribou payload",
        "status": "deferred",
        "consequence": "Caribou reserves are not re-verified spatially.",
    },
    {
        "constraint": "Ungulate winter range",
        "dpkg_rule": "GAR order U-4-001 (2007) requires 10-40% of each UWR management unit above a 60-100 year threshold and no more than 40% below 21 years.",
        "required_layer": "UWR polygons and management-unit targets",
        "local_status": "no local UWR payload",
        "status": "deferred",
        "consequence": "Mule deer and moose winter-range structure is not re-verified.",
    },
    {
        "constraint": "Visual quality objectives",
        "dpkg_rule": "VQOs cover 16,222 ha (about 28% of the THLB). They are modelled as maximum disturbance constraints; visual design is expected to improve as harvest shifts into scenic areas.",
        "required_layer": "Visual polygon inventory and VQO classes",
        "local_status": "no local VQO payload",
        "status": "deferred",
        "consequence": "No visual disturbance cap is applied.",
    },
    {
        "constraint": "Grizzly bear avalanche chute buffers",
        "dpkg_rule": "The RHLPO requires a 50 m forested buffer on one side of avalanche chutes in high-value grizzly habitat; about 70% of the mapping was complete and unvalidated at the time of the analysis.",
        "required_layer": "High-value grizzly habitat and avalanche chute polygons",
        "local_status": "no local grizzly payload",
        "status": "deferred",
        "consequence": "Grizzly bear buffers are not re-verified spatially.",
    },
    {
        "constraint": "Wildlife tree retention",
        "dpkg_rule": "Existing WTPs were excluded from the THLB; future retention uses the 7% default and a 500 m maximum spacing, reducing future yields by 0.41%.",
        "required_layer": "WTP and retention polygons",
        "local_status": "no local WTR payload",
        "status": "deferred",
        "consequence": "Existing and future wildlife tree retention is not re-verified spatially.",
    },
    {
        "constraint": "Problem forest types",
        "dpkg_rule": "Balsam-leading (>80% balsam) and hemlock-leading (>80% hemlock) stands were included in the THLB based on 2002-2007 harvest performance; hemlock harvest later declined. Excluding hemlock-leading stands would reduce short/mid supply about 6% and long-term supply about 5%.",
        "required_layer": "Per-block species composition and harvest performance",
        "local_status": "species-leading is present; the harvest-performance trend is not modelled",
        "status": "deferred",
        "consequence": "The plan may over-harvest hemlock-leading stands relative to recent performance.",
    },
    {
        "constraint": "Deciduous-leading stands",
        "dpkg_rule": "Deciduous species are not harvested extensively; the base case yield tables should have excluded deciduous volume, which overestimated short-term supply by 2.6-3.5%.",
        "required_layer": "Per-block deciduous volume and species profile",
        "local_status": "species-leading is present (ACT/EP/AT); deciduous-leading stands are excluded from the candidate pool",
        "status": "deferred",
        "consequence": "The deciduous volume overestimate is removed from the plan by excluding deciduous-leading stands, but mixed stands may still carry some deciduous volume.",
    },
    {
        "constraint": "Riparian, watersheds, trails and cultural heritage",
        "dpkg_rule": "Riparian reserves, community watersheds, trails and archaeological/cultural values are managed through the RHLPO, FRPA and FSPs; known sites are assumed to overlap other reserves.",
        "required_layer": "Riparian, watershed, trail, CHR and archaeological polygons",
        "local_status": "no local payload",
        "status": "deferred",
        "consequence": "Riparian, watershed, trail and cultural constraints are not re-verified spatially.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Deciduous volume adjustment",
        "dpkg_rule": "Removing deciduous volume from existing stand yield tables reduced short-term supply by 2.6-3.5%; the determination accounted for about a 3% overestimate.",
        "status": "deferred",
        "consequence": "The AAC already embeds the adjustment; the plan excludes deciduous-leading stands but does not subtract mixed-stand deciduous volume.",
    },
    {
        "constraint": "VRI audit volume adjustment",
        "dpkg_rule": "The VRI audit found inventory volumes underestimated by about 17% overall; applying audit-corrected volumes for hemlock, cedar and spruce-balsam increased short- and mid-term supply by 7% and 4%.",
        "status": "deferred",
        "consequence": "The AAC embeds the adjustment; the compiled-tsr yields are used as-is.",
    },
    {
        "constraint": "Interior log grade and dead potential",
        "dpkg_rule": "The 2006 interior log grade change means Grade 3/5 dead and dry volume counts against the AAC; dead potential is 3.7-5.1% of green volume in existing stands older than 60 years, and the base case omitted it.",
        "status": "deferred",
        "consequence": "The AAC includes an allowance, but dead potential is not separately attributed in the live-volume model.",
    },
    {
        "constraint": "Managed stand age and genetic gain",
        "dpkg_rule": "Incorrect age assignments for some managed stands and overestimation of average genetic gain resulted in about a 3% mid-term underestimation.",
        "status": "deferred",
        "consequence": "The AAC embeds the adjustment; the compiled curves are used as-is.",
    },
    {
        "constraint": "Problem forest type harvest performance",
        "dpkg_rule": "Hemlock-leading stands were included based on 2002-2007 harvest, but harvest later declined; excluding them would reduce short/mid supply about 6% and long-term supply about 5%.",
        "status": "deferred",
        "consequence": "The plan does not model the hemlock harvest decline.",
    },
    {
        "constraint": "Climate change and cumulative effects",
        "dpkg_rule": "Climate change and cumulative watershed effects are not quantified in the determination.",
        "status": "deferred",
        "consequence": "No climate or cumulative-effects adjustment is applied.",
    },
    {
        "constraint": "Harvest performance and economic operability",
        "dpkg_rule": "The base case initial level is 207,000 m3/yr; the rationale's adjustments imply about 226,000 m3/yr, and the AAC is 225,000. Recent harvest performance and mill economics are not modelled.",
        "status": "deferred",
        "consequence": "The plan is a physical-volume plan, not a market-feasibility test.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Partial harvesting / alternative silviculture",
        "dpkg_rule": "The base case assumes clearcuts with reserves; selection and other partial systems are not modelled.",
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
        "dpkg_rule": "Community watershed constraints are managed through RHLPO/FSP requirements; no separate ECA model is applied.",
        "status": "not modelled",
        "consequence": "No community-watershed ECA cap is applied.",
    },
]

DATA_AVAILABILITY = {
    "tsa27_aac_rationale_2011": "present (27ts11ra.pdf and extracted text, July 2011)",
    "tsa27_data_package_2010": "present (Revelstoke_TSR4_Data_Package_23_Nov_09.pdf and extracted text)",
    "tsa27_analysis_report_2010": "not fetched; the rationale references the Forsite TSR #4 analysis report",
    "tsa27_tsr_instance": "present (compiled-tsr, base_case_tsr)",
    "spatial_thlb": "present: official 2009 binary THLB surface (236,125.5 ha AFLB / 57,907.5 ha THLB), scaled to the 2022 Table 14 target (216,217 ha AFLB / 51,454 ha THLB); 8,144 polygons",
    "vri": "present: 53,380 VRI rows / 216,217 ha",
    "deciduous": "species-leading present (ACT/EP/AT); deciduous-leading stands excluded from the candidate pool",
    "dead_potential": "not separately attributed; the compiled-tsr is a live-volume model",
    "ogma": "missing",
    "vqo": "missing",
    "uwr": "missing",
    "caribou": "missing",
    "grizzly": "missing",
    "wtr": "missing",
    "riparian": "missing",
    "watersheds": "missing",
    "trails": "missing",
    "cultural_heritage": "missing",
}

PARTITIONS = {
    "aac_m3_per_year": 225_000,
    "status": "no_aac_partitions",
    "base_case_initial_m3_per_year": 207_000,
    "rationale_adjusted_initial_m3_per_year": 226_000,
    "base_case_mid_m3_per_year": 135_900,
    "long_term_m3_per_year": 240_500,
    "note": (
        "The 2011 determination sets a single AAC of 225,000 m3/yr with no "
        "partitions. The base case initial level is 207,000 m3/yr; the "
        "rationale's VRI-audit, dead-potential and managed-stand adjustments "
        "imply about 226,000 m3/yr, and the AAC is 225,000. The tactical plan "
        "uses 225,000 m3/yr."
    ),
}

THLB_NOTES = {
    "rationale_thlb_ha": 57_908,
    "rationale_cflb_ha": 236_126,
    "instance_thlb_ha": 51_454,
    "instance_aflb_ha": 216_217,
    "note": (
        "The 2011 rationale's land-base section and the official 2009 layer "
        "give 57,908 ha THLB. The instance scales the 2009 layer down to the "
        "2022 Table 14 target, giving 51,454 ha THLB (11.1% lower). The plan "
        "uses the smaller instance THLB. The rationale's base-case narrative "
        "also cites 78,018 ha, which is an intermediate/operable figure, not "
        "the final THLB."
    ),
}


def main() -> None:
    register = {
        "schema": "fresh.tsa27.constraint_register.v1",
        "tsa": "27",
        "tsa_name": "Revelstoke",
        "region": "South",
        "source": "Rationale for Allowable Annual Cut Determination, Revelstoke TSA, July 2011; Revelstoke TSR #4 Data Package, November 2009; BC TSA instance metadata for the 2022 Table 14 target",
        "principle": (
            "The official reconstructed THLB (51,454 ha in the instance; 57,908 "
            "ha in the 2011 rationale) already embeds the land-base netdowns, "
            "including non-TSA ownership, non-forest, caribou reserves, "
            "OGMA/MOGMA, UWR, VQO, wildlife tree retention, grizzly buffers and "
            "the Revelstoke Mountain Resort boundary. Do not reapply them. "
            "Apply only constraints with a local payload and a clear tactical "
            "representation."
        ),
        "thlb": {
            "aflb_ha": 216_217,
            "thlb_ha": 51_454,
            "embedded": THLB_EMBEDDED,
            "notes": THLB_NOTES,
        },
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_live_dead_partition",
            "note": (
                "No live/dead partition. The AAC includes an allowance for "
                "dead potential (3.7-5.1% of green volume in stands older than "
                "60 years), but the compiled-tsr is a live-volume model."
            ),
        },
        "partitions": PARTITIONS,
        "conclusion": (
            "The TSA 27 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the 225,000 m3/yr AAC, the three-mill set, "
            "native TSR ages and utilization, the multi-mill route, and the "
            "10-year FHOPS tactical plan. OGMA/MOGMA, caribou, UWR, VQO, "
            "grizzly, wildlife tree retention, problem forest types, deciduous "
            "leading stands and riparian/trail/cultural values are deferred "
            "because the local payloads are missing. Deciduous volume, VRI "
            "audit, dead potential, managed-stand age/genetic gain, hemlock "
            "harvest decline, climate/cumulative effects and harvest performance "
            "are deferred aspatial constraints; partial harvesting, future "
            "forest health, carbon and community-watershed ECA are not modelled. "
            "The instance THLB is 51,454 ha versus 57,908 ha in the 2011 "
            "rationale, so the plan is conservative on land base."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = ["| Constraint | TSA 27 rule / value | Status | Evidence |", "|---|---|---|---|"]
    for x in APPLIED:
        applied_rows.append(f"| {x['constraint']} | {x['value']} | **{x['status']}** | {x['evidence']} |")
    spatial_rows = ["| Constraint | TSA 27 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_SPATIAL:
        spatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    aspatial_rows = ["| Constraint | TSA 27 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_ASPATIAL:
        aspatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    nm_rows = ["| Constraint | TSA 27 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in NOT_MODELLED:
        nm_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **not modelled** | {x['consequence']} |")
    embedded_rows = ["| Embedded THLB netdown |", "|---|"] + [f"| {x} |" for x in THLB_EMBEDDED]
    p = PARTITIONS
    t = THLB_NOTES
    md = f"""# TSA 27 constraint register — Revelstoke

Source: {register['source']}.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## AAC and partitions

| Item | Value |
|---|---:|
| AAC from 2011-07-28 | **{p['aac_m3_per_year']:,} m³/yr** |
| AAC partitions | **{p['status']}** |
| Base case initial level | {p['base_case_initial_m3_per_year']:,} m³/yr |
| Rationale-adjusted initial | {p['rationale_adjusted_initial_m3_per_year']:,} m³/yr |
| Base case mid-term | {p['base_case_mid_m3_per_year']:,} m³/yr |
| Long-term level | {p['long_term_m3_per_year']:,} m³/yr |

{p['note']}

## THLB reconciliation

| Item | Value |
|---|---:|
| Rationale THLB | {t['rationale_thlb_ha']:,} ha |
| Rationale CFLB | {t['rationale_cflb_ha']:,} ha |
| Instance THLB | {t['instance_thlb_ha']:,} ha |
| Instance AFLB | {t['instance_aflb_ha']:,} ha |

{t['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 27 2011 AAC rationale | {DATA_AVAILABILITY['tsa27_aac_rationale_2011']} |
| TSA 27 2010 data package | {DATA_AVAILABILITY['tsa27_data_package_2010']} |
| TSA 27 2010 analysis report | {DATA_AVAILABILITY['tsa27_analysis_report_2010']} |
| TSA 27 TSR instance | {DATA_AVAILABILITY['tsa27_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| VRI | {DATA_AVAILABILITY['vri']} |
| Deciduous | {DATA_AVAILABILITY['deciduous']} |
| Dead potential | {DATA_AVAILABILITY['dead_potential']} |
| OGMA/MOGMA | {DATA_AVAILABILITY['ogma']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| Ungulate winter range | {DATA_AVAILABILITY['uwr']} |
| Caribou | {DATA_AVAILABILITY['caribou']} |
| Grizzly | {DATA_AVAILABILITY['grizzly']} |
| Wildlife tree retention | {DATA_AVAILABILITY['wtr']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| Watersheds | {DATA_AVAILABILITY['watersheds']} |
| Trails | {DATA_AVAILABILITY['trails']} |
| Cultural heritage | {DATA_AVAILABILITY['cultural_heritage']} |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

{chr(10).join(aspatial_rows)}

## Not modelled

{chr(10).join(nm_rows)}

## Embedded THLB netdowns (do not reapply)

{chr(10).join(embedded_rows)}

The instance THLB is **{register['thlb']['thlb_ha']:,} ha**; AFLB is
**{register['thlb']['aflb_ha']:,} ha**. The 2011 rationale THLB is
**{t['rationale_thlb_ha']:,} ha**; the instance scales the 2009 layer down to the
2022 Table 14 target.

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
