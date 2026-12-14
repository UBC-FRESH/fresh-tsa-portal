#!/usr/bin/env python3
"""Build the TSA 25 (Haida Gwaii) constraint register.

Sources: Haida Gwaii AAC Rationale, October 2020 (HG_MU_ra_2020.pdf); Haida
Gwaii TSR Data Package, November 2011; BC TSA page for the 2021 FNWL N1G
adjustment.
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa25_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA25_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Area-based tenures (woodlot Schedule B included; private woodlot land and FNWL N1G excluded)",
    "Municipal lands (about 1,055 ha THLB; 1,600 m3/yr adjustment)",
    "Economic operability and high-cost access (about 4% of THLB)",
    "Geographically isolated areas and roads (7,488 km / 9,100 ha removed)",
    "Karst (Sadler formation 7,179 ha gross / 2,574 ha net)",
    "Visual quality objectives (GAR Order, 2005)",
    "Mosquito Lake and Slatechuck Creek watersheds (retained in THLB in the base case)",
    "Stand-level retention (7% in younger forest; 42,289 ha; old forest via LUOO)",
    "Old growth management areas and old-forest retention (LUOO)",
    "Cedar stewardship and monumental cedar (LUOO; 100 cm DBH protection)",
    "Wildlife habitat (23 goshawk reserves 3,286 ha; saw-whet owl 730 ha; heron; UWR/WHA)",
    "Cultural heritage and Haida Traditional Heritage Features",
    "Non-forest and non-productive forest",
]

APPLIED = [
    {
        "constraint": "AAC",
        "value": "AAC 272,061 m3/yr from 2021-09-28 after FNWL N1G. The October 2020 AAC was 398,000 m3/yr, with red/yellow cedar capped at 145,000 m3/yr.",
        "status": "applied",
        "evidence": "tsa25_tactical/summary.json",
    },
    {
        "constraint": "Mill set",
        "value": "BC-SAW-5 (Port Clements) and BC-SAW-1316 (Port Clements).",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa25_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "20,000-block sample; FHOPS optimal. 2,720,610 m3 over 10 years at 272,061 m3/yr.",
        "status": "applied",
        "evidence": "tsa25_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Compiled-btc curves; native minimum harvestable criteria and utilization; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-btc/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "20,000 blocks, 325 component bridges (61.8 km), 16,697.7 km spurs, 2 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa25_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Red/yellow cedar partition",
        "dpkg_rule": "The 2020 AAC caps red- and yellow-cedar at 145,000 m3/yr in TSA 25; the post-2021 FNWL level is undocumented.",
        "required_layer": "Per-block cedar volume and species profile",
        "local_status": "the compiled-btc species data severely undercounts cedar (36,685 m3/yr in the plan vs 226,530 m3/yr historical average)",
        "status": "deferred",
        "consequence": "The 145,000 m3/yr cedar cap is not enforced; the plan is not cedar-representative.",
    },
    {
        "constraint": "Mosquito Lake and Slatechuck Creek",
        "dpkg_rule": "Removing Mosquito Lake would reduce supply 2.3%; removing Slatechuck would reduce it 0.6%. Both were retained in the base case pending a land-use decision.",
        "required_layer": "Watershed boundary polygons",
        "local_status": "no local boundary",
        "status": "deferred",
        "consequence": "The plan may harvest in the Mosquito Lake/Slatechuck watersheds.",
    },
    {
        "constraint": "Karst verification",
        "dpkg_rule": "100% of the Sadler formation was excluded (2,574 ha net) although only about 50% may be karst.",
        "required_layer": "Karst feature polygons",
        "local_status": "no local karst payload",
        "status": "deferred",
        "consequence": "The karst netdown is not re-verified.",
    },
    {
        "constraint": "Visual quality objectives",
        "dpkg_rule": "VQOs were legally established in 2005 under a GAR order and modelled in the base case.",
        "required_layer": "Visual polygon inventory",
        "local_status": "no local VQO payload",
        "status": "deferred",
        "consequence": "No visual quality cap is applied.",
    },
    {
        "constraint": "OGMA and old-forest retention",
        "dpkg_rule": "LUOO old-forest retention and OGMA requirements are modelled; the spatial and aspatial targets are not local.",
        "required_layer": "OGMA and old-forest polygons",
        "local_status": "no local payload",
        "status": "deferred",
        "consequence": "Old-forest constraints are not re-verified spatially.",
    },
    {
        "constraint": "Stand-level retention",
        "dpkg_rule": "7% retention in younger forest (42,289 ha); no retention reduction in old forest because LUOO retention already exceeds the FPPR minimum.",
        "required_layer": "WTP polygons",
        "local_status": "no local WTP payload",
        "status": "deferred",
        "consequence": "Stand-level retention is not re-verified spatially.",
    },
    {
        "constraint": "Wildlife habitat and goshawk reserves",
        "dpkg_rule": "23 goshawk reserves (3,286 ha), 730 ha saw-whet owl, heron reserves and UWR/WHA are modelled; additional goshawk nests and foraging habitat are uncertain.",
        "required_layer": "Wildlife habitat polygons",
        "local_status": "no local wildlife payload",
        "status": "deferred",
        "consequence": "Wildlife constraints are not re-verified spatially.",
    },
    {
        "constraint": "Cultural heritage and monumental cedar",
        "dpkg_rule": "LUOO protects monumental cedar >100 cm DBH and Haida Traditional Heritage Features; CFIv.5 standards have implementation uncertainty.",
        "required_layer": "Cultural feature and monumental cedar polygons",
        "local_status": "no local cultural payload",
        "status": "deferred",
        "consequence": "No cultural/monumental cedar constraint is applied.",
    },
    {
        "constraint": "Geographically isolated areas",
        "dpkg_rule": "Isolated operating areas such as Sewell Inlet are included in the THLB but may be inaccessible; continued access is uncertain.",
        "required_layer": "Isolated-area boundary polygons",
        "local_status": "no local boundary",
        "status": "deferred",
        "consequence": "The plan may select blocks in isolated areas.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Woodlot Schedule B contribution",
        "dpkg_rule": "Schedule B woodlot lands contributed about 6,000 m3/yr to the base case but are excluded from the TSA AAC.",
        "status": "deferred",
        "consequence": "The AAC already removes the 6,000 m3/yr; the tactical plan uses the compiled curves.",
    },
    {
        "constraint": "Municipal lands",
        "dpkg_rule": "Municipal forest lands contribute 1,600-3,500 m3/yr; 1,600 m3/yr was added to the AAC.",
        "status": "deferred",
        "consequence": "The plan may include municipal forest land.",
    },
    {
        "constraint": "Economic operability",
        "dpkg_rule": "Low log prices reduce the economically available land base by 3.4%; high prices add little.",
        "status": "deferred",
        "consequence": "No price/operability adjustment is applied.",
    },
    {
        "constraint": "Genetic gains and managed-stand yields",
        "dpkg_rule": "Genetic gain and managed-stand yield estimates have uncertainty; the effect is not quantified.",
        "status": "deferred",
        "consequence": "The AAC and compiled curves already reflect the assumptions.",
    },
    {
        "constraint": "Residual waste and grade 4",
        "dpkg_rule": "Residual waste and grade 4 credit can affect cut control and effective harvest.",
        "status": "deferred",
        "consequence": "No waste/grade 4 adjustment is applied.",
    },
    {
        "constraint": "Unused volume (undercut)",
        "dpkg_rule": "70,000 m3 of unused BCTS volume is to be disposed at 7,000 m3/yr for the first decade.",
        "status": "deferred",
        "consequence": "The tactical plan does not model the undercut disposition.",
    },
    {
        "constraint": "Climate and carbon",
        "dpkg_rule": "Forest carbon is projected to decline 5-9% in the THLB over 100 years; climate effects are not quantified.",
        "status": "deferred",
        "consequence": "No climate/carbon adjustment is applied.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Partial harvesting / alternative silviculture",
        "dpkg_rule": "The base case assumes clearcuts with reserves; partial harvesting is not modelled.",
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
        "dpkg_rule": "Community watershed constraints are managed through LUOO/FSP requirements; no separate ECA model is applied.",
        "status": "not modelled",
        "consequence": "No community-watershed ECA cap is applied.",
    },
]

DATA_AVAILABILITY = {
    "tsa25_aac_rationale_2020": "present (HG_MU_ra_2020.pdf and extracted text, October 2020)",
    "tsa25_data_package_2011": "present (Haida_Gwaii_TSR_data_package_nov_2011.pdf and extracted text)",
    "tsa25_2021_fnwl_adjustment": "documented on the BC TSA page; no separate rationale fetched",
    "tsa25_tsr_instance": "present (compiled-btc, base_case_btc)",
    "spatial_thlb": "partial: official 1-ha THLB grid (231,751 ha / 88,099 ha THLB); VRI coverage sparse (1,426 stands / 13,937 ha)",
    "cedar": "present but severely undercounted (36,685 m3/yr plan vs 226,530 m3/yr historical average)",
    "vqo": "missing",
    "ogma": "missing",
    "riparian": "missing (7% stand-level retention embedded)",
    "uwh": "missing",
    "wildlife_tree_patches": "missing",
    "karst": "missing",
    "watersheds": "missing",
    "cultural_heritage": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa25.constraint_register.v1",
        "tsa": "25",
        "tsa_name": "Haida Gwaii",
        "region": "Coast",
        "source": "Haida Gwaii AAC Rationale, October 2020; Haida Gwaii TSR Data Package, November 2011; BC TSA page for the 2021 FNWL N1G adjustment",
        "principle": (
            "The official reconstructed THLB (91,091 ha) already embeds the "
            "land-base netdowns, including area-based tenures, municipal lands, "
            "economic operability, isolated areas, karst, VQO, stand-level "
            "retention, OGMA, cedar, wildlife and cultural exclusions. Do not "
            "reapply them. Apply only constraints with a local payload and a "
            "clear tactical representation."
        ),
        "thlb": {"aflb_ha": 286_964, "thlb_ha": 91_091, "embedded": THLB_EMBEDDED},
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_live_dead_partition",
            "note": "No live/dead partition; the AAC has a red/yellow cedar cap instead.",
        },
        "partitions": {
            "aac_m3_per_year": 272_061,
            "aac_2020_m3_per_year": 398_000,
            "cedar_max_2020_m3_per_year": 145_000,
            "historical_cedar_harvest_m3_per_year": 226_530,
            "plan_cedar_m3_per_year": 36_685,
            "note": "The 2021 FNWL N1G adjustment reduced the AAC to 272,061; the post-adjustment cedar cap is undocumented. The 2020 cap was 145,000 m3/yr.",
        },
        "conclusion": (
            "The TSA 25 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the 272,061 m3/yr AAC, the two-mill set, "
            "native TSR ages/utilization, the multi-mill route, and the 10-year "
            "FHOPS tactical plan. The cedar cap, Mosquito Lake/Slatechuck, karst, "
            "VQO, OGMA/old forest, stand-level retention, wildlife, cultural/"
            "monumental cedar and isolated areas are deferred because the local "
            "payloads are missing. Woodlots, municipal lands, economic "
            "operability, genetic gain, waste/grade 4, undercut and climate are "
            "deferred aspatial constraints; partial harvesting, future forest "
            "health, carbon and community-watershed ECA are not modelled. The "
            "compiled species data severely undercounts cedar, so the plan is not "
            "cedar-representative."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = ["| Constraint | TSA 25 rule / value | Status | Evidence |", "|---|---|---|---|"]
    for x in APPLIED:
        applied_rows.append(f"| {x['constraint']} | {x['value']} | **{x['status']}** | {x['evidence']} |")
    spatial_rows = ["| Constraint | TSA 25 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_SPATIAL:
        spatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    aspatial_rows = ["| Constraint | TSA 25 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_ASPATIAL:
        aspatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    nm_rows = ["| Constraint | TSA 25 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in NOT_MODELLED:
        nm_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **not modelled** | {x['consequence']} |")
    embedded_rows = ["| Embedded THLB netdown |", "|---|"] + [f"| {x} |" for x in THLB_EMBEDDED]
    p = register["partitions"]
    md = f"""# TSA 25 constraint register — Haida Gwaii

Source: {register['source']}.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## AAC and cedar cap

| Item | Value |
|---|---:|
| AAC from 2021-09-28 | **{p['aac_m3_per_year']:,} m³/yr** |
| 2020 AAC | {p['aac_2020_m3_per_year']:,} m³/yr |
| 2020 red/yellow cedar cap | {p['cedar_max_2020_m3_per_year']:,} m³/yr |
| Historical cedar harvest (2013-2019) | {p['historical_cedar_harvest_m3_per_year']:,} m³/yr |
| Plan cedar-leading harvest | {p['plan_cedar_m3_per_year']:,} m³/yr |

{p['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 25 2020 AAC rationale | {DATA_AVAILABILITY['tsa25_aac_rationale_2020']} |
| TSA 25 2011 data package | {DATA_AVAILABILITY['tsa25_data_package_2011']} |
| TSA 25 2021 FNWL adjustment | {DATA_AVAILABILITY['tsa25_2021_fnwl_adjustment']} |
| TSA 25 TSR instance | {DATA_AVAILABILITY['tsa25_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Cedar | {DATA_AVAILABILITY['cedar']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| UWR / WHA | {DATA_AVAILABILITY['uwh']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| Karst | {DATA_AVAILABILITY['karst']} |
| Watersheds | {DATA_AVAILABILITY['watersheds']} |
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
