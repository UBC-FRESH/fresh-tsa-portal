#!/usr/bin/env python3
"""Build the TSA 45 (Cascadia) constraint register.

The Cascadia AAC rationale is the January 2020 determination. The register
separates constraints embedded in the official THLB, constraints applied in
the TSA 45 tactical build, spatial constraints deferred for missing local
payloads, and aspatial constraints not modelled.

Outputs:
  runtime/industrial/tsa45_setup/constraint_register.json
  docs/TSA45_CONSTRAINTS.md
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa45_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA45_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Land not administered by the Forest Service for timber supply",
    "Non-forest types",
    "Environmentally sensitive areas (ESA)",
    "Areas considered inoperable / unstable terrain",
    "Sites with low timber-growing potential",
    "Unmerchantable forest types",
    "Roads, trails and landings",
    "Recreation areas and mapped trails (666 ha)",
    "Riparian reserves and management zones",
    "Wildlife tree retention areas",
    "Ungulate winter range / mountain caribou and moose habitat",
    "Old growth management areas: TCC 3,945 ha; TSK 5,716 ha; TKO 26,974 ha; TOC 6,849 ha",
    "Seral-stage retention constraints in the business-area base cases",
]

APPLIED = [
    {
        "constraint": "AAC and aggregate partition",
        "value": "Current AAC 346,920 m3/yr. The 2020 rationale partitions 356,230 m3/yr across four BCTS business areas; the aggregate is modelled here.",
        "status": "applied_aggregate",
        "evidence": "tsa45_tactical/summary.json",
    },
    {
        "constraint": "Dead potential exclusion",
        "value": "Dead potential volume is excluded, consistent with the 2020 rationale.",
        "status": "applied",
        "evidence": "tsa45_tactical/summary.json",
    },
    {
        "constraint": "Mill set",
        "value": "BC-SAW-810, BC-SAW-697, BC-SAW-506, BC-SAW-1009.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa45_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "2,796-block conifer pool; FHOPS optimal. 3,469,200 m3 over 10 years at 346,920 m3/yr.",
        "status": "applied",
        "evidence": "tsa45_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Use the compiled-tsr TSR curves and native treatment ages; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "2,796 blocks, 182 component bridges (158.5 km), 955.7 km spurs, 4 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa45_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Four business-area partitions",
        "dpkg_rule": "2020 AAC partitions: TKO 101,420; TOC 63,000; TCC 65,740; TSK 126,070 m3/yr. Scaled to the current 346,920 AAC: TKO 98,769; TOC 61,354; TCC 64,022; TSK 122,775 m3/yr.",
        "required_layer": "BCTS business-area boundaries / block membership",
        "local_status": "no local business-area assignment for the tactical pool",
        "status": "deferred",
        "consequence": "The tactical plan meets the aggregate AAC but does not spatially enforce the four business-area partitions.",
    },
    {
        "constraint": "Old growth / OGMA",
        "dpkg_rule": "OGMA removals: TCC 3,945 ha; TSK 5,716 ha; TKO 26,974 ha; TOC 6,849 ha; seral-stage retention constraints in the business-area base cases.",
        "required_layer": "OGMA and LU/BEC seral classification",
        "local_status": "OGMA is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; OGMA/seral is not re-verified spatially.",
    },
    {
        "constraint": "Visual quality objectives",
        "dpkg_rule": "Objectives for visual resources; VQO polygons tracked in the business-area base cases.",
        "required_layer": "Visual landscape inventory / VQO polygons",
        "local_status": "no local TSA 45 VQO payload",
        "status": "deferred",
        "consequence": "No per-visual-polygon cap is applied.",
    },
    {
        "constraint": "Adjacency / green-up",
        "dpkg_rule": "Objectives for cutblock adjacency and green-up in the business-area base cases.",
        "required_layer": "Landscape unit and green-up mapping",
        "local_status": "no assembled TSA 45 LU/harvest layer",
        "status": "deferred",
        "consequence": "No adjacency/green-up cap is applied.",
    },
    {
        "constraint": "Riparian and WTR",
        "dpkg_rule": "Riparian reserves/management zones and wildlife tree retention are part of the THLB netdown.",
        "required_layer": "Riparian and WTR polygons",
        "local_status": "netdown is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; riparian/WTR is not re-verified spatially.",
    },
    {
        "constraint": "Ungulate winter range / caribou / moose / grizzly",
        "dpkg_rule": "Wildlife habitat areas and UWR for mountain caribou, moose, mule deer and grizzly; cumulative effects framework for moose.",
        "required_layer": "WHA and UWR polygons",
        "local_status": "no local TSA 45 wildlife payload",
        "status": "deferred",
        "consequence": "No species-specific habitat constraint is applied.",
    },
    {
        "constraint": "Community watersheds",
        "dpkg_rule": "Community watershed objectives in the business-area base cases.",
        "required_layer": "Community watershed polygons",
        "local_status": "no local TSA 45 community watershed payload",
        "status": "deferred",
        "consequence": "No community watershed constraint is applied.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Unsalvaged losses",
        "dpkg_rule": "Unsalvaged losses were considered in the business-area base cases; the rationale does not report a single TSA-wide NRL number.",
        "status": "deferred",
        "consequence": "The tactical plan does not deduct a TSA-wide NRL.",
    },
    {
        "constraint": "Variable retention / partial cutting",
        "dpkg_rule": "Stand-level retention is applied operationally; the rationale references WTR and riparian retention rather than a single TSA-wide percentage.",
        "status": "deferred",
        "consequence": "No retention volume adjustment is applied.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Business-area spatial partition enforcement",
        "dpkg_rule": "The AAC is apportioned across the four BCTS business areas.",
        "status": "not modelled",
        "consequence": "The tactical model enforces the aggregate AAC only; business-area membership is not assigned.",
    }
]

DATA_AVAILABILITY = {
    "tsa45_aac_rationale": "present (45tsra_2020.pdf and extracted text)",
    "tsa45_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "present (official 57,080-row model universe)",
    "vqo": "missing",
    "ogma": "missing (embedded in THLB)",
    "riparian": "missing (embedded in THLB)",
    "uwh": "missing",
    "wildlife_tree_patches": "missing",
    "business_area_membership": "missing",
    "community_watershed": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa45.constraint_register.v1",
        "tsa": "45",
        "tsa_name": "Cascadia",
        "region": "South",
        "source": "Cascadia TSA Rationale for AAC Determination, January 23, 2020",
        "principle": (
            "The official reconstructed THLB (86,258 ha) already embeds the "
            "land-base netdowns, including OGMA, riparian, WTR, recreation and "
            "wildlife reductions. Do not reapply them. Apply only constraints "
            "with a local payload and a clear tactical representation."
        ),
        "thlb": {
            "aflb_ha": 215_437,
            "thlb_ha": 86_258,
            "embedded": THLB_EMBEDDED,
        },
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_dead_partition",
            "note": "Dead potential volume is excluded, consistent with the 2020 AAC rationale.",
        },
        "partitions": {
            "current_aac_m3_per_year": 346_920,
            "rationale_aac_m3_per_year": 356_230,
            "business_areas_2020": {
                "TKO_Kootenay": 101_420,
                "TOC_Okanagan_Columbia": 63_000,
                "TCC_Cariboo_Chilcotin": 65_740,
                "TSK_Skeena": 126_070,
            },
            "business_areas_scaled_current": {
                "TKO_Kootenay": 98_769,
                "TOC_Okanagan_Columbia": 61_354,
                "TCC_Cariboo_Chilcotin": 64_022,
                "TSK_Skeena": 122_775,
            },
            "note": "The tactical plan meets the aggregate 346,920 m3/yr; the four business-area partitions are documented but not spatially enforced.",
        },
        "conclusion": (
            "The TSA 45 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the aggregate AAC, dead-potential exclusion, "
            "the four-mill set, native TSR ages, the multi-mill route, and the "
            "10-year FHOPS tactical plan. The four business-area partitions, "
            "OGMA/seral, VQO, adjacency/green-up, riparian/WTR, UWR/wildlife and "
            "community watershed layers are deferred because the local payloads "
            "or business-area membership are missing. Unsalvaged losses and "
            "variable retention are deferred aspatial constraints."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = [
        "| Constraint | TSA 45 rule / value | Status | Evidence |",
        "|---|---|---|---|",
    ]
    for item in APPLIED:
        applied_rows.append(
            f"| {item['constraint']} | {item['value']} | **{item['status']}** | {item['evidence']} |"
        )
    spatial_rows = [
        "| Constraint | TSA 45 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in DEFERRED_SPATIAL:
        spatial_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **deferred** | {item['consequence']} |"
        )
    aspatial_rows = [
        "| Constraint | TSA 45 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in DEFERRED_ASPATIAL:
        aspatial_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **deferred** | {item['consequence']} |"
        )
    not_modelled_rows = [
        "| Constraint | TSA 45 rule / value | Status | Consequence |",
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
    md = f"""# TSA 45 constraint register — Cascadia

Source: {register['source']}.

This register ports the TSA 23/29/30/31/38/39/40/41/43/44 constraint-stack
method to TSA 45. It separates constraints embedded in the official THLB,
constraints applied in the 10-year tactical build, spatial constraints
deferred for missing local payloads, and aspatial constraints not modelled.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## AAC partitions

| Item | Value |
|---|---:|
| Current AAC | **{p['current_aac_m3_per_year']:,} m³/yr** |
| 2020 rationale AAC | {p['rationale_aac_m3_per_year']:,} m³/yr |
| TKO Kootenay | {p['business_areas_scaled_current']['TKO_Kootenay']:,} m³/yr |
| TOC Okanagan-Columbia | {p['business_areas_scaled_current']['TOC_Okanagan_Columbia']:,} m³/yr |
| TCC Cariboo-Chilcotin | {p['business_areas_scaled_current']['TCC_Cariboo_Chilcotin']:,} m³/yr |
| TSK Skeena | {p['business_areas_scaled_current']['TSK_Skeena']:,} m³/yr |

{p['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 45 AAC rationale | {DATA_AVAILABILITY['tsa45_aac_rationale']} |
| TSA 45 TSR instance | {DATA_AVAILABILITY['tsa45_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| UWR / wildlife | {DATA_AVAILABILITY['uwh']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| Business-area membership | {DATA_AVAILABILITY['business_area_membership']} |
| Community watershed | {DATA_AVAILABILITY['community_watershed']} |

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
