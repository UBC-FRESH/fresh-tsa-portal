#!/usr/bin/env python3
"""Build the TSA 24 (Prince George) constraint register.

Sources: Prince George TSA AAC Rationale, October 2017
(prince_george_tsa_rationale_2017.pdf); Prince George TSA Data Package, 2015
(24tsdp_2015.pdf); BC TSA page for the 2022 partition reduction and 2025 CF K1N
adjustment.
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa24_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA24_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Area-based tenures (CFAs, woodlots, FNWLs, research forests)",
    "Inoperable areas (500,054 ha)",
    "Low-productivity and non-economic stands",
    "Parks and protected areas (334,565 ha; Ancient Forest/Chun T'oh Whudujut adds 4,497 ha THLB)",
    "Problem forest types (western hemlock 32,544 ha excluded; black spruce 8,292 ha included)",
    "Old growth management areas and spatial old-forest retention areas",
    "Stand-level retention (9.5% aspatial reduction)",
    "Ungulate winter ranges (8; about 281,000 ha no-harvest; 100,000 ha conditional)",
    "Wildlife habitat areas (one existing caribou mineral lick WHA)",
    "Fisheries sensitive watersheds (3 established)",
    "Scenic areas and visual quality objectives",
    "Old seral and landscape-level biodiversity targets (LBO)",
    "MPB and spruce beetle dead volume",
]

APPLIED = [
    {
        "constraint": "AAC",
        "value": "AAC 6,917,231 m3/yr from 2025-08-28 after the Community Forest K1N expansion. The 2017 determination set 8,350,000 m3/yr for the first five years and 7,350,000 m3/yr thereafter.",
        "status": "applied",
        "evidence": "tsa24_tactical/summary.json",
    },
    {
        "constraint": "Mill set",
        "value": "BC-SAW-1472 (Fort St. James), BC-SAW-210 (Mackenzie), BC-SAW-1014 (Burns Lake), BC-SAW-389 (Prince George), BC-SAW-1387 (Hixon), BC-SAW-1253 (Quesnel).",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa24_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "20,000-block sample; FHOPS optimal. 69,172,310 m3 over 10 years at 6,917,231 m3/yr.",
        "status": "applied",
        "evidence": "tsa24_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Compiled-tsr curves; native minimum harvestable criteria and utilization; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "20,000 blocks, 3,775 component bridges (722.4 km), 26,077.1 km spurs, 6 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa24_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Supply blocks A and B partition",
        "dpkg_rule": "Maximum 1,500,000 m3/yr attributed to supply blocks A and B.",
        "required_layer": "Supply-block A/B boundary polygon",
        "local_status": "only a PDF map is available; no spatial supply-block membership",
        "status": "deferred",
        "consequence": "The 1.5M m3/yr A/B cap is not enforced.",
    },
    {
        "constraint": "Other supply blocks (C-H) partition",
        "dpkg_rule": "Maximum 6,100,000 m3/yr for supply blocks C-H, reduced to 5,100,000 m3/yr in October 2022; 62,000 m3/yr of that is deciduous-leading.",
        "required_layer": "Supply-block C-H boundaries and deciduous classification",
        "local_status": "no spatial supply-block membership or deciduous attribute",
        "status": "deferred",
        "consequence": "The C-H cap and 62,000 m3/yr deciduous partition are not enforced.",
    },
    {
        "constraint": "Bioenergy partition",
        "dpkg_rule": "Maximum 750,000 m3/yr attributed to bioenergy stands (mature, damaged pine-leading stands with <140 m3/ha net merchantable sawlog volume).",
        "required_layer": "Per-block bioenergy classification",
        "local_status": "no bioenergy attribute in the compiled dataset",
        "status": "deferred",
        "consequence": "The 750,000 m3/yr bioenergy cap is not enforced.",
    },
    {
        "constraint": "UWR-7-026 and proposed UWRs",
        "dpkg_rule": "UWR-7-026 (2016) protects 40,000 ha of northern caribou core and 100,000 ha of conditional moose winter habitat; it was established after the data package and is not in the base case.",
        "required_layer": "UWR-7-026 polygons",
        "local_status": "no local UWR payload",
        "status": "deferred",
        "consequence": "The UWR-7-026 constraint is not applied.",
    },
    {
        "constraint": "Proposed fisheries sensitive watersheds",
        "dpkg_rule": "17 proposed FSWs are near completion; sensitivity analysis shows a 1% mid-term impact. Three established FSWs are modelled.",
        "required_layer": "Proposed FSW polygons",
        "local_status": "no local FSW payload",
        "status": "deferred",
        "consequence": "The 17 proposed FSWs are not applied.",
    },
    {
        "constraint": "Tl'oba grizzly bear WHA",
        "dpkg_rule": "The proposed Tl'oba grizzly WHA is being developed with Tl'azt'en First Nation and is not yet established.",
        "required_layer": "Tl'oba WHA boundary",
        "local_status": "no local boundary",
        "status": "deferred",
        "consequence": "No Tl'oba WHA constraint is applied.",
    },
    {
        "constraint": "OGMA, old forest and seral verification",
        "dpkg_rule": "Spatial OGMAs/old-forest retention are excluded; aspatial LBO old-forest thresholds are modelled. Old interior forest and young patch-size targets are not modelled.",
        "required_layer": "OGMA, old-forest and seral polygons",
        "local_status": "no local payload",
        "status": "deferred",
        "consequence": "Old-forest and seral constraints are not re-verified spatially.",
    },
    {
        "constraint": "VQO verification",
        "dpkg_rule": "Scenic areas and VQOs are modelled as aspatial limits in the base case.",
        "required_layer": "Visual polygon inventory",
        "local_status": "no local VQO payload",
        "status": "deferred",
        "consequence": "No visual quality cap is applied.",
    },
    {
        "constraint": "Caribou and grizzly habitat",
        "dpkg_rule": "Caribou and grizzly analyses were completed; UWRs and WHAs cover part of the habitat, but road density and core security are concerns.",
        "required_layer": "Caribou/grizzly habitat and road-density layers",
        "local_status": "no local wildlife payload",
        "status": "deferred",
        "consequence": "No additional caribou/grizzly constraint is applied.",
    },
    {
        "constraint": "Area-based tenure undercount",
        "dpkg_rule": "New area-based tenures not reflected in the base case remove 72,720 ha (2.3%) from the THLB.",
        "required_layer": "Current area-based tenure boundaries",
        "local_status": "no current tenure layer in the compiled dataset",
        "status": "deferred",
        "consequence": "The plan may harvest in newly issued tenure areas.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Balsam decline",
        "dpkg_rule": "Balsam-leading stands in supply blocks A and B have a 23% mean volume reduction from mortality and heart rot.",
        "status": "deferred",
        "consequence": "The tactical plan uses the compiled curves; the AAC reflects the balsam adjustment.",
    },
    {
        "constraint": "MPB and spruce beetle",
        "dpkg_rule": "MPB salvage and the spruce beetle outbreak drive the short- and mid-term profile; dead pine is no longer economic after five years in the base case.",
        "status": "deferred",
        "consequence": "No dead pine or spruce beetle volume is modelled.",
    },
    {
        "constraint": "Managed-stand yield",
        "dpkg_rule": "YSM data indicate 1980-1986 stands are better modelled with TIPSY; this raises the mid-term 11.5% and could raise the short term 30%.",
        "status": "deferred",
        "consequence": "The AAC reflects the adjustment; the tactical plan uses the compiled curves.",
    },
    {
        "constraint": "Non-recoverable losses",
        "dpkg_rule": "Unsalvaged losses exclude above-normal MPB, spruce beetle and balsam mortality, which are treated separately.",
        "status": "deferred",
        "consequence": "No NRL deduction is applied to the tactical plan.",
    },
    {
        "constraint": "Grade 4 credit",
        "dpkg_rule": "Grade 4 volume can be adjusted in cut control and may allow harvesting above the AAC.",
        "status": "deferred",
        "consequence": "No grade 4 adjustment is applied.",
    },
    {
        "constraint": "Climate and cumulative effects",
        "dpkg_rule": "Climate change and cumulative effects (watershed health, caribou, grizzly) add unquantified risk.",
        "status": "deferred",
        "consequence": "No climate/cumulative-effects adjustment is applied.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Spatial block size, green-up and adjacency",
        "dpkg_rule": "FRPA block-size, green-up and adjacency requirements are in FSPs; salvage/sanitation harvest may be exempt.",
        "status": "not modelled",
        "consequence": "The tactical plan is a volume/route screen, not a spatial schedule.",
    },
    {
        "constraint": "Partial harvesting / alternative silviculture",
        "dpkg_rule": "The base case assumes clearcuts with reserves; partial harvesting is not modelled.",
        "status": "not modelled",
        "consequence": "No partial-cutting system is modelled.",
    },
    {
        "constraint": "Future forest health",
        "dpkg_rule": "Spruce beetle, balsam decline and other future disturbance are not modelled beyond existing dead volume.",
        "status": "not modelled",
        "consequence": "No future forest-health adjustment is applied.",
    },
    {
        "constraint": "Carbon sequestration",
        "dpkg_rule": "A carbon analysis was completed; no adjustment was made to the AAC.",
        "status": "not modelled",
        "consequence": "No carbon objective is included.",
    },
]

DATA_AVAILABILITY = {
    "tsa24_aac_rationale_2017": "present (prince_george_tsa_rationale_2017.pdf and extracted text, October 2017)",
    "tsa24_data_package_2015": "present (24tsdp_2015.pdf and extracted text)",
    "tsa24_2025_cf_adjustment": "documented on the BC TSA page; no separate rationale fetched",
    "tsa24_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "present (official 2017 THLB 100 m grid, 3,070,301 ha)",
    "supply_blocks": "missing (PDF map only)",
    "bioenergy": "missing",
    "vqo": "missing",
    "ogma": "missing (spatial OGMA embedded in THLB)",
    "riparian": "missing (9.5% stand-level retention embedded)",
    "uwh": "missing",
    "wildlife_tree_patches": "missing (9.5% stand-level retention embedded)",
    "fsw": "missing",
    "caribou": "missing",
    "grizzly": "missing",
    "cultural_heritage": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa24.constraint_register.v1",
        "tsa": "24",
        "tsa_name": "Prince George",
        "region": "North",
        "source": "Prince George TSA AAC Rationale, October 2017; Prince George TSA Data Package, 2015; BC TSA page for the 2022 partition reduction and 2025 CF K1N adjustment",
        "principle": (
            "The official reconstructed THLB (3,070,301 ha) already embeds the "
            "land-base netdowns, including inoperable, low-productivity, parks, "
            "problem forest types, OGMA, UWR, WHA, FSW and stand-level retention. "
            "Do not reapply them. Apply only constraints with a local payload and "
            "a clear tactical representation."
        ),
        "thlb": {"aflb_ha": 4_762_224, "thlb_ha": 3_070_301, "embedded": THLB_EMBEDDED},
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_live_dead_partition",
            "note": "No live/dead partition; the AAC has supply-block, bioenergy and deciduous partitions instead.",
        },
        "partitions": {
            "aac_m3_per_year": 6_917_231,
            "aac_2017_first5_m3_per_year": 8_350_000,
            "aac_2017_next5_m3_per_year": 7_350_000,
            "ab_max_m3_per_year": 1_500_000,
            "other_supply_max_m3_per_year": 5_100_000,
            "deciduous_max_m3_per_year": 62_000,
            "bioenergy_max_m3_per_year": 750_000,
            "note": "The 2025 AAC is the 2017 two-tier AAC adjusted for the CF K1N expansion. The A/B, C-H, bioenergy and deciduous partition levels after 2025 are not documented and are deferred.",
        },
        "conclusion": (
            "The TSA 24 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the 6,917,231 m3/yr AAC, the six-mill set, "
            "native TSR ages/utilization, the multi-mill route, and the 10-year "
            "FHOPS tactical plan. The A/B, C-H, bioenergy and deciduous "
            "partitions, UWR-7-026, proposed FSWs, Tl'oba WHA, OGMA/seral, VQO, "
            "caribou/grizzly and area-based tenure undercount are deferred "
            "because the local payloads are missing. Balsam decline, MPB/spruce "
            "beetle, managed-stand yield, NRL, grade 4 and climate/cumulative "
            "effects are deferred aspatial constraints; spatial block patterns, "
            "partial harvesting, future forest health and carbon are not modelled."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = ["| Constraint | TSA 24 rule / value | Status | Evidence |", "|---|---|---|---|"]
    for x in APPLIED:
        applied_rows.append(f"| {x['constraint']} | {x['value']} | **{x['status']}** | {x['evidence']} |")
    spatial_rows = ["| Constraint | TSA 24 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_SPATIAL:
        spatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    aspatial_rows = ["| Constraint | TSA 24 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_ASPATIAL:
        aspatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    nm_rows = ["| Constraint | TSA 24 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in NOT_MODELLED:
        nm_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **not modelled** | {x['consequence']} |")
    embedded_rows = ["| Embedded THLB netdown |", "|---|"] + [f"| {x} |" for x in THLB_EMBEDDED]
    p = register["partitions"]
    md = f"""# TSA 24 constraint register — Prince George

Source: {register['source']}.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## AAC and partitions

| Item | Value |
|---|---:|
| AAC from 2025-08-28 | **{p['aac_m3_per_year']:,} m³/yr** |
| 2017 AAC first five years | {p['aac_2017_first5_m3_per_year']:,} m³/yr |
| 2017 AAC next five years | {p['aac_2017_next5_m3_per_year']:,} m³/yr |
| Supply blocks A/B maximum | {p['ab_max_m3_per_year']:,} m³/yr |
| Other supply blocks maximum | {p['other_supply_max_m3_per_year']:,} m³/yr |
| Deciduous maximum | {p['deciduous_max_m3_per_year']:,} m³/yr |
| Bioenergy maximum | {p['bioenergy_max_m3_per_year']:,} m³/yr |

{p['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 24 2017 AAC rationale | {DATA_AVAILABILITY['tsa24_aac_rationale_2017']} |
| TSA 24 2015 data package | {DATA_AVAILABILITY['tsa24_data_package_2015']} |
| TSA 24 2025 CF adjustment | {DATA_AVAILABILITY['tsa24_2025_cf_adjustment']} |
| TSA 24 TSR instance | {DATA_AVAILABILITY['tsa24_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Supply blocks | {DATA_AVAILABILITY['supply_blocks']} |
| Bioenergy classification | {DATA_AVAILABILITY['bioenergy']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| UWR / WHA | {DATA_AVAILABILITY['uwh']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| Fisheries sensitive watersheds | {DATA_AVAILABILITY['fsw']} |
| Caribou | {DATA_AVAILABILITY['caribou']} |
| Grizzly | {DATA_AVAILABILITY['grizzly']} |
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
