#!/usr/bin/env python3
"""Build the TSA 01 (Arrow) constraint register.

Sources: Arrow TSA Data Package, April 2016; Arrow TSA AAC Rationale,
November 2017. The register separates constraints embedded in the official
THLB, constraints applied in the TSA 01 tactical build, spatial constraints
deferred for missing local payloads, and aspatial constraints not modelled.

Outputs:
  runtime/industrial/tsa01_setup/constraint_register.json
  docs/TSA01_CONSTRAINTS.md
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa01_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA01_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Tenures not managed within the TSA AAC",
    "Protected areas (including Valhalla Provincial Park)",
    "Non-forest types",
    "Environmentally sensitive areas (ESA)",
    "Areas considered inoperable",
    "Sites with low timber-growing potential",
    "Problem forest types",
    "Deciduous-leading stands over 40 years of age",
    "Roads, trails and landings",
    "Riparian reserve and management zones (Table 16)",
    "Ungulate winter range and mountain caribou no-harvest areas",
    "Grizzly bear wildlife habitat areas",
    "Old growth management areas (non-legal provincial layer)",
    "Wildlife tree patches (5% area reduction)",
]

APPLIED = [
    {
        "constraint": "AAC",
        "value": "AAC 500,000 m3/yr (November 2017 determination); no partitions.",
        "status": "applied",
        "evidence": "tsa01_tactical/summary.json",
    },
    {
        "constraint": "Mill set",
        "value": "BC-SAW-1383, BC-SAW-920, BC-PAP-957.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa01_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "10,416-block pool; FHOPS optimal. 5,000,000 m3 over 10 years at 500,000 m3/yr.",
        "status": "applied",
        "evidence": "tsa01_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Use the compiled-btc TSR curves and native treatment ages; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-btc/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "10,416 blocks, 482 component bridges (156.9 km), 3,579.1 km spurs, 3 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa01_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Cutblock adjacency / patch size",
        "dpkg_rule": "Maximum 33% of THLB below 2.5 m by landscape unit; 40 ha maximum block size.",
        "required_layer": "Landscape unit and harvested-area tracking",
        "local_status": "no assembled TSA 01 LU/harvest layer",
        "status": "deferred",
        "consequence": "No 33% adjacency cap is applied.",
    },
    {
        "constraint": "Community / domestic watersheds",
        "dpkg_rule": "Maximum 30% of CFLB below 6 m in each community/domestic watershed.",
        "required_layer": "Community and domestic watershed polygons",
        "local_status": "no local TSA 01 watershed payload",
        "status": "deferred",
        "consequence": "No watershed/ECA constraint is applied.",
    },
    {
        "constraint": "Visual quality objectives",
        "dpkg_rule": "Table 23: Retention 2/3/4%, Partial retention 6.7/10/13.3%, Modification 16.7/20/23.3% by VAC; VEG by slope (Table 24).",
        "required_layer": "Visual landscape inventory / VQO polygons",
        "local_status": "no local TSA 01 VQO payload",
        "status": "deferred",
        "consequence": "No per-visual-polygon cap is applied.",
    },
    {
        "constraint": "Old / mature seral and connectivity",
        "dpkg_rule": "Table 25 old- and mature-seral requirements by LU/BEC/NDT/BEO; ecosystem connectivity corridor targets.",
        "required_layer": "LU/BEC/NDT/BEO classification and OGMA polygons",
        "local_status": "OGMA is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; seral/connectivity is not re-verified spatially.",
    },
    {
        "constraint": "Ungulate winter range / mountain caribou / grizzly",
        "dpkg_rule": "UWR forest cover objectives (Table 22); mountain caribou no-harvest areas; grizzly WHA no harvest.",
        "required_layer": "UWR, caribou and grizzly WHA polygons",
        "local_status": "netdown is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; wildlife habitat is not re-verified spatially.",
    },
    {
        "constraint": "Wildlife tree patches",
        "dpkg_rule": "Default 3.5% per block and 7% annual; modelled as a 5% area reduction.",
        "required_layer": "WTP polygons and landscape unit mapping",
        "local_status": "no local TSA 01 WTP payload",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; the 5% WTP reduction is not re-verified.",
    },
    {
        "constraint": "Riparian and ESA spatial verification",
        "dpkg_rule": "Table 16 riparian reserve/management-zone buffers; ESA reductions are part of the THLB netdown.",
        "required_layer": "Riparian and ESA polygons",
        "local_status": "netdown is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; the netdown is not re-verified spatially.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Non-recoverable losses (NRL)",
        "dpkg_rule": "Table 18: 35,449 m3/yr average annual unsalvaged loss.",
        "status": "deferred",
        "consequence": "The 10-year harvest partition does not model growing stock, so NRL is not deducted.",
    },
    {
        "constraint": "Dead potential volume",
        "dpkg_rule": "Dead potential grades are reported separately and are not in the yield tables.",
        "status": "deferred",
        "consequence": "No dead-potential recovery target or grade adjustment is applied.",
    },
    {
        "constraint": "Mixed deciduous",
        "dpkg_rule": "Deciduous species in mixed stands are not typically utilized; deciduous-leading stands over 40 years are netted out.",
        "status": "deferred",
        "consequence": "The tactical plan uses one sawlog product and does not separate deciduous volume.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Steep-slope partition",
        "dpkg_rule": "The 2017 rationale considered but did not establish a steep-slope partition.",
        "status": "not modelled",
        "consequence": "No steep-slope partition is applied.",
    }
]

DATA_AVAILABILITY = {
    "tsa01_data_package": "present (01tsdp16.pdf and extracted text)",
    "tsa01_aac_rationale": "present (arrow_tsa_rationale_2017.pdf and extracted text)",
    "tsa01_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "present (official 51,396-row model universe)",
    "vqo": "missing",
    "ogma": "missing (embedded in THLB)",
    "riparian": "missing (embedded in THLB)",
    "uwh": "missing (embedded in THLB)",
    "wildlife_tree_patches": "missing",
    "community_watershed": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa01.constraint_register.v1",
        "tsa": "01",
        "tsa_name": "Arrow",
        "region": "South",
        "source": "Arrow TSA Data Package, April 2016; Arrow TSA AAC Rationale, November 2017",
        "principle": (
            "The official reconstructed THLB (186,466 ha) already embeds the "
            "land-base netdowns, including OGMA, riparian, UWR/caribou, grizzly "
            "WHA, WTP and deciduous-leading exclusions. Do not reapply them. "
            "Apply only constraints with a local payload and a clear tactical "
            "representation."
        ),
        "thlb": {
            "aflb_ha": 501_246,
            "thlb_ha": 186_466,
            "embedded": THLB_EMBEDDED,
        },
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_dead_partition",
            "note": "The 2017 AAC has no live/dead partition; dead potential is reported separately.",
        },
        "partitions": {
            "aac_m3_per_year": 500_000,
            "note": "No partitions. A steep-slope partition was considered but not established.",
        },
        "conclusion": (
            "The TSA 01 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the AAC, the three-mill set, native TSR "
            "ages, the multi-mill route, and the 10-year FHOPS tactical plan. "
            "Adjacency, community watersheds, VQO, old/mature seral, UWR/"
            "caribou/grizzly, WTP and riparian/ESA layers are deferred because "
            "the local payloads are missing. NRL, dead potential, mixed "
            "deciduous and the steep-slope partition are deferred or not "
            "modelled."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = [
        "| Constraint | TSA 01 rule / value | Status | Evidence |",
        "|---|---|---|---|",
    ]
    for item in APPLIED:
        applied_rows.append(
            f"| {item['constraint']} | {item['value']} | **{item['status']}** | {item['evidence']} |"
        )
    spatial_rows = [
        "| Constraint | TSA 01 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in DEFERRED_SPATIAL:
        spatial_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **deferred** | {item['consequence']} |"
        )
    aspatial_rows = [
        "| Constraint | TSA 01 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in DEFERRED_ASPATIAL:
        aspatial_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **deferred** | {item['consequence']} |"
        )
    not_modelled_rows = [
        "| Constraint | TSA 01 rule / value | Status | Consequence |",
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
    md = f"""# TSA 01 constraint register — Arrow

Source: {register['source']}.

This register ports the TSA 23/29/30/31/38/39/40/41/43/44/45/48 constraint-stack
method to TSA 01. It separates constraints embedded in the official THLB,
constraints applied in the 10-year tactical build, spatial constraints
deferred for missing local payloads, and aspatial constraints not modelled.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## AAC

| Item | Value |
|---|---:|
| AAC | **{p['aac_m3_per_year']:,} m³/yr** |
| Partitions | None |

{p['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 01 data package | {DATA_AVAILABILITY['tsa01_data_package']} |
| TSA 01 AAC rationale | {DATA_AVAILABILITY['tsa01_aac_rationale']} |
| TSA 01 TSR instance | {DATA_AVAILABILITY['tsa01_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| UWR | {DATA_AVAILABILITY['uwh']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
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
