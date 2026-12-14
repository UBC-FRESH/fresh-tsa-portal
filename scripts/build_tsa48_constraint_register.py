#!/usr/bin/env python3
"""Build the TSA 48 (North Island) constraint register.

The North Island data package is the July 2020 TSR Data Package. The register
separates constraints embedded in the official THLB, constraints applied in
the TSA 48 tactical build, spatial constraints deferred for missing local
payloads, and aspatial constraints not modelled.

Outputs:
  runtime/industrial/tsa48_setup/constraint_register.json
  docs/TSA48_CONSTRAINTS.md
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa48_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA48_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Tenures not managed within the TSA AAC (TFLs, community forests, woodlots, First Nations woodland licences)",
    "Protected areas",
    "Non-forest types",
    "Environmentally sensitive areas (ESA)",
    "Areas considered inoperable",
    "Sites with low timber-growing potential",
    "Problem forest types (non-deciduous)",
    "Deciduous-leading stands (6,735 ha, 96% red alder)",
    "Roads, trails and landings",
    "Riparian reserves and management areas (21,532 ha gross / 9,155 ha THLB)",
    "Ungulate winter range (13,456 ha gross / 314 ha THLB)",
    "Old growth management areas: legal 18,608 ha; Section 8 non-legal 7,771 ha; licensee draft 21,449 ha",
    "Wildlife tree retention areas (existing mapped)",
]

APPLIED = [
    {
        "constraint": "AAC",
        "value": "Current AAC 1,096,000 m3/yr (2024 instance); the 2020 DPKG AAC is 1,248,100 m3/yr with no partitions.",
        "status": "applied",
        "evidence": "tsa48_tactical/summary.json",
    },
    {
        "constraint": "Mill set",
        "value": "BC-SAW-488 (Harmac), BC-SAW-1153, BC-SAW-711, BC-SAW-1706.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa48_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "20,000-block sample; FHOPS optimal. 10,960,000 m3 over 10 years at 1,096,000 m3/yr.",
        "status": "applied",
        "evidence": "tsa48_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Use the compiled-tsr TSR curves and native treatment ages; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "20,000 blocks, 3,001 component bridges (368.0 km), 3,823.5 km spurs, 4 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa48_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Old growth / OGMA / seral",
        "dpkg_rule": "Legal, Section 8 and draft OGMAs removed from THLB; NSOGO aspatial targets where no draft OGMA; VILUP SMZ mature+old 25-33%.",
        "required_layer": "OGMA and LU/BEC seral classification",
        "local_status": "OGMA is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; OGMA/seral is not re-verified spatially.",
    },
    {
        "constraint": "Visual quality objectives",
        "dpkg_rule": "Table 42 VQO assignment by planimetric view and VAC; VILUP scenic objectives.",
        "required_layer": "Visual landscape inventory / VQO polygons",
        "local_status": "no local TSA 48 VQO payload",
        "status": "deferred",
        "consequence": "No per-visual-polygon cap is applied.",
    },
    {
        "constraint": "Adjacency / green-up / patch size",
        "dpkg_rule": "Section 7.3.1 adjacency, green-up and patch-size distribution objectives.",
        "required_layer": "Landscape unit and green-up mapping",
        "local_status": "no assembled TSA 48 LU/harvest layer",
        "status": "deferred",
        "consequence": "No adjacency/green-up cap is applied.",
    },
    {
        "constraint": "Community watersheds / fisheries sensitive watersheds",
        "dpkg_rule": "Table 39 community watersheds; Table 40 fisheries sensitive watersheds with ECA limits.",
        "required_layer": "Community watershed and FSW boundaries",
        "local_status": "no local TSA 48 hydrology payload",
        "status": "deferred",
        "consequence": "No watershed/ECA constraint is applied.",
    },
    {
        "constraint": "Ungulate winter range / elk visual cover",
        "dpkg_rule": "UWR 13,456 ha gross / 314 ha THLB; Sayward elk visual cover constraints.",
        "required_layer": "UWR and elk visual cover polygons",
        "local_status": "UWR is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; UWR/elk is not re-verified spatially.",
    },
    {
        "constraint": "Wildlife tree retention",
        "dpkg_rule": "Minimum 3.5% per cutblock and 7% of annual cutblock area; VILUP SMZ targets; existing WTRAs 9,609 ha.",
        "required_layer": "WTRA polygons and landscape unit mapping",
        "local_status": "no local TSA 48 WTRA payload",
        "status": "deferred",
        "consequence": "No within-block WTR haircut is applied.",
    },
    {
        "constraint": "Riparian and ESA spatial verification",
        "dpkg_rule": "Riparian 21,532 ha gross / 9,155 ha THLB; ESA reductions are part of the THLB netdown.",
        "required_layer": "Riparian and ESA polygons",
        "local_status": "netdown is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; the netdown is not re-verified spatially.",
    },
    {
        "constraint": "Marbled murrelet / northern goshawk WHA",
        "dpkg_rule": "Additional WHAs and draft WHAs for marbled murrelet and northern goshawk.",
        "required_layer": "WHA polygons",
        "local_status": "no local TSA 48 WHA payload",
        "status": "deferred",
        "consequence": "No species-specific WHA constraint is applied.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Non-recoverable losses (NRL)",
        "dpkg_rule": "Table 44: 2,921 m3/yr average annual unsalvaged loss.",
        "status": "deferred",
        "consequence": "The 10-year harvest partition does not model growing stock, so NRL is not deducted.",
    },
    {
        "constraint": "Dead potential volume",
        "dpkg_rule": "Dead potential is not in the VDYP7 yield tables and is reported separately for the AAC decision.",
        "status": "deferred",
        "consequence": "No dead-potential recovery target or grade adjustment is applied.",
    },
    {
        "constraint": "Deciduous demand",
        "dpkg_rule": "Deciduous-leading stands are in the THLB (6,735 ha, 96% red alder); demand is limited but present.",
        "status": "deferred",
        "consequence": "The tactical plan uses one sawlog product and does not separate deciduous volume.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "District harvest-flow reporting",
        "dpkg_rule": "The DPKG will report harvest flow by district; no district partition is specified.",
        "status": "not modelled",
        "consequence": "No Strathcona/Kingcome district split is enforced.",
    }
]

DATA_AVAILABILITY = {
    "tsa48_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "present (official 68,120-row model universe)",
    "vqo": "missing",
    "ogma": "missing (embedded in THLB)",
    "riparian": "missing (embedded in THLB)",
    "uwh": "missing (embedded in THLB)",
    "wildlife_tree_patches": "missing",
    "community_watershed": "missing",
    "fsw": "missing",
    "wha": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa48.constraint_register.v1",
        "tsa": "48",
        "tsa_name": "North Island",
        "region": "Coast",
        "source": "North Island TSA Data Package, July 2020",
        "principle": (
            "The official reconstructed THLB (172,388 ha) already embeds the "
            "land-base netdowns, including OGMA, riparian, UWR, WTR and "
            "deciduous-leading inclusions. Do not reapply them. Apply only "
            "constraints with a local payload and a clear tactical "
            "representation."
        ),
        "thlb": {
            "aflb_ha": 522_557,
            "thlb_ha": 172_388,
            "embedded": THLB_EMBEDDED,
        },
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_dead_partition",
            "note": "The 2020 DPKG has no live/dead AAC partition; dead potential is reported separately.",
        },
        "partitions": {
            "current_aac_m3_per_year": 1_096_000,
            "dpkg_aac_m3_per_year": 1_248_100,
            "note": "The 2020 DPKG AAC has no partitions. The 2024 instance AAC is 1,096,000 m3/yr; the tactical plan uses the current AAC.",
        },
        "conclusion": (
            "The TSA 48 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the current AAC, the four-mill set, native "
            "TSR ages, the multi-mill route, and the 10-year FHOPS tactical "
            "plan. OGMA/seral, VQO, adjacency, community/FSW watersheds, UWR/"
            "elk, WTR, riparian/ESA and WHA layers are deferred because the "
            "local payloads are missing. NRL, dead potential and deciduous "
            "demand are deferred aspatial constraints."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = [
        "| Constraint | TSA 48 rule / value | Status | Evidence |",
        "|---|---|---|---|",
    ]
    for item in APPLIED:
        applied_rows.append(
            f"| {item['constraint']} | {item['value']} | **{item['status']}** | {item['evidence']} |"
        )
    spatial_rows = [
        "| Constraint | TSA 48 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in DEFERRED_SPATIAL:
        spatial_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **deferred** | {item['consequence']} |"
        )
    aspatial_rows = [
        "| Constraint | TSA 48 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in DEFERRED_ASPATIAL:
        aspatial_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **deferred** | {item['consequence']} |"
        )
    not_modelled_rows = [
        "| Constraint | TSA 48 rule / value | Status | Consequence |",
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
    md = f"""# TSA 48 constraint register — North Island

Source: {register['source']}.

This register ports the TSA 23/29/30/31/38/39/40/41/43/44/45 constraint-stack
method to TSA 48. It separates constraints embedded in the official THLB,
constraints applied in the 10-year tactical build, spatial constraints
deferred for missing local payloads, and aspatial constraints not modelled.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## AAC

| Item | Value |
|---|---:|
| Current AAC (2024 instance) | **{p['current_aac_m3_per_year']:,} m³/yr** |
| 2020 DPKG AAC | {p['dpkg_aac_m3_per_year']:,} m³/yr |
| Partitions | None |

{p['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 48 TSR instance | {DATA_AVAILABILITY['tsa48_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| UWR | {DATA_AVAILABILITY['uwh']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| Community watershed | {DATA_AVAILABILITY['community_watershed']} |
| FSW | {DATA_AVAILABILITY['fsw']} |
| WHA | {DATA_AVAILABILITY['wha']} |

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
