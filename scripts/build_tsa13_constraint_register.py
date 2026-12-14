#!/usr/bin/env python3
"""Build the TSA 13 (Kootenay Lake) constraint register.

Sources: Kootenay Lake TSA AAC Rationale, June 2024 (13ts_ra_2024.pdf);
Kootenay Lake TSA Data Package, November 2020 (13ts_dpkg_2020_November.pdf).
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa13_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA13_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Parks, protected areas and reserves (220,128 ha)",
    "Non-provincial lands and area-based tenures (AFLB 675,024 ha; THLB 168,501 ha)",
    "Non-forest and non-productive forest",
    "Terrain stability and ESA1 (127,902 ha AFLB unstable/potentially unstable/ESA1; 14,877 ha remain in THLB)",
    "Future roads (936 ha) and landings (2.8% THLB; not removed in the base case)",
    "Old growth management areas (264,791 ha gross; 44,147 ha net THLB exclusion)",
    "Riparian buffers (36,407 ha gross; 9,179 ha net THLB exclusion)",
    "Wildlife tree retention (5% of THLB, 9,831 ha, in the base case)",
    "Caribou GAR orders (212,757 ha; THLB excludes the orders, 962 ha allowed until 2028)",
    "Inoperable and low-site stands",
    "Domestic watersheds (48,609 ha; 29% of THLB; forest cover constraint only)",
    "Qat'muk IPCA (proposed; no adjustment in the base case)",
]

APPLIED = [
    {
        "constraint": "AAC",
        "value": "AAC 550,000 m3/yr effective 2024-06-04; 13.4% below the current 634,861 m3/yr. Base case 640,000 m3/yr.",
        "status": "applied",
        "evidence": "tsa13_tactical_partition/out/result.json",
    },
    {
        "constraint": "Old / non-old partition",
        "value": "Maximum 25,300 m3/yr (4.6%) from old forest and maximum 524,700 m3/yr (95.4%) from non-old forest. Enforced with a conservative age >140 proxy for old because NDT is not in the compiled dataset.",
        "status": "applied",
        "evidence": "tsa13_tactical_partition/out/result.json",
    },
    {
        "constraint": "Mill set",
        "value": "BC-SAW-1288 (Wynndel), BC-SAW-940 (Salmo), BC-SAW-904 (Creston), BC-SAW-915 (Slocan).",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa13_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "20,000-block sample; FHOPS optimal. 5,500,000 m3 over 10 years at 550,000 m3/yr.",
        "status": "applied",
        "evidence": "tsa13_tactical_partition/out/result.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Compiled-tsr curves; native minimum harvestable ages and utilization; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "20,000 blocks, 371 component bridges (76.5 km), 3,903.0 km spurs, 4 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa13_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "TAP at-risk old-growth deferral areas",
        "dpkg_rule": "54,892 ha of AFLB (6,404 ha THLB) identified for deferral; licensees agreed not to harvest. Included in the base case; exclusion sensitivity reduces short-term timber supply 5.6% and long-term 3.8%.",
        "required_layer": "TAP deferral polygons",
        "local_status": "no local TSA 13 TAP payload",
        "status": "deferred",
        "consequence": "The plan may harvest in areas under voluntary old-growth deferral.",
    },
    {
        "constraint": "Grizzly bear high-priority habitat and road density",
        "dpkg_rule": "High-priority habitat exclusion reduces THLB 5.7% and mid/long-term timber supply 6%; high+medium/low management reduces it 13.5%; road density in the grizzly WHA is 2.2 km/km2 vs a 0.6 threshold.",
        "required_layer": "Grizzly priority habitat and road-density layer",
        "local_status": "no local grizzly payload",
        "status": "deferred",
        "consequence": "No grizzly habitat or road-density constraint is applied.",
    },
    {
        "constraint": "Caribou draft core and matrix",
        "dpkg_rule": "GAR orders (212,757 ha) are embedded; draft core exclusion plus 12% <40-year matrix constraint reduces short-term timber supply 4.7% and long-term 2.2%.",
        "required_layer": "Draft caribou core/matrix polygons",
        "local_status": "GAR order netdown is embedded; draft core/matrix layers are not local",
        "status": "deferred",
        "consequence": "No draft caribou core/matrix constraint is applied.",
    },
    {
        "constraint": "Community watersheds",
        "dpkg_rule": "54 community watersheds covering 84,063 ha; the base case models the current disturbance limit.",
        "required_layer": "Community watershed polygons and disturbance tracking",
        "local_status": "no local watershed payload",
        "status": "deferred",
        "consequence": "No community-watershed disturbance cap is applied.",
    },
    {
        "constraint": "Domestic watersheds",
        "dpkg_rule": "48,609 ha (29% of THLB); no additional objectives in the base case; 37.7% of the first-decade harvest is projected from domestic watersheds.",
        "required_layer": "Domestic watershed polygons",
        "local_status": "no local domestic-watershed payload",
        "status": "deferred",
        "consequence": "No domestic-watershed harvest cap is applied.",
    },
    {
        "constraint": "Visual quality and ungulate winter range",
        "dpkg_rule": "Scenic resources/VQO and ungulate winter range are accepted factors and modelled in the base case.",
        "required_layer": "VQO and UWR polygons",
        "local_status": "no local TSA 13 payload",
        "status": "deferred",
        "consequence": "No visual or UWR cap is applied.",
    },
    {
        "constraint": "OGMA, riparian and WTR verification",
        "dpkg_rule": "OGMA 44,147 ha net, riparian 9,179 ha net and WTR 5% are embedded in the THLB.",
        "required_layer": "OGMA, riparian and WTP polygons",
        "local_status": "netdown is embedded; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; these constraints are not re-verified spatially.",
    },
    {
        "constraint": "Qat'muk Indigenous Protected and Conserved Area",
        "dpkg_rule": "Proposed IPCA (Jumbo Valley) straddles the Kootenay Lake and Invermere TSAs; no adjustment was made in the 2024 determination.",
        "required_layer": "Qat'muk IPCA boundary",
        "local_status": "no local boundary",
        "status": "deferred",
        "consequence": "No IPCA exclusion is applied.",
    },
    {
        "constraint": "Northern goshawk habitat",
        "dpkg_rule": "Habitat analyses were completed; high-suitability nesting areas decline 74% in the base case, but no legal constraint was applied.",
        "required_layer": "Goshawk nesting habitat model",
        "local_status": "no local habitat layer",
        "status": "deferred",
        "consequence": "No goshawk habitat constraint is applied.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Landings / permanent access structures",
        "dpkg_rule": "The base case did not remove landings; 2.8% of the THLB is estimated as landings, reducing long-term timber supply 0.3%.",
        "status": "deferred",
        "consequence": "No landings reduction is applied to the tactical plan.",
    },
    {
        "constraint": "Wildlife tree retention (8.75% actual vs 5% base case)",
        "dpkg_rule": "RESULTS data show 12.8% retention; the equivalent THLB reduction is 8.75% vs 5% in the base case, reducing timber supply 4.2%.",
        "status": "deferred",
        "consequence": "The tactical plan uses the compiled TSR curves and does not apply the additional 3.75% retention.",
    },
    {
        "constraint": "Terrain stability and steep slopes",
        "dpkg_rule": "12,181 ha (7.2% of THLB) of unstable/potentially unstable terrain on steep slopes; the base case harvest profile requires 50% of first-decade volume from steep slopes vs 26% historic.",
        "status": "deferred",
        "consequence": "The AAC accounts for the 7.2% overestimate; the tactical plan does not constrain steep-slope harvest.",
    },
    {
        "constraint": "Stand Development Monitoring (SDM)",
        "dpkg_rule": "Affected young lodgepole pine in the ICH have 22% less volume on 2,885 ha (1.7% THLB); long-term timber supply overestimated 0.4%.",
        "status": "deferred",
        "consequence": "The tactical plan uses the compiled TSR curves; the AAC accounts for the 0.4% long-term overestimate.",
    },
    {
        "constraint": "Archaeological sites",
        "dpkg_rule": "266 known sites covering 121 ha; 28 ha remain in the THLB and were not excluded in the base case.",
        "status": "deferred",
        "consequence": "No archaeological-site exclusion is applied.",
    },
    {
        "constraint": "Climate change",
        "dpkg_rule": "Projected warming and summer drying imply lower future timber supply; the effect is not quantified in the determination.",
        "status": "deferred",
        "consequence": "No climate-change adjustment is applied to the tactical plan.",
    },
    {
        "constraint": "Managed-stand yield underestimate",
        "dpkg_rule": "YSM plots suggest TIPSY under-estimates managed-stand volume about 60 years out; the effect is not quantified.",
        "status": "deferred",
        "consequence": "No managed-stand yield adjustment is applied.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Partial harvesting / climate adaptation",
        "dpkg_rule": "More than 93% of current silviculture systems are clearcut; partial harvesting is encouraged but not modelled.",
        "status": "not modelled",
        "consequence": "The tactical plan assumes clearcut-with-reserves systems.",
    },
    {
        "constraint": "Carbon sequestration",
        "dpkg_rule": "A carbon analysis was completed; no adjustment was made to the AAC.",
        "status": "not modelled",
        "consequence": "No carbon objective is included in the tactical plan.",
    },
    {
        "constraint": "Recreation and Dewdney heritage trail",
        "dpkg_rule": "Recreation areas are included in the THLB; harvest rates are likely lower than modelled.",
        "status": "not modelled",
        "consequence": "No recreation constraint is applied.",
    },
    {
        "constraint": "Domestic-watershed harvest cap",
        "dpkg_rule": "No additional objectives were modelled for domestic watersheds in the base case.",
        "status": "not modelled",
        "consequence": "No domestic-watershed harvest cap is applied.",
    },
]

DATA_AVAILABILITY = {
    "tsa13_aac_rationale_2024": "present (13ts_ra_2024.pdf and extracted text, June 2024)",
    "tsa13_data_package_2020": "present (13ts_dpkg_2020_November.pdf and extracted text)",
    "tsa13_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "present (official 2024 THLB layer, 168,501 ha)",
    "vqo": "missing",
    "ogma": "missing (embedded in THLB)",
    "riparian": "missing (embedded in THLB)",
    "uwh": "missing",
    "wildlife_tree_patches": "missing (5% base-case reduction embedded)",
    "tap_deferral": "missing",
    "grizzly": "missing",
    "caribou": "missing (GAR orders embedded; draft core/matrix not local)",
    "community_watersheds": "missing",
    "domestic_watersheds": "missing",
    "cultural_heritage": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa13.constraint_register.v1",
        "tsa": "13",
        "tsa_name": "Kootenay Lake",
        "region": "South",
        "source": "Kootenay Lake TSA AAC Rationale, June 2024; Kootenay Lake TSA Data Package, November 2020",
        "principle": (
            "The official reconstructed THLB (168,501 ha) already embeds the "
            "land-base netdowns, including OGMA, caribou GAR orders, riparian, "
            "WTR, terrain-stability and inoperable exclusions. Do not reapply "
            "them. Apply only constraints with a local payload and a clear "
            "tactical representation."
        ),
        "thlb": {"aflb_ha": 675_024, "thlb_ha": 168_501, "embedded": THLB_EMBEDDED},
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_live_dead_partition",
            "note": "No live/dead partition; the AAC has old/non-old forest partitions instead.",
        },
        "partitions": {
            "aac_m3_per_year": 550_000,
            "current_aac_before_determination_m3_per_year": 634_861,
            "base_case_m3_per_year": 640_000,
            "old_max_m3_per_year": 25_300,
            "non_old_max_m3_per_year": 524_700,
            "old_proxy": "age > 140 (conservative; NDT is not in the compiled dataset)",
            "note": "The 2024 determination includes an old-forest maximum of 25,300 m3/yr and a non-old maximum of 524,700 m3/yr.",
        },
        "conclusion": (
            "The TSA 13 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the 550,000 m3/yr AAC, the old/non-old "
            "partition, the four-mill set, native TSR ages/utilization, the "
            "multi-mill route, and the 10-year FHOPS tactical plan. TAP "
            "old-growth deferrals, grizzly habitat/road density, caribou draft "
            "core/matrix, community and domestic watersheds, VQO/UWR, "
            "OGMA/riparian/WTR verification, Qat'muk IPCA and goshawk habitat "
            "are deferred because the local payloads are missing. Landings, "
            "additional WTR, steep slopes, SDM, archaeological sites, climate "
            "change and managed-stand yield are deferred aspatial constraints; "
            "partial harvesting, carbon, recreation and domestic-watershed caps "
            "are not modelled."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = ["| Constraint | TSA 13 rule / value | Status | Evidence |", "|---|---|---|---|"]
    for x in APPLIED:
        applied_rows.append(f"| {x['constraint']} | {x['value']} | **{x['status']}** | {x['evidence']} |")
    spatial_rows = ["| Constraint | TSA 13 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_SPATIAL:
        spatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    aspatial_rows = ["| Constraint | TSA 13 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_ASPATIAL:
        aspatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    nm_rows = ["| Constraint | TSA 13 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in NOT_MODELLED:
        nm_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **not modelled** | {x['consequence']} |")
    embedded_rows = ["| Embedded THLB netdown |", "|---|"] + [f"| {x} |" for x in THLB_EMBEDDED]
    p = register["partitions"]
    md = f"""# TSA 13 constraint register — Kootenay Lake

Source: {register['source']}.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## AAC and partitions

| Item | Value |
|---|---:|
| AAC from 2024-06-04 | **{p['aac_m3_per_year']:,} m³/yr** |
| Current AAC before determination | {p['current_aac_before_determination_m3_per_year']:,} m³/yr |
| Base case | {p['base_case_m3_per_year']:,} m³/yr |
| Old-forest maximum | {p['old_max_m3_per_year']:,} m³/yr |
| Non-old maximum | {p['non_old_max_m3_per_year']:,} m³/yr |
| Old proxy | {p['old_proxy']} |

{p['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 13 2024 AAC rationale | {DATA_AVAILABILITY['tsa13_aac_rationale_2024']} |
| TSA 13 2020 data package | {DATA_AVAILABILITY['tsa13_data_package_2020']} |
| TSA 13 TSR instance | {DATA_AVAILABILITY['tsa13_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| UWR / WHA | {DATA_AVAILABILITY['uwh']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| TAP deferral areas | {DATA_AVAILABILITY['tap_deferral']} |
| Grizzly habitat | {DATA_AVAILABILITY['grizzly']} |
| Caribou | {DATA_AVAILABILITY['caribou']} |
| Community watersheds | {DATA_AVAILABILITY['community_watersheds']} |
| Domestic watersheds | {DATA_AVAILABILITY['domestic_watersheds']} |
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
