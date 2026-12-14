#!/usr/bin/env python3
"""Build the TSA 15 (Lillooet) constraint register.

Sources: Lillooet TSA AAC Rationale, October 2023 (15ts_ra_2023.pdf);
Lillooet TSA Data Package, January 2021 (15ts_dpkg_Jan2021.pdf).
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa15_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA15_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Non-provincial lands (private, Indian reserves, federal, municipal)",
    "Area-based tenures (CFAs, woodlots, FNWLs)",
    "Roads, trails and landings (gross area; net THLB effect reported as an overestimate of 3,798 ha gross / 1,205 ha THLB)",
    "Archaeological sites (724 ha gross; 265 ha THLB)",
    "Old growth management areas (74,854 ha gross; 49,568 ha net THLB)",
    "Wildlife habitat areas (13,590 ha net THLB; additional 1% reduction)",
    "Riparian management areas (54,278 ha gross; 17,092 ha net THLB)",
    "Low-productivity sites (767,932 ha gross; 96,758 ha net THLB)",
    "Wildlife tree retention (7% of THLB; 12,341 ha)",
    "Ungulate winter range snow-interception cover (mule deer, bighorn sheep, elk)",
    "Very dry IDF/PP sites (about 14% of THLB; partial cutting encouraged)",
    "Wildfire-affected stands (2021-2023; 11,792 ha THLB, about 6.2% of THLB volume)",
]

APPLIED = [
    {
        "constraint": "AAC",
        "value": "AAC 375,000 m3/yr effective 2023-10-12; current AAC 570,000 m3/yr. The AAC has a live maximum of 300,000 m3/yr and a 75,000 m3/yr dead component.",
        "status": "applied",
        "evidence": "tsa15_tactical/summary.json",
    },
    {
        "constraint": "Live partition",
        "value": "Maximum 300,000 m3/yr attributable to live trees; the live plan uses exactly 300,000 m3/yr.",
        "status": "applied",
        "evidence": "tsa15_tactical/summary.json",
    },
    {
        "constraint": "Mill set",
        "value": "BC-PLY-168 (Lillooet), BC-PLY-813 (Savona), BC-SAW-535 (Merritt).",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa15_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year live tactical plan",
        "value": "27,370-block pool; FHOPS optimal. 3,000,000 m3 live over 10 years at 300,000 m3/yr.",
        "status": "applied",
        "evidence": "tsa15_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Compiled-tsr curves; native minimum harvestable criteria and utilization; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "27,370 blocks, 150 component bridges (36.8 km), 28,808.5 km spurs, 3 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa15_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Live-slope partition",
        "dpkg_rule": "Of the 300,000 m3/yr live volume, no more than 180,000 m3/yr may come from slopes less than 40%; at least 120,000 m3/yr must come from slopes of 40% or more.",
        "required_layer": "Per-block slope class",
        "local_status": "no slope class in the compiled dataset or model universe",
        "status": "deferred",
        "consequence": "The plan does not enforce the 180,000 m3/yr live-slope<40% maximum or the 120,000 m3/yr steep-slope minimum.",
    },
    {
        "constraint": "Dead-volume partition",
        "dpkg_rule": "75,000 m3/yr of the AAC is the dead component added to encourage salvage; the live plan is capped at 300,000 m3/yr.",
        "required_layer": "Per-block dead volume and MPB/fire shelf life",
        "local_status": "the compiled dataset has live volume only",
        "status": "deferred",
        "consequence": "The tactical plan covers only the 300,000 m3/yr live partition; the 75,000 m3/yr dead component is not modelled.",
    },
    {
        "constraint": "TAP old-growth deferral areas",
        "dpkg_rule": "72,000 ha identified for deferral; the 2023 determination made no adjustment because the areas may become OGMAs and overlap is unclear.",
        "required_layer": "TAP deferral polygons",
        "local_status": "no local TAP payload",
        "status": "deferred",
        "consequence": "The plan may harvest in areas identified for old-growth deferral.",
    },
    {
        "constraint": "OGMA and WHA verification",
        "dpkg_rule": "OGMA 49,568 ha net and WHA 13,590 ha net are embedded; an additional 1% WHA reduction was recommended.",
        "required_layer": "OGMA and WHA polygons",
        "local_status": "netdown is embedded; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; OGMA/WHA are not re-verified spatially.",
    },
    {
        "constraint": "Grizzly bear GAR order",
        "dpkg_rule": "The 2021 Specified Area GAR order for grizzly bear reduces long-term timber supply by about 3.5%; no adjustment was made in the determination.",
        "required_layer": "Grizzly GAR order polygons",
        "local_status": "no local grizzly payload",
        "status": "deferred",
        "consequence": "No grizzly habitat constraint is applied.",
    },
    {
        "constraint": "Ungulate winter range and community watersheds",
        "dpkg_rule": "UWR snow-interception cover for mule deer, bighorn sheep and elk; 24 community watersheds (40,974 ha) with a maximum 30% below 15 m; draft mule deer GAR and 94 ha moose wetland buffer recommended.",
        "required_layer": "UWR and community watershed polygons",
        "local_status": "no local UWR/watershed payload",
        "status": "deferred",
        "consequence": "No UWR or community-watershed cover constraint is applied.",
    },
    {
        "constraint": "Riparian and stand-level retention verification",
        "dpkg_rule": "Riparian 17,092 ha net and WTR 7% (12,341 ha) are embedded; the WTR overlap correction would add 4,137 ha / 2.54%.",
        "required_layer": "Riparian and WTP polygons",
        "local_status": "netdown is embedded; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; riparian/WTR are not re-verified spatially.",
    },
    {
        "constraint": "Very dry sites / low-volume stands",
        "dpkg_rule": "About 14% of the THLB is dry-belt IDF/PP; partial cutting is recommended. Low-volume stands (150-220 m3/ha) are projected to supply 49-85% of the short-term harvest versus 25% historically.",
        "required_layer": "Dry-belt and per-block volume-per-hectare attributes",
        "local_status": "no dry-belt or volume-per-hectare attribute in the compiled dataset",
        "status": "deferred",
        "consequence": "The plan does not enforce partial cutting on dry sites or the low-volume harvest profile.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Dead potential volume",
        "dpkg_rule": "Dead potential is up to 9.3% of live volume for stands older than 60 years; the base case does not include it and no adjustment was made.",
        "status": "deferred",
        "consequence": "The live tactical plan does not add dead potential.",
    },
    {
        "constraint": "Cultural heritage resources",
        "dpkg_rule": "Excluding culturally significant sites not yet protected would reduce timber supply by about 7%.",
        "status": "deferred",
        "consequence": "No cultural-heritage exclusion is applied.",
    },
    {
        "constraint": "Net quantified adjustment",
        "dpkg_rule": "Roads +0.7%, stand-level retention +2.5%, new inventory +2.1%, cultural heritage -7%; net about -1.7%. The live AAC is 3.6% below the base case.",
        "status": "deferred",
        "consequence": "The AAC already reflects the net adjustment; the tactical plan uses the compiled curves.",
    },
    {
        "constraint": "Wildfire and forest health",
        "dpkg_rule": "2021-2023 fires affected 11,792 ha THLB (6.2% of volume); MPB, spruce beetle and WBB remain active. No adjustment was made.",
        "status": "deferred",
        "consequence": "No fire/forest-health volume adjustment is applied.",
    },
    {
        "constraint": "Wildland urban interface",
        "dpkg_rule": "10,923 ha of THLB is within the 2.75 km WUI; fuel treatments are managed operationally.",
        "status": "deferred",
        "consequence": "No WUI treatment constraint is applied.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Low-volume stand partition",
        "dpkg_rule": "A low-volume partition was considered but not implemented; the AAC depends on shifting harvest to low-volume stands.",
        "status": "not modelled",
        "consequence": "No low-volume partition is enforced.",
    },
    {
        "constraint": "Partial cutting on very dry sites",
        "dpkg_rule": "Partial cutting with assisted reforestation is recommended in IDF/PP dry-belt stands; the base case is clearcut with reserves.",
        "status": "not modelled",
        "consequence": "No partial-cutting system is modelled.",
    },
    {
        "constraint": "Climate change",
        "dpkg_rule": "Climate change is expected to increase mortality and disturbance; the effect is not quantified.",
        "status": "not modelled",
        "consequence": "No climate adjustment is applied.",
    },
    {
        "constraint": "WUI fuel treatments",
        "dpkg_rule": "Community wildfire interface projects are managed by the district manager; no timber supply adjustment was made.",
        "status": "not modelled",
        "consequence": "No WUI fuel-treatment constraint is applied.",
    },
]

DATA_AVAILABILITY = {
    "tsa15_aac_rationale_2023": "present (15ts_ra_2023.pdf and extracted text, October 2023)",
    "tsa15_data_package_2021": "present (15ts_dpkg_Jan2021.pdf and extracted text)",
    "tsa15_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "present (official 2023 THLB layer, 163,040 ha)",
    "dead_volume": "missing (compiled dataset has live volume only)",
    "slope_class": "missing",
    "vqo": "missing",
    "ogma": "missing (embedded in THLB)",
    "riparian": "missing (embedded in THLB)",
    "uwh": "missing",
    "wildlife_tree_patches": "missing (7% reduction embedded)",
    "tap_deferral": "missing",
    "grizzly": "missing",
    "community_watersheds": "missing",
    "cultural_heritage": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa15.constraint_register.v1",
        "tsa": "15",
        "tsa_name": "Lillooet",
        "region": "South",
        "source": "Lillooet TSA AAC Rationale, October 2023; Lillooet TSA Data Package, January 2021",
        "principle": (
            "The official reconstructed THLB (163,040 ha) already embeds the "
            "land-base netdowns, including OGMA, WHA, riparian, low-productivity, "
            "WTR and archaeological exclusions. Do not reapply them. Apply only "
            "constraints with a local payload and a clear tactical representation."
        ),
        "thlb": {"aflb_ha": 513_859, "thlb_ha": 163_040, "embedded": THLB_EMBEDDED},
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "dead_component_deferred",
            "note": "The AAC has a 75,000 m3/yr dead component and a 300,000 m3/yr live maximum; the compiled dataset is live-only, so the tactical plan covers the 300,000 m3/yr live portion.",
        },
        "partitions": {
            "aac_m3_per_year": 375_000,
            "current_aac_before_determination_m3_per_year": 570_000,
            "live_max_m3_per_year": 300_000,
            "live_slope_lt40_max_m3_per_year": 180_000,
            "dead_component_m3_per_year": 75_000,
            "note": "The live-slope<40% maximum is a subset of the 300,000 m3/yr live maximum, not an additional volume. Both the dead and slope partitions are deferred.",
        },
        "conclusion": (
            "The TSA 15 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the 375,000 m3/yr AAC, the 300,000 m3/yr "
            "live maximum, the three-mill set, native TSR ages/utilization, the "
            "multi-mill route, and the 10-year FHOPS live tactical plan. The "
            "75,000 m3/yr dead component and the 180,000 m3/yr live-slope<40% "
            "partition are deferred because the compiled dataset has no dead "
            "volume or slope class. TAP old-growth, OGMA/WHA, grizzly, UWR, "
            "community watersheds, riparian/WTR, dry sites and low-volume stands "
            "are deferred because the local payloads are missing. Dead potential, "
            "cultural heritage, the net quantified adjustment, wildfire/forest "
            "health and WUI are deferred aspatial constraints; low-volume "
            "partition, partial cutting, climate and WUI fuel treatments are not "
            "modelled."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = ["| Constraint | TSA 15 rule / value | Status | Evidence |", "|---|---|---|---|"]
    for x in APPLIED:
        applied_rows.append(f"| {x['constraint']} | {x['value']} | **{x['status']}** | {x['evidence']} |")
    spatial_rows = ["| Constraint | TSA 15 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_SPATIAL:
        spatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    aspatial_rows = ["| Constraint | TSA 15 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_ASPATIAL:
        aspatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    nm_rows = ["| Constraint | TSA 15 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in NOT_MODELLED:
        nm_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **not modelled** | {x['consequence']} |")
    embedded_rows = ["| Embedded THLB netdown |", "|---|"] + [f"| {x} |" for x in THLB_EMBEDDED]
    p = register["partitions"]
    md = f"""# TSA 15 constraint register — Lillooet

Source: {register['source']}.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## AAC and partitions

| Item | Value |
|---|---:|
| AAC from 2023-10-12 | **{p['aac_m3_per_year']:,} m³/yr** |
| Current AAC before determination | {p['current_aac_before_determination_m3_per_year']:,} m³/yr |
| Live maximum | {p['live_max_m3_per_year']:,} m³/yr |
| Live slope <40% maximum | {p['live_slope_lt40_max_m3_per_year']:,} m³/yr |
| Dead component | {p['dead_component_m3_per_year']:,} m³/yr |

{p['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 15 2023 AAC rationale | {DATA_AVAILABILITY['tsa15_aac_rationale_2023']} |
| TSA 15 2021 data package | {DATA_AVAILABILITY['tsa15_data_package_2021']} |
| TSA 15 TSR instance | {DATA_AVAILABILITY['tsa15_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Dead volume | {DATA_AVAILABILITY['dead_volume']} |
| Slope class | {DATA_AVAILABILITY['slope_class']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| UWR / WHA | {DATA_AVAILABILITY['uwh']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| TAP deferral areas | {DATA_AVAILABILITY['tap_deferral']} |
| Grizzly | {DATA_AVAILABILITY['grizzly']} |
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
