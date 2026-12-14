#!/usr/bin/env python3
"""Build the TSA 22 (Okanagan) constraint register.

Source: Okanagan TSA AAC Rationale, January 2022 (22tsra_2022.pdf).
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa22_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA22_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Area-based tenures (community forest agreements, woodlots, First Nations woodland licences)",
    "Parks and Crown reserves (188,759 ha; 12.5% of the CMFLB)",
    "Permanent access structures and roads (1,650 ha overestimate; 0.22%)",
    "Terrain stability and ESA1 (all unstable, 20% of potentially unstable, all ESA1 removed)",
    "Non-merchantable forest types (excluded, except previously harvested stands)",
    "Old growth management areas (spatially established, not legal, excluded)",
    "Wildlife habitat areas (126) and ungulate winter ranges (5), including caribou WHAs 8-226 to 8-230, UWR u-3-005 and 12 grizzly WHAs (4,965 ha)",
    "Very dry sites (Bunchgrass, Interior Douglas-fir and Ponderosa Pine)",
    "Riparian management and wildlife tree retention (13% aspatial reduction; 109,887 ha)",
    "Community watersheds (57; 358,371 ha; 153,252 ha or 20% of THLB)",
    "National park reserve (945 ha THLB; 0.1%)",
    "Research installations",
    "MPB dead pine and grade 4 volume",
]

APPLIED = [
    {
        "constraint": "AAC",
        "value": "AAC 2,462,800 m3/yr effective 2022-01-27; 20% below the current 3,078,405 m3/yr and 7% below the 2006 pre-MPB AAC. No partitions.",
        "status": "applied",
        "evidence": "tsa22_tactical/summary.json",
    },
    {
        "constraint": "Mill set",
        "value": "BC-SAW-74 (Coldstream), BC-SAW-178 (Armstrong), BC-PLY-1434 (Armstrong), BC-PLY-473 (Lumby).",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa22_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "22,989-block pool; FHOPS optimal. 24,628,000 m3 over 10 years at 2,462,800 m3/yr.",
        "status": "applied",
        "evidence": "tsa22_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Compiled-tsr curves; native minimum harvestable criteria and utilization; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "22,989 blocks, 2,486 component bridges (492.2 km), 11,291.8 km spurs, 4 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa22_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Old growth management areas",
        "dpkg_rule": "OGMAs are spatially established but not legal; licensees have not harvested them and they are excluded from the THLB. No additional adjustment was made.",
        "required_layer": "OGMA polygons",
        "local_status": "no local OGMA payload",
        "status": "deferred",
        "consequence": "The plan may harvest in areas proposed for old-growth retention.",
    },
    {
        "constraint": "WHA and UWR verification",
        "dpkg_rule": "126 WHAs and 5 UWRs; Syilx additional WHA/UWR concerns would reduce the THLB 2.91% and 2.81%, respectively.",
        "required_layer": "WHA and UWR polygons",
        "local_status": "no local WHA/UWR payload",
        "status": "deferred",
        "consequence": "The plan does not verify the WHA/UWR netdown or the additional First Nations proposals.",
    },
    {
        "constraint": "Mountain caribou and grizzly habitat",
        "dpkg_rule": "Caribou WHAs 8-226 to 8-230 and UWR u-3-005 are excluded; UWR u-8-004 has 21,366 ha THLB unconstrained; 12 grizzly WHAs (4,965 ha) prohibit harvest. Syilx requested a 2% caribou reduction and 500 m grizzly road buffers.",
        "required_layer": "Caribou/grizzly habitat and road-density layers",
        "local_status": "no local wildlife payload",
        "status": "deferred",
        "consequence": "No additional caribou or grizzly constraint is applied.",
    },
    {
        "constraint": "Community watersheds",
        "dpkg_rule": "57 community watersheds (358,371 ha; 153,252 ha THLB). The base case modelled 30% <6 m; the regional hydrologist's recovery curves reduce the AAC about 2%.",
        "required_layer": "Community watershed polygons and ECA layer",
        "local_status": "no local watershed payload",
        "status": "deferred",
        "consequence": "No watershed ECA cap is applied to the tactical plan; the AAC already reflects the 2% reduction.",
    },
    {
        "constraint": "Peachland community watershed",
        "dpkg_rule": "12,470 ha watershed with 6,769 ha THLB (0.9%); joint planning with Syilx is underway.",
        "required_layer": "Peachland watershed polygon",
        "local_status": "no local boundary",
        "status": "deferred",
        "consequence": "No Peachland-specific harvest constraint is applied.",
    },
    {
        "constraint": "Birch Creek Syilx forestry practices",
        "dpkg_rule": "Modelling Syilx standards in Birch Creek reduces timber supply about 0.46%.",
        "required_layer": "Birch Creek boundary and Syilx prescription",
        "local_status": "no local boundary/prescription",
        "status": "deferred",
        "consequence": "No Birch Creek alternative-silviculture constraint is applied; the AAC already reflects the 0.46% reduction.",
    },
    {
        "constraint": "Cultural heritage resources",
        "dpkg_rule": "Additional cultural heritage sites may reduce timber supply by more than 2.27%.",
        "required_layer": "Cultural heritage polygons",
        "local_status": "no local cultural heritage payload",
        "status": "deferred",
        "consequence": "No additional cultural-heritage exclusion is applied; the AAC already reflects the 2.27% reduction.",
    },
    {
        "constraint": "Williamson's sapsucker habitat",
        "dpkg_rule": "Provincial best management practices reduce the base case about 0.03%.",
        "required_layer": "Sapsucker habitat polygons",
        "local_status": "no local habitat payload",
        "status": "deferred",
        "consequence": "No sapsucker constraint is applied.",
    },
    {
        "constraint": "National park reserve",
        "dpkg_rule": "Proposed South Okanagan-Similkameen NPR: 27,322 ha draft area, 945 ha THLB (0.1%). Licensees are directed not to apply for cutting permits.",
        "required_layer": "NPR boundary",
        "local_status": "no local boundary",
        "status": "deferred",
        "consequence": "No NPR exclusion is applied; the AAC already reflects the 0.1% reduction.",
    },
    {
        "constraint": "Very dry sites and dry-belt management",
        "dpkg_rule": "Very dry Bunchgrass/IDF/PP sites are excluded from the THLB, but some harvesting occurs for wildfire risk; the Interior Douglas-fir strategy is in development.",
        "required_layer": "Per-block BEC/very-dry and dry-belt attributes",
        "local_status": "no per-block very-dry attribute in the compiled dataset",
        "status": "deferred",
        "consequence": "The plan does not enforce the very-dry/dry-belt harvest profile.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Non-recoverable losses (NRL)",
        "dpkg_rule": "The published base case had an NRL error; the corrected base case is 28,663 m3/yr lower (2.62M first decade, 2.43M second, 2.26M remainder).",
        "status": "deferred",
        "consequence": "The AAC already reflects the corrected NRL; the tactical plan uses the compiled curves.",
    },
    {
        "constraint": "Permanent access structures",
        "dpkg_rule": "Class 2 roads misclassified as class 3 overestimated the THLB by 1,650 ha (0.22%).",
        "status": "deferred",
        "consequence": "The AAC already reflects the 0.22% reduction.",
    },
    {
        "constraint": "Armillaria root rot",
        "dpkg_rule": "Managed-stand OAFs did not account for armillaria; accounting for it reduces timber supply about 0.74%.",
        "status": "deferred",
        "consequence": "The AAC already reflects the 0.74% reduction.",
    },
    {
        "constraint": "Research areas",
        "dpkg_rule": "Harvesting is unlikely in research areas in the short term; this overestimates supply about 0.1%.",
        "status": "deferred",
        "consequence": "The AAC already reflects the 0.1% reduction.",
    },
    {
        "constraint": "Waste reporting / grade 4",
        "dpkg_rule": "Some volume reported as waste should be charged to the AAC; grade 4 credit can allow harvesting above the AAC. No adjustment was made.",
        "status": "deferred",
        "consequence": "No waste/grade 4 adjustment is applied.",
    },
    {
        "constraint": "Cedar utilization",
        "dpkg_rule": "The appraisal manual uses a 15 cm minimum top diameter for cedar, but the analysis used 10 cm.",
        "status": "deferred",
        "consequence": "No cedar utilization adjustment is applied.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Climate change",
        "dpkg_rule": "Projected warming and drying are expected to affect growth, fire and water; no adjustment was made.",
        "status": "not modelled",
        "consequence": "No climate adjustment is applied.",
    },
    {
        "constraint": "Partial harvesting / Syilx forestry standards",
        "dpkg_rule": "The base case is clearcut with reserves; Syilx alternative practices are only reflected through the Birch Creek reduction.",
        "status": "not modelled",
        "consequence": "No broad partial-cutting or Syilx-standard scenario is modelled.",
    },
    {
        "constraint": "Range and forage practices",
        "dpkg_rule": "Strip harvesting and grass seeding are used to meet forage objectives; no timber supply adjustment was made.",
        "status": "not modelled",
        "consequence": "No range/forage constraint is applied.",
    },
    {
        "constraint": "Carbon sequestration",
        "dpkg_rule": "A carbon analysis was completed; no adjustment was made to the AAC.",
        "status": "not modelled",
        "consequence": "No carbon objective is included.",
    },
]

DATA_AVAILABILITY = {
    "tsa22_aac_rationale_2022": "present (22tsra_2022.pdf and extracted text, January 2022)",
    "tsa22_data_package_2017": "present (22ts_dp_2017_Dec_22.pdf and extracted text)",
    "tsa22_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "present (official 2023 THLB layer, 760,781 ha)",
    "vqo": "missing",
    "ogma": "missing",
    "riparian": "missing (13% aspatial reduction embedded)",
    "uwh": "missing",
    "wildlife_tree_patches": "missing (13% aspatial reduction embedded)",
    "community_watersheds": "missing",
    "caribou": "missing",
    "grizzly": "missing",
    "cultural_heritage": "missing",
    "national_park": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa22.constraint_register.v1",
        "tsa": "22",
        "tsa_name": "Okanagan",
        "region": "South",
        "source": "Okanagan TSA AAC Rationale, January 2022; Okanagan TSA Data Package, December 2017",
        "principle": (
            "The official reconstructed THLB (760,781 ha) already embeds the "
            "land-base netdowns, including parks, terrain stability, OGMA, WHA/UWR, "
            "very dry sites, riparian/WTR, community watersheds and the national "
            "park reserve. Do not reapply them. Apply only constraints with a local "
            "payload and a clear tactical representation."
        ),
        "thlb": {"aflb_ha": 1_505_437, "thlb_ha": 760_781, "embedded": THLB_EMBEDDED},
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_live_dead_partition",
            "note": "No live/dead partition; MPB dead pine and grade 4 are separate operational matters.",
        },
        "partitions": {
            "aac_m3_per_year": 2_462_800,
            "current_aac_before_determination_m3_per_year": 3_078_405,
            "pre_mpb_2006_aac_m3_per_year": 2_650_000,
            "note": "No partitions in the 2022 determination. The AAC is 20% below the current AAC and 7% below the 2006 pre-MPB AAC.",
        },
        "conclusion": (
            "The TSA 22 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the 2,462,800 m3/yr AAC, the four-mill set, "
            "native TSR ages/utilization, the multi-mill route, and the 10-year "
            "FHOPS tactical plan. OGMA, WHA/UWR, caribou/grizzly, community "
            "watersheds, Peachland, Birch Creek, cultural heritage, sapsucker, the "
            "national park reserve and very dry sites are deferred because the "
            "local payloads are missing. NRL, roads, root rot, research areas, "
            "waste/grade 4 and cedar utilization are deferred aspatial "
            "constraints; climate, partial harvesting, range practices and carbon "
            "are not modelled."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = ["| Constraint | TSA 22 rule / value | Status | Evidence |", "|---|---|---|---|"]
    for x in APPLIED:
        applied_rows.append(f"| {x['constraint']} | {x['value']} | **{x['status']}** | {x['evidence']} |")
    spatial_rows = ["| Constraint | TSA 22 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_SPATIAL:
        spatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    aspatial_rows = ["| Constraint | TSA 22 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_ASPATIAL:
        aspatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    nm_rows = ["| Constraint | TSA 22 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in NOT_MODELLED:
        nm_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **not modelled** | {x['consequence']} |")
    embedded_rows = ["| Embedded THLB netdown |", "|---|"] + [f"| {x} |" for x in THLB_EMBEDDED]
    p = register["partitions"]
    md = f"""# TSA 22 constraint register — Okanagan

Source: {register['source']}.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## AAC

| Item | Value |
|---|---:|
| AAC from 2022-01-27 | **{p['aac_m3_per_year']:,} m³/yr** |
| Current AAC before determination | {p['current_aac_before_determination_m3_per_year']:,} m³/yr |
| 2006 pre-MPB AAC | {p['pre_mpb_2006_aac_m3_per_year']:,} m³/yr |
| Partitions | None |

{p['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 22 2022 AAC rationale | {DATA_AVAILABILITY['tsa22_aac_rationale_2022']} |
| TSA 22 2017 data package | {DATA_AVAILABILITY['tsa22_data_package_2017']} |
| TSA 22 TSR instance | {DATA_AVAILABILITY['tsa22_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| UWR / WHA | {DATA_AVAILABILITY['uwh']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| Community watersheds | {DATA_AVAILABILITY['community_watersheds']} |
| Caribou | {DATA_AVAILABILITY['caribou']} |
| Grizzly | {DATA_AVAILABILITY['grizzly']} |
| Cultural heritage | {DATA_AVAILABILITY['cultural_heritage']} |
| National park reserve | {DATA_AVAILABILITY['national_park']} |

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
