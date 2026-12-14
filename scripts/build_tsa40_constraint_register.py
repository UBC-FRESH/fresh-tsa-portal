#!/usr/bin/env python3
"""Build the TSA 40 (Fort St. John) constraint register.

The Fort St. John data package is the May 2015 TSR Data Package. The register
separates constraints embedded in the official THLB, constraints applied in
the TSA 40 tactical build (including the conifer/deciduous partitions),
spatial constraints deferred for missing local payloads, and aspatial
constraints not modelled.

Outputs:
  runtime/industrial/tsa40_setup/constraint_register.json
  docs/TSA40_CONSTRAINTS.md
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa40_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA40_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Land not administered by the Forest Service for timber supply",
    "Non-forest types",
    "Environmentally sensitive areas (ESA)",
    "Areas considered inoperable",
    "Sites with low timber-growing potential",
    "Unmerchantable forest types",
    "Roads, trails and landings",
    "Cultural heritage resources",
    "Riparian reserve and management zones (Tables 13-14)",
    "Ungulate winter range and caribou habitat (U-9-004, U-9-009, U-9-010)",
    "Wildlife habitat areas",
    "Old growth management areas",
    "Wildlife tree patches (existing mapped areas)",
]

APPLIED = [
    {
        "constraint": "AAC and conifer/deciduous partitions",
        "value": "AAC 2,115,000 m3/yr; conifer 1,200,000 m3/yr; deciduous 915,000 m3/yr. 10-year total 21,150,000 m3.",
        "status": "applied",
        "evidence": "tsa40_tactical/summary.json",
    },
    {
        "constraint": "Mill set (option A)",
        "value": "BC-SAW-1171, BC-OSB-382, BC-SAW-383, BC-SAW-609.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa40_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "15,421-block pool; FHOPS optimal. Conifer 12,000,000 m3 and deciduous 9,150,000 m3 over 10 years.",
        "status": "applied",
        "evidence": "tsa40_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Use the compiled-tsr TSR curves and native treatment ages; no TSA 23/29/30/31/38/39 age override.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "15,421 blocks, 5,460 component bridges (2,879.3 km), 12,491 km spurs, 4 real mills plus the deciduous partition.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa40_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Visual quality objectives",
        "dpkg_rule": "Table 18: Preservation 0, Retention 0.75%, Partial retention 4.3%, Modification 12.55%, Maximum modification 24.01%; 5 m green-up.",
        "required_layer": "Visual landscape inventory / VQO/VAC polygons",
        "local_status": "no local TSA 40 VQO payload",
        "status": "deferred",
        "consequence": "No per-visual-polygon cap is applied.",
    },
    {
        "constraint": "Landscape-level biodiversity seral and early patch targets",
        "dpkg_rule": "Table 20: early patch size targets by NDU; late seral retention 16-41% by NDU; late seral age 140 years (100 for Boreal Plains deciduous).",
        "required_layer": "NDU, BEC and landscape unit classification",
        "local_status": "no assembled TSA 40 NDU/LU layer",
        "status": "deferred",
        "consequence": "No seral or early-patch target is applied.",
    },
    {
        "constraint": "Wildlife tree patch retention",
        "dpkg_rule": "Table 21: WTP retention 3-8% by landscape unit, applied as an incremental netdown where other retention is insufficient.",
        "required_layer": "Landscape unit and existing retention mapping",
        "local_status": "no local TSA 40 WTP payload",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; the incremental WTP netdown is not verified.",
    },
    {
        "constraint": "Riparian and ESA spatial verification",
        "dpkg_rule": "Tables 13-14 RRZ/RMZ buffer widths for streams, wetlands and lakes; ESA reductions are part of the THLB netdown.",
        "required_layer": "Riparian and ESA polygons",
        "local_status": "netdown is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; the netdown is not re-verified spatially.",
    },
    {
        "constraint": "Caribou / UWR / WHA verification",
        "dpkg_rule": "U-9-004 northern caribou and Stone's sheep; U-9-010 boreal caribou winter range 5,014 ha; U-9-009 Type A 225,984 ha and Type B 322,038 ha; no harvest in Type A and U-9-010.",
        "required_layer": "UWR and WHA polygons",
        "local_status": "netdown is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; caribou/UWR/WHA is not re-verified spatially.",
    },
    {
        "constraint": "Old growth management areas",
        "dpkg_rule": "OGMAs used in the base case; spatial old-growth retention.",
        "required_layer": "OGMA polygons",
        "local_status": "no local TSA 40 OGMA payload",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; OGMA is not re-verified spatially.",
    },
    {
        "constraint": "Grizzly, bull trout and mountain goat habitat",
        "dpkg_rule": "Wildlife habitat areas and GAR orders for grizzly, bull trout and mountain goat.",
        "required_layer": "WHA polygons",
        "local_status": "no local TSA 40 wildlife payload",
        "status": "deferred",
        "consequence": "No species-specific habitat constraint is applied.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Non-recoverable losses (NRL)",
        "dpkg_rule": "Table 15: 39,217 m3/yr average annual unsalvaged loss within the THLB.",
        "status": "deferred",
        "consequence": "The 10-year harvest partition does not model growing stock, so NRL is not deducted.",
    },
    {
        "constraint": "Incidental deciduous in conifer stands",
        "dpkg_rule": "Section 7.1.3: incidental deciduous volume in conifer-leading stands contributes to the conifer partition and is not modelled separately.",
        "status": "deferred",
        "consequence": "The tactical plan uses leading-species partitions; incidental deciduous is not separately tracked.",
    },
    {
        "constraint": "Variable retention / partial cutting",
        "dpkg_rule": "Partial cutting and retention are used where specified; the DPKG does not give a single TSA-wide retention percentage.",
        "status": "deferred",
        "consequence": "No retention volume adjustment is applied.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Cutblock adjacency",
        "dpkg_rule": "Section 4.1/7.5: there are no adjacency requirements in the Fort St. John SFMP; natural disturbance unit seral and early-patch targets replace adjacency.",
        "status": "not modelled",
        "consequence": "No adjacency constraint is applied; the seral/early-patch targets are deferred separately.",
    }
]

DATA_AVAILABILITY = {
    "tsa40_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "present (official 395,801-row model universe)",
    "vqo": "missing",
    "ogma": "missing",
    "riparian": "missing",
    "ndu_seral": "missing",
    "wildlife_tree_patches": "missing",
    "uwh_caribou": "missing (embedded in THLB)",
    "wildlife_habitat": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa40.constraint_register.v1",
        "tsa": "40",
        "tsa_name": "Fort St. John",
        "region": "North",
        "source": "Fort St. John TSA Data Package, May 2015",
        "principle": (
            "The official reconstructed THLB (1,020,817 ha) already embeds the "
            "land-base netdowns, including caribou/UWR, riparian, OGMA and WTP "
            "reductions. Do not reapply them. Apply only constraints with a "
            "local payload and a clear tactical representation."
        ),
        "thlb": {
            "aflb_ha": 2_757_161,
            "thlb_ha": 1_020_817,
            "embedded": THLB_EMBEDDED,
        },
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_dead_partition",
            "note": "The 2015 DPKG has no live/dead AAC partition; dead trees are assumed commercial while standing.",
        },
        "partitions": {
            "conifer_m3_per_year": 1_200_000,
            "deciduous_m3_per_year": 915_000,
            "total_m3_per_year": 2_115_000,
            "note": "Both partitions are applied in the 10-year tactical plan.",
        },
        "conclusion": (
            "The TSA 40 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the AAC conifer/deciduous partitions, "
            "option A mills, native TSR ages, the multi-mill route, and the "
            "10-year FHOPS tactical plan. Visual, seral/early-patch, WTP, "
            "riparian/ESA, caribou/UWR/WHA, OGMA and wildlife habitat layers "
            "are deferred because the local payloads are missing. NRL, "
            "incidental deciduous and variable retention are deferred aspatial "
            "constraints."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = [
        "| Constraint | TSA 40 rule / value | Status | Evidence |",
        "|---|---|---|---|",
    ]
    for item in APPLIED:
        applied_rows.append(
            f"| {item['constraint']} | {item['value']} | **{item['status']}** | {item['evidence']} |"
        )
    spatial_rows = [
        "| Constraint | TSA 40 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in DEFERRED_SPATIAL:
        spatial_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **deferred** | {item['consequence']} |"
        )
    aspatial_rows = [
        "| Constraint | TSA 40 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in DEFERRED_ASPATIAL:
        aspatial_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **deferred** | {item['consequence']} |"
        )
    not_modelled_rows = [
        "| Constraint | TSA 40 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in NOT_MODELLED:
        not_modelled_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **not modelled** | {item['consequence']} |"
        )
    embedded_rows = ["| Embedded THLB netdown |", "|---|"]
    for item in THLB_EMBEDDED:
        embedded_rows.append(f"| {item} |")

    p = register["partitions"]
    md = f"""# TSA 40 constraint register — Fort St. John

Source: {register['source']}.

This register ports the TSA 23/29/30/31/38/39 constraint-stack method to
TSA 40. It separates constraints embedded in the official THLB, constraints
applied in the 10-year tactical build, spatial constraints deferred for
missing local payloads, and aspatial constraints not modelled.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## Partitions

| Item | Value |
|---|---:|
| Conifer | **{p['conifer_m3_per_year']:,} m³/yr** |
| Deciduous | **{p['deciduous_m3_per_year']:,} m³/yr** |
| Total AAC | **{p['total_m3_per_year']:,} m³/yr** |

{p['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 40 TSR instance | {DATA_AVAILABILITY['tsa40_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| NDU / seral | {DATA_AVAILABILITY['ndu_seral']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| Caribou / UWR | {DATA_AVAILABILITY['uwh_caribou']} |
| Wildlife habitat | {DATA_AVAILABILITY['wildlife_habitat']} |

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
