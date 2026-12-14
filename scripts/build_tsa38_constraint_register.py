#!/usr/bin/env python3
"""Build the TSA 38 (Arrowsmith) constraint register.

The Arrowsmith data package is the September 2015 TSR Data Package. The
register separates constraints embedded in the official THLB, constraints
applied in the TSA 38 tactical build (including the deciduous NRFL
partition), spatial constraints deferred for missing local payloads, and
aspatial constraints not modelled.

Outputs:
  runtime/industrial/tsa38_setup/constraint_register.json
  docs/TSA38_CONSTRAINTS.md
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa38_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA38_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Land not administered by the Forest Service for timber supply",
    "Non-forest types",
    "Environmentally sensitive areas (ESA)",
    "Areas considered inoperable (economic operability assessment, 2014)",
    "Sites with low timber-growing potential",
    "Unmerchantable forest types (conifer <300 m3/ha at 150 years; red alder <200 m3/ha or >70 years)",
    "Roads, trails and landings",
    "Cultural heritage resources",
    "Riparian reserve and management zones (Tables 15-16)",
    "Wildlife habitat areas and ungulate winter range",
    "Old growth management areas (legal, transitional and draft)",
    "Wildlife tree retention areas (mapped existing)",
]

APPLIED = [
    {
        "constraint": "AAC and live partition",
        "value": "AAC 272,911 m3/yr; 10-year total 2,729,110 m3. No live/dead partition in the 2015 DPKG.",
        "status": "applied",
        "evidence": "tsa38_tactical/summary.json",
    },
    {
        "constraint": "Deciduous NRFL partition",
        "value": "6,300 m3/yr red-alder partition (2.31% of AAC); conifer remainder 266,611 m3/yr.",
        "status": "applied",
        "evidence": "tsa38_tactical/summary.json",
    },
    {
        "constraint": "Mill set (option A local)",
        "value": "BC-SAW-1276, BC-SAW-1708, BC-SAW-1064 (conifer) plus BC-PAP-938 (deciduous/pulp).",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa38_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "13,948-block pool; FHOPS optimal. Conifer 2,666,110 m3 and deciduous 63,000 m3 over 10 years.",
        "status": "applied",
        "evidence": "tsa38_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Use the compiled-tsr TSR curves and native treatment ages; no TSA 23/29/30/31 age override.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "13,948 blocks, 1,298 component bridges (276.6 km), 4,296 km spurs, 4 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa38_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Visual quality objectives",
        "dpkg_rule": "Table 29 outside Clayoquot: Preservation 0.5%, Retention 3%/5%, Partial retention 10%/15%, Modification 20%/25%; 5 m green-up. Table 30 inside Clayoquot: PR 40%/30%, R 20%; 6-8 m green-up.",
        "required_layer": "SINRD Visual Landscape Inventory / VQO polygons",
        "local_status": "no local TSA 38 VQO payload",
        "status": "deferred",
        "consequence": "No per-visual-polygon cap is applied.",
    },
    {
        "constraint": "Cutblock adjacency / green-up",
        "dpkg_rule": "No more than 25% of THLB stands below green-up; cutblock size distribution.",
        "required_layer": "Landscape unit boundaries and harvested-area tracking",
        "local_status": "no assembled TSA 38 LU/harvest layer",
        "status": "deferred",
        "consequence": "No 25% adjacency constraint is applied.",
    },
    {
        "constraint": "Community interface areas",
        "dpkg_rule": "Identified areas near urban areas where modified harvesting practices apply; rate-of-harvest constraints.",
        "required_layer": "Community Interface Zone (BCTS_ECA)",
        "local_status": "no local TSA 38 community interface payload",
        "status": "deferred",
        "consequence": "No community interface rate constraint is applied.",
    },
    {
        "constraint": "Community watersheds",
        "dpkg_rule": "Community watershed designations and modified harvesting practices.",
        "required_layer": "Community watershed polygons",
        "local_status": "no local TSA 38 community watershed payload",
        "status": "deferred",
        "consequence": "No community watershed constraint is applied.",
    },
    {
        "constraint": "Spotted owl / marbled murrelet",
        "dpkg_rule": "Wildlife habitat areas and retention management for spotted owl and marbled murrelet.",
        "required_layer": "Spotted owl / marbled murrelet WHA polygons",
        "local_status": "no local TSA 38 wildlife payload",
        "status": "deferred",
        "consequence": "No spotted owl or marbled murrelet constraint is applied.",
    },
    {
        "constraint": "Ungulate winter range",
        "dpkg_rule": "Wildlife habitat areas and ungulate winter range retention.",
        "required_layer": "Ungulate winter range polygons",
        "local_status": "no local TSA 38 UWR payload",
        "status": "deferred",
        "consequence": "No UWR constraint is applied.",
    },
    {
        "constraint": "Old-seral / OGMA",
        "dpkg_rule": "40% old-seral target; legal, transitional and draft OGMAs used in the base case.",
        "required_layer": "OGMA and old-seral classification",
        "local_status": "no local TSA 38 OGMA payload",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; OGMA/old-seral is not re-verified spatially.",
    },
    {
        "constraint": "Wildlife tree retention",
        "dpkg_rule": "Minimum 7% of total area in WTRAs; 3.5% within cutblocks; no WTR required within 250 m of non-contributing land base.",
        "required_layer": "Wildlife tree patches / WTR polygons",
        "local_status": "no local TSA 38 WTR payload",
        "status": "deferred",
        "consequence": "No within-block WTR haircut is applied; the 3.5% THLB reduction is embedded in the official THLB.",
    },
    {
        "constraint": "Riparian and ESA spatial verification",
        "dpkg_rule": "Tables 15-16 riparian reserve/management-zone buffers; ESA reductions are part of the THLB netdown.",
        "required_layer": "Riparian and ESA polygons",
        "local_status": "netdown is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; the netdown is not re-verified spatially.",
    },
    {
        "constraint": "Clayoquot reserve network / east-west distribution / Gulf Islands",
        "dpkg_rule": "Clayoquot Sound reserve network objectives; east/west harvest distribution; little or no harvest on many Gulf Islands.",
        "required_layer": "Clayoquot reserve network, TSB boundaries, Gulf Islands polygons",
        "local_status": "no local TSA 38 spatial payload",
        "status": "deferred",
        "consequence": "No Clayoquot/east-west/Gulf Islands rate constraint is applied.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Non-recoverable losses (NRL)",
        "dpkg_rule": "Table 24: 8,038 m3/yr average annual unsalvaged loss within the THLB.",
        "status": "deferred",
        "consequence": "The 10-year harvest partition does not model growing stock, so NRL is not deducted.",
    },
    {
        "constraint": "Variable retention volume adjustment",
        "dpkg_rule": "18% average retention across the TSA; 40% in Clayoquot Sound; -18%/-40% regeneration-cohort volume adjustment.",
        "status": "deferred",
        "consequence": "No retention volume adjustment is applied to the tactical plan.",
    },
    {
        "constraint": "Root disease yield adjustment",
        "dpkg_rule": "OAF 2 increased to 12.5% for Douglas-fir <65 years in 2015 and 10% for future Douglas-fir in the east zone.",
        "status": "deferred",
        "consequence": "The compiled-tsr curves may embed the adjustment; it is not independently verified in the tactical plan.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "East/west harvest reporting",
        "dpkg_rule": "Report activities by Barkley (west) and Cowichan/Nanaimo (east) timber supply blocks.",
        "status": "not modelled",
        "consequence": "The tactical plan does not enforce an east/west split.",
    }
]

DATA_AVAILABILITY = {
    "tsa38_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "present (official 114,940-cell model universe)",
    "vqo": "missing",
    "ogma": "missing",
    "riparian": "missing",
    "community_watershed": "missing",
    "community_interface": "missing",
    "spotted_owl_murrelet": "missing",
    "ungulate_winter_range": "missing",
    "wildlife_tree_patches": "missing",
    "clayoquot_network": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa38.constraint_register.v1",
        "tsa": "38",
        "tsa_name": "Arrowsmith",
        "region": "Coast",
        "source": "Arrowsmith TSA Data Package, September 2015",
        "principle": (
            "The official reconstructed THLB (54,444 ha) already embeds the "
            "land-base netdowns, including the 3.5% within-cutblock WTR "
            "reduction. Do not reapply them. Apply only constraints with a "
            "local payload and a clear tactical representation."
        ),
        "thlb": {
            "aflb_ha": 114_940,
            "thlb_ha": 54_444,
            "embedded": THLB_EMBEDDED,
        },
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_dead_partition",
            "note": "The 2015 DPKG has no live/dead AAC partition. The deciduous NRFL 6,300 m3/yr is modelled as a partition.",
        },
        "deciduous_partition": {
            "status": "applied",
            "target_m3_per_year": 6_300,
            "share_of_aac": round(6_300 / 272_911, 4),
            "conifer_remainder_m3_per_year": 266_611,
        },
        "conclusion": (
            "The TSA 38 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the AAC/live assumption, the 6,300 m3/yr "
            "deciduous NRFL partition, option A local mills, native TSR ages, "
            "the multi-mill route, and the 10-year FHOPS tactical plan. Visual, "
            "adjacency, community interface/watershed, wildlife, UWR, "
            "old-seral/OGMA, WTR, riparian/ESA and Clayoquot/east-west/Gulf "
            "Islands layers are deferred because the local payloads are "
            "missing. NRL, variable retention and root-disease adjustments are "
            "deferred aspatial constraints."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = [
        "| Constraint | TSA 38 rule / value | Status | Evidence |",
        "|---|---|---|---|",
    ]
    for item in APPLIED:
        applied_rows.append(
            f"| {item['constraint']} | {item['value']} | **{item['status']}** | {item['evidence']} |"
        )
    spatial_rows = [
        "| Constraint | TSA 38 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in DEFERRED_SPATIAL:
        spatial_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **deferred** | {item['consequence']} |"
        )
    aspatial_rows = [
        "| Constraint | TSA 38 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in DEFERRED_ASPATIAL:
        aspatial_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **deferred** | {item['consequence']} |"
        )
    not_modelled_rows = [
        "| Constraint | TSA 38 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in NOT_MODELLED:
        not_modelled_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **not modelled** | {item['consequence']} |"
        )
    embedded_rows = ["| Embedded THLB netdown |", "|---|"]
    for item in THLB_EMBEDDED:
        embedded_rows.append(f"| {item} |")

    dp = register["deciduous_partition"]
    md = f"""# TSA 38 constraint register — Arrowsmith

Source: {register['source']}.

This register ports the TSA 23/29/30/31 constraint-stack method to TSA 38.
It separates constraints embedded in the official THLB, constraints applied
in the 10-year tactical build, spatial constraints deferred for missing local
payloads, and aspatial constraints not modelled.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## Deciduous partition

| Item | Value |
|---|---:|
| Red-alder NRFL | **{dp['target_m3_per_year']:,} m³/yr** |
| Share of AAC | {dp['share_of_aac']:.2%} |
| Conifer remainder | {dp['conifer_remainder_m3_per_year']:,} m³/yr |

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 38 TSR instance | {DATA_AVAILABILITY['tsa38_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| Community watershed | {DATA_AVAILABILITY['community_watershed']} |
| Community interface | {DATA_AVAILABILITY['community_interface']} |
| Spotted owl / marbled murrelet | {DATA_AVAILABILITY['spotted_owl_murrelet']} |
| Ungulate winter range | {DATA_AVAILABILITY['ungulate_winter_range']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| Clayoquot network | {DATA_AVAILABILITY['clayoquot_network']} |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

{chr(10).join(aspatial_rows)}

## Not modelled

{chr(10).join(not_modelled_rows)}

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
