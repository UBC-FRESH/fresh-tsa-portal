#!/usr/bin/env python3
"""Build the TSA 39 (Sunshine Coast) constraint register.

The Sunshine Coast data package is the July 2010 TSR Data Package. The
register separates constraints embedded in the official THLB, constraints
applied in the TSA 39 tactical build (including the deciduous partition),
spatial constraints deferred for missing local payloads, and aspatial
constraints not modelled.

Outputs:
  runtime/industrial/tsa39_setup/constraint_register.json
  docs/TSA39_CONSTRAINTS.md
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa39_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA39_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Land not administered by the Forest Service for timber supply",
    "Non-forest types",
    "Environmentally sensitive areas (ESA)",
    "Areas considered inoperable (including helicopter operability mapping)",
    "Sites with low timber-growing potential",
    "Unmerchantable forest types",
    "Roads, trails and landings",
    "Cultural heritage resources",
    "Riparian reserve and management zones (Tables 13-14)",
    "Wildlife habitat areas and ungulate winter range",
    "Old growth management areas (approved, draft and proposed)",
    "Wildlife tree patches (existing mapped areas)",
]

APPLIED = [
    {
        "constraint": "AAC and live partition",
        "value": "AAC 1,050,000 m3/yr; 10-year total 10,500,000 m3. No live/dead partition in the 2010 DPKG.",
        "status": "applied",
        "evidence": "tsa39_tactical/summary.json",
    },
    {
        "constraint": "Deciduous partition",
        "value": "Proportional to the 2010 DPKG partition: 98,000/1,197,949 of AAC = 85,900 m3/yr deciduous; conifer remainder 964,100 m3/yr.",
        "status": "applied_proxy",
        "evidence": "tsa39_tactical/summary.json",
    },
    {
        "constraint": "Mill set (option A)",
        "value": "BC-SAW-488 (Harmac) plus BC-SAW-1467, BC-SAW-1710, BC-SAW-308, BC-SAW-935, BC-SAW-1728.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa39_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "3,633-block pool; FHOPS optimal. Conifer 9,641,000 m3 and deciduous 859,000 m3 over 10 years.",
        "status": "applied",
        "evidence": "tsa39_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Use the compiled-tsr TSR curves and native treatment ages; no TSA 23/29/30/31/38 age override.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "3,633 blocks, 792 component bridges (389.3 km), 2,654 km spurs, 6 real mills plus the deciduous partition.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa39_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Visual quality objectives",
        "dpkg_rule": "Table 25: Preservation 1%, Retention 3%, Partial retention 15%/10%/6% by VAC, Modification 20%; 5 m green-up.",
        "required_layer": "Visual landscape inventory / VQO/VAC polygons",
        "local_status": "no local TSA 39 VQO payload",
        "status": "deferred",
        "consequence": "No per-visual-polygon cap is applied.",
    },
    {
        "constraint": "Patch size / cutblock adjacency",
        "dpkg_rule": "Maximum 35% below 3 m green-up by landscape unit; maximum opening 40 ha; blocks average 10-15 ha.",
        "required_layer": "Landscape unit boundaries and harvested-area tracking",
        "local_status": "no assembled TSA 39 LU/harvest layer",
        "status": "deferred",
        "consequence": "No 35% adjacency or 40 ha opening constraint is applied.",
    },
    {
        "constraint": "Community watersheds",
        "dpkg_rule": "25 community watersheds; maximum 5% below 5 m green-up (1% per year).",
        "required_layer": "Community watershed polygons",
        "local_status": "no local TSA 39 community watershed payload",
        "status": "deferred",
        "consequence": "No community watershed constraint is applied.",
    },
    {
        "constraint": "Community interface",
        "dpkg_rule": "Maximum 25% below 5 m green-up on the THLB.",
        "required_layer": "Community interface zone polygons",
        "local_status": "no local TSA 39 community interface payload",
        "status": "deferred",
        "consequence": "No community interface constraint is applied.",
    },
    {
        "constraint": "Old-seral / OGMA",
        "dpkg_rule": "OGMAs approved for 8 of 25 landscape units; Table 26 old-seral retention for the six LUs without OGMAs (Bishop, Brem, Deserted, Narrows, Salmon Inlet, Toba).",
        "required_layer": "OGMA and old-seral classification",
        "local_status": "no local TSA 39 OGMA payload",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; OGMA/old-seral is not re-verified spatially.",
    },
    {
        "constraint": "Wildlife tree retention",
        "dpkg_rule": "7% default WTP allowance; BEC-specific weighted reductions 6.67-7.9%, reduced by 75% to 1.67-1.98% THLB area reduction.",
        "required_layer": "Wildlife tree patch polygons / BEC subzone mapping",
        "local_status": "no local TSA 39 WTP payload",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; the residual WTP area reduction is not re-verified.",
    },
    {
        "constraint": "Riparian and ESA spatial verification",
        "dpkg_rule": "3% stream riparian reserve; Tables 13-14 buffer widths; ESA reductions are part of the THLB netdown.",
        "required_layer": "Riparian and ESA polygons",
        "local_status": "netdown is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; the netdown is not re-verified spatially.",
    },
    {
        "constraint": "Wildlife habitat areas",
        "dpkg_rule": "Grizzly, marbled murrelet, Vananda Creek stickleback WHAs, and ungulate winter range; no harvest or salvage in specified areas.",
        "required_layer": "WHA and UWR polygons",
        "local_status": "no local TSA 39 wildlife payload",
        "status": "deferred",
        "consequence": "No WHA/UWR constraint is applied.",
    },
    {
        "constraint": "Helicopter operability verification",
        "dpkg_rule": "Heli-logging is employed; Table 21 gives historical performance but no fixed partition.",
        "required_layer": "Helicopter operability mapping",
        "local_status": "operability is embedded in the THLB; source mapping is not local",
        "status": "deferred",
        "consequence": "No helicopter volume target or spatial verification is applied.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Non-recoverable losses (NRL)",
        "dpkg_rule": "Table 22: 12,650 m3/yr average annual unsalvaged loss.",
        "status": "deferred",
        "consequence": "The 10-year harvest partition does not model growing stock, so NRL is not deducted.",
    },
    {
        "constraint": "Partial cutting / variable retention",
        "dpkg_rule": "Alternative silvicultural systems including partial cutting and retention are used, especially near communities.",
        "status": "deferred",
        "consequence": "No retention volume adjustment is applied.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Harvest profile priorities",
        "dpkg_rule": "Sensitivity tests include cedar ≥30%, fir ≥40%, and hemlock/balsam/spruce ≤25% of harvest; the base case does not impose them.",
        "status": "not modelled",
        "consequence": "The tactical plan is volume- and cost-driven, not species-profile constrained.",
    }
]

DATA_AVAILABILITY = {
    "tsa39_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "present (official calibrated model universe)",
    "vqo": "missing",
    "ogma": "missing",
    "riparian": "missing",
    "community_watershed": "missing",
    "community_interface": "missing",
    "wildlife_habitat": "missing",
    "ungulate_winter_range": "missing",
    "wildlife_tree_patches": "missing",
    "helicopter_operability": "missing (embedded in THLB)",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa39.constraint_register.v1",
        "tsa": "39",
        "tsa_name": "Sunshine Coast",
        "region": "Coast",
        "source": "Sunshine Coast TSA Data Package, July 2010",
        "principle": (
            "The official reconstructed THLB (222,894 ha) already embeds the "
            "land-base netdowns, including OGMA, riparian and wildlife tree "
            "patch reductions. Do not reapply them. Apply only constraints with "
            "a local payload and a clear tactical representation."
        ),
        "thlb": {
            "aflb_ha": 425_863,
            "thlb_ha": 222_894,
            "embedded": THLB_EMBEDDED,
        },
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_dead_partition",
            "note": "The 2010 DPKG has no live/dead AAC partition. The deciduous partition is modelled separately.",
        },
        "deciduous_partition": {
            "status": "applied_proxy",
            "dpkg_partition_m3": 98_000,
            "dpkg_aac_m3": 1_197_949,
            "current_aac_m3": 1_050_000,
            "target_m3_per_year": 85_900,
            "conifer_remainder_m3_per_year": 964_100,
            "method": "Proportional to the 2010 DPKG partition (98,000/1,197,949) applied to the current 1,050,000 m3 AAC.",
        },
        "conclusion": (
            "The TSA 39 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the AAC/live assumption, the 85,900 m3/yr "
            "deciduous partition proxy, option A mills, native TSR ages, the "
            "multi-mill route, and the 10-year FHOPS tactical plan. Visual, "
            "patch-size/adjacency, community watershed/interface, old-seral/"
            "OGMA, WTR, riparian/ESA, wildlife habitat/UWR and helicopter "
            "operability layers are deferred because the local payloads are "
            "missing. NRL and partial-cutting retention are deferred aspatial "
            "constraints."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = [
        "| Constraint | TSA 39 rule / value | Status | Evidence |",
        "|---|---|---|---|",
    ]
    for item in APPLIED:
        applied_rows.append(
            f"| {item['constraint']} | {item['value']} | **{item['status']}** | {item['evidence']} |"
        )
    spatial_rows = [
        "| Constraint | TSA 39 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in DEFERRED_SPATIAL:
        spatial_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **deferred** | {item['consequence']} |"
        )
    aspatial_rows = [
        "| Constraint | TSA 39 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in DEFERRED_ASPATIAL:
        aspatial_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **deferred** | {item['consequence']} |"
        )
    not_modelled_rows = [
        "| Constraint | TSA 39 rule / value | Status | Consequence |",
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
    md = f"""# TSA 39 constraint register — Sunshine Coast

Source: {register['source']}.

This register ports the TSA 23/29/30/31/38 constraint-stack method to TSA 39.
It separates constraints embedded in the official THLB, constraints applied
in the 10-year tactical build, spatial constraints deferred for missing local
payloads, and aspatial constraints not modelled.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## Deciduous partition

| Item | Value |
|---|---:|
| 2010 DPKG partition | {dp['dpkg_partition_m3']:,} m³ |
| 2010 DPKG AAC | {dp['dpkg_aac_m3']:,} m³ |
| Current AAC | {dp['current_aac_m3']:,} m³ |
| Current deciduous target | **{dp['target_m3_per_year']:,} m³/yr** |
| Conifer remainder | **{dp['conifer_remainder_m3_per_year']:,} m³/yr** |

Method: {dp['method']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 39 TSR instance | {DATA_AVAILABILITY['tsa39_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| Community watershed | {DATA_AVAILABILITY['community_watershed']} |
| Community interface | {DATA_AVAILABILITY['community_interface']} |
| Wildlife habitat | {DATA_AVAILABILITY['wildlife_habitat']} |
| Ungulate winter range | {DATA_AVAILABILITY['ungulate_winter_range']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| Helicopter operability | {DATA_AVAILABILITY['helicopter_operability']} |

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
