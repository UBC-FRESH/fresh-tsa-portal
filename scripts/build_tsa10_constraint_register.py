#!/usr/bin/env python3
"""Build the TSA 10 (Kalum) constraint register.

Sources: Kalum TSA Data Package, 2009 (10ts09dp.pdf); Kalum TSA AAC Rationale,
February 2011 (10ts11ra.pdf); Kitsumkalum-Kitselas Designated Area No. 1 AAC
Reduction Rationale, June 2018; Chief Forester Order, August 2023.
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa10_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA10_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Land not administered by the BC Forest Service for TSA timber supply (TFL 1 and 41, Nisga'a private land, federal land, area-based tenures)",
    "Non-forest and non-productive forest",
    "Environmentally sensitive areas: avalanche 100%, S1 soil 50%, S2 soil 30%, TSM class V 90%, TSM class IV 10%",
    "UREP/recreation reserves and recreation sites/trails",
    "Inoperable areas: inaccessible 100%, HMM inoperable 100%, aerial pulplog 100%",
    "Low-site stands by inventory type group, FIZ and age (Table 7)",
    "Problem forest types: non-cottonwood deciduous 100%, open-grown 100%, stocking problems 100%",
    "Tailed frog WHA 6-058/6-059 core and SMZ 100%; WHA 6-060 to 6-067 core 100%, SMZ 70%",
    "Mountain goat ungulate winter range 100%",
    "Culturally modified tree area (50% of 132 ha)",
    "Lakelse River SRMZ subzone 1, Kiteen-Cedar corridor polygon A, OGMA, research installations, Skeena Islands rare ecosystem",
    "Riparian reserve and management zones by stream/wetland/lake class (Table 12)",
    "Roads, trails and landings (8.8% existing; 8.8% future)",
]

APPLIED = [
    {
        "constraint": "AAC",
        "value": "AAC 329,024 m3/yr from 2018-06-12: 2011 TSR AAC 424,000 less a 94,976 m3/yr Part 13 reduction for the Kitsumkalum-Kitselas Designated Area No. 1. No AAC partitions.",
        "status": "applied",
        "evidence": "tsa10_tactical/summary.json",
    },
    {
        "constraint": "Mill set",
        "value": "BC-SAW-987 (Terrace), BC-SAW-1437 (Kitwanga), BC-SAW-1736 (Terrace).",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa10_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "5,887-block pool; FHOPS optimal. 3,290,240 m3 over 10 years at 329,024 m3/yr.",
        "status": "applied",
        "evidence": "tsa10_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Compiled-tsr curves; native minimum harvestable ages and utilization; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "5,887 blocks, 289 component bridges (102.3 km), 3,535.9 km spurs, 3 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa10_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Visual quality objectives",
        "dpkg_rule": "Table 22 maximum alteration by VAC: retention 0.1/0.7/1.5%, partial retention 1.6/4.3/7.0%, modification 7.1/12.5/18.0%; Table 23 P2P ratios and VEG heights.",
        "required_layer": "Visual landscape inventory / VQO polygons",
        "local_status": "no local TSA 10 VQO payload",
        "status": "deferred",
        "consequence": "No per-visual-polygon cap is applied.",
    },
    {
        "constraint": "Patch size and adjacency",
        "dpkg_rule": "Maximum 35% of the THLB below 3 m by landscape unit in the IRM area outside special management zones, community watersheds and VQOs.",
        "required_layer": "Landscape unit and harvested-area height tracking",
        "local_status": "no assembled TSA 10 LU/height layer",
        "status": "deferred",
        "consequence": "No patch-size/adjacency cap is applied.",
    },
    {
        "constraint": "Community watersheds",
        "dpkg_rule": "Maximum 30% below 5 m in community watersheds >250 ha; Lakelse River SRMZ subzone 2 maximum 27% below 40 years.",
        "required_layer": "Community watershed and SRMZ polygons",
        "local_status": "no local TSA 10 watershed payload",
        "status": "deferred",
        "consequence": "No community-watershed cover constraint is applied.",
    },
    {
        "constraint": "Grizzly bear mid-seral habitat",
        "dpkg_rule": "30% of the coniferous Crown forested land base between 25 and 100 years in the McKay-Davies and Copper watersheds.",
        "required_layer": "Grizzly bear watershed polygons and age class",
        "local_status": "no local TSA 10 grizzly payload",
        "status": "deferred",
        "consequence": "No grizzly mid-seral constraint is applied.",
    },
    {
        "constraint": "Seral stage distribution and old forest",
        "dpkg_rule": "Tables 24-26 early, mature+old and old seral targets by landscape unit/BEC; Table 27 old forest retention in the Jesse-Emsley undeveloped watershed.",
        "required_layer": "Landscape unit/BEC seral classification",
        "local_status": "OGMA netdown is embedded in the official THLB; seral targets are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; early/mature seral targets are not verified.",
    },
    {
        "constraint": "Kitsumkalum-Kitselas Designated Area No. 1",
        "dpkg_rule": "Part 13 order suspends cutting and road permits in the designated area; the AAC was reduced by 94,976 m3/yr in 2018.",
        "required_layer": "Designated area boundary polygon",
        "local_status": "no local designated-area polygon; the instance THLB is a calibrated 80,820 ha",
        "status": "deferred",
        "consequence": "The plan cannot verify that every selected block lies outside the suspended area.",
    },
    {
        "constraint": "Riparian, WTR, UWR and WHA verification",
        "dpkg_rule": "Riparian RRZ/RMZ, wildlife tree retention and no-harvest caribou/goat/tailed-frog areas are embedded in the THLB or yield curves.",
        "required_layer": "Riparian, WTP, UWR and WHA polygons",
        "local_status": "netdown is embedded; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; these constraints are not re-verified spatially.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Non-recoverable losses (NRL)",
        "dpkg_rule": "Table 17: fire 2,500 + wind 2,500 + MPB 12,200 = 17,200 m3/yr in the first 5-year period; MPB rises to 116,500 m3/yr in the second period. The published total range (14,800-894,200 m3/yr) is internally inconsistent and is flagged.",
        "status": "deferred",
        "consequence": "The 10-year harvest partition does not model growing stock, so NRL is not deducted.",
    },
    {
        "constraint": "Dead potential / log grade",
        "dpkg_rule": "About 3.2% of harvested volume originated from dead trees after the 2006 log-grade change; the AAC accounts for it, but the live yield tables do not record it.",
        "status": "deferred",
        "consequence": "The tactical plan uses live volume only and does not model dead recovery.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Sawlog / pulplog partition",
        "dpkg_rule": "A potential sawlog/non-sawlog partition was explored; the 2011 rationale found insufficient information to define one and asked district staff to monitor harvest patterns.",
        "status": "not modelled",
        "consequence": "The plan does not partition the AAC by stand quality or enforce a low-quality stand priority.",
    },
    {
        "constraint": "Harvest priority sequence",
        "dpkg_rule": "The base case targets pine-leading stands first, then other stands; second-growth transition is a sensitivity issue.",
        "status": "not modelled",
        "consequence": "The tactical plan optimizes delivered cost and does not enforce the TSR harvest sequence.",
    },
    {
        "constraint": "Grizzly bear wildlife habitat areas (proposed)",
        "dpkg_rule": "No habitat exclusions for grizzly bear exist; proposed WHAs were tested in sensitivity only.",
        "status": "not modelled",
        "consequence": "No grizzly WHA exclusion is applied.",
    },
]

DATA_AVAILABILITY = {
    "tsa10_data_package": "present (10ts09dp.pdf and extracted text, 2009)",
    "tsa10_aac_rationale_2011": "present (10ts11ra.pdf and extracted text)",
    "tsa10_part13_rationale_2018": "present (designated_area_rationale.pdf and extracted text)",
    "tsa10_part13_order_2023": "present (10ts_part_13_2023.pdf)",
    "tsa10_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "present (official 2010 THLB layer, calibrated to 80,820 ha)",
    "vqo": "missing",
    "ogma": "missing (embedded in THLB)",
    "riparian": "missing (embedded in THLB)",
    "uwh": "missing (embedded in THLB)",
    "wildlife_tree_patches": "missing (embedded in THLB)",
    "seral": "missing",
    "community_watersheds": "missing",
    "designated_area": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa10.constraint_register.v1",
        "tsa": "10",
        "tsa_name": "Kalum",
        "region": "North",
        "source": "Kalum TSA Data Package, 2009; Kalum TSA AAC Rationale, February 2011; Kitsumkalum-Kitselas Designated Area No. 1 AAC Reduction Rationale, June 2018; Chief Forester Order, August 2023",
        "principle": (
            "The official reconstructed THLB (80,820 ha) already embeds the "
            "land-base netdowns, including OGMA, mountain goat UWR, tailed frog "
            "WHA, riparian, ESA, low-site, inoperable and road exclusions. Do "
            "not reapply them. Apply only constraints with a local payload and "
            "a clear tactical representation."
        ),
        "thlb": {"aflb_ha": 158_318, "thlb_ha": 80_820, "embedded": THLB_EMBEDDED},
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_live_dead_partition",
            "note": "No live/dead partition. Dead potential is about 3.2% of harvested volume and is embedded in the AAC determination.",
        },
        "partitions": {
            "aac_m3_per_year": 329_024,
            "tsr_aac_m3_per_year": 424_000,
            "part13_reduction_m3_per_year": 94_976,
            "note": "The 2018 reduction is a temporary Part 13 order for the Kitsumkalum-Kitselas Designated Area No. 1, not a new TSR land base. No AAC partitions.",
        },
        "conclusion": (
            "The TSA 10 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the 329,024 m3/yr AAC, the three-mill set, "
            "native TSR ages/utilization, the multi-mill route, and the 10-year "
            "FHOPS tactical plan. VQO, patch size/adjacency, community "
            "watersheds, grizzly mid-seral habitat, seral distribution, the "
            "Kitsumkalum-Kitselas designated area and riparian/WTR/UWR/WHA "
            "verification are deferred because the local payloads are missing. "
            "NRL and dead potential are deferred aspatial constraints; the "
            "sawlog/pulplog partition, harvest sequence and proposed grizzly "
            "WHAs are not modelled."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = ["| Constraint | TSA 10 rule / value | Status | Evidence |", "|---|---|---|---|"]
    for x in APPLIED:
        applied_rows.append(f"| {x['constraint']} | {x['value']} | **{x['status']}** | {x['evidence']} |")
    spatial_rows = ["| Constraint | TSA 10 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_SPATIAL:
        spatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    aspatial_rows = ["| Constraint | TSA 10 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_ASPATIAL:
        aspatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    nm_rows = ["| Constraint | TSA 10 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in NOT_MODELLED:
        nm_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **not modelled** | {x['consequence']} |")
    embedded_rows = ["| Embedded THLB netdown |", "|---|"] + [f"| {x} |" for x in THLB_EMBEDDED]
    p = register["partitions"]
    md = f"""# TSA 10 constraint register — Kalum

Source: {register['source']}.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## AAC

| Item | Value |
|---|---:|
| AAC from 2018-06-12 | **{p['aac_m3_per_year']:,} m³/yr** |
| 2011 TSR AAC | {p['tsr_aac_m3_per_year']:,} m³/yr |
| Part 13 reduction | {p['part13_reduction_m3_per_year']:,} m³/yr |
| Partitions | None |

{p['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 10 data package | {DATA_AVAILABILITY['tsa10_data_package']} |
| TSA 10 2011 AAC rationale | {DATA_AVAILABILITY['tsa10_aac_rationale_2011']} |
| TSA 10 2018 Part 13 rationale | {DATA_AVAILABILITY['tsa10_part13_rationale_2018']} |
| TSA 10 2023 Part 13 order | {DATA_AVAILABILITY['tsa10_part13_order_2023']} |
| TSA 10 TSR instance | {DATA_AVAILABILITY['tsa10_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA / seral | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| UWR / WHA | {DATA_AVAILABILITY['uwh']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| Seral classification | {DATA_AVAILABILITY['seral']} |
| Community watersheds | {DATA_AVAILABILITY['community_watersheds']} |
| Designated area | {DATA_AVAILABILITY['designated_area']} |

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
