#!/usr/bin/env python3
"""Build the TSA 44 (Pacific) constraint register.

The Pacific data package is the August 2016 analysis report / 2017 TSR data
package. The register separates constraints embedded in the official THLB,
constraints applied in the TSA 44 tactical build (including the helicopter
partition proxy), spatial constraints deferred for missing local payloads, and
aspatial constraints not modelled.

Outputs:
  runtime/industrial/tsa44_setup/constraint_register.json
  docs/TSA44_CONSTRAINTS.md
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa44_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA44_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Land not administered by the Forest Service for timber supply",
    "Non-forest types",
    "Environmentally sensitive areas (ESA)",
    "Areas considered inoperable",
    "Sites with low timber-growing potential",
    "Unmerchantable forest types",
    "Deciduous-leading stands (non-merchantable)",
    "Roads, trails and landings",
    "Cultural heritage and cultural cedar areas",
    "Riparian management areas (5,616 ha gross / 28,313 ha CFLB)",
    "Ungulate winter range (18,777 ha gross / 25,395 ha CFLB)",
    "Marbled murrelet reserves (2,380 / 5,253 ha)",
    "Class 1 grizzly bear habitat / EBM (592 / 725 ha)",
    "Old growth management areas (30,832 / 43,881 ha)",
    "Preservation VQO areas (296 / 728 ha)",
    "Wildlife tree retention areas (9,003 / 13,126 ha)",
]

APPLIED = [
    {
        "constraint": "AAC and helicopter partition",
        "value": "AAC 845,286 m3/yr; helicopter partition 58,450 m3/yr; conventional remainder 786,836 m3/yr. 10-year total 8,452,860 m3.",
        "status": "applied_proxy",
        "evidence": "tsa44_tactical/summary.json",
    },
    {
        "constraint": "Mill set (option A)",
        "value": "BC-SAW-488 (Harmac), BC-SAW-1467, BC-SAW-905.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa44_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "13,064-block pool; FHOPS optimal. Conventional 7,868,360 m3 and helicopter 584,500 m3 over 10 years.",
        "status": "applied",
        "evidence": "tsa44_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Use the compiled-tsr TSR curves and native treatment ages; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "13,064 blocks, 323 component bridges (1,750.7 km), 4,619.7 km spurs, 3 real mills plus the helicopter partition.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa44_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Clayoquot Sound partition",
        "dpkg_rule": "1,769 ha THLB in Block 27; short-term 15,920 m3/yr, long-term 14,300 m3/yr.",
        "required_layer": "Clayoquot Sound partition boundary",
        "local_status": "no local Clayoquot partition layer",
        "status": "deferred",
        "consequence": "Clayoquot volume is carried in the conventional total; the spatial partition is not separately enforced.",
    },
    {
        "constraint": "Ecosystem Based Management partition",
        "dpkg_rule": "11,544 ha THLB in EBM areas, modelled separately; likely managed under a partition.",
        "required_layer": "EBM area boundary",
        "local_status": "no local EBM partition layer",
        "status": "deferred",
        "consequence": "EBM volume is carried in the conventional total; the spatial partition is not separately enforced.",
    },
    {
        "constraint": "Visual quality objectives",
        "dpkg_rule": "Table 33: R 1.1/3.0/5.0%, PR 5.1/10/15%, M 15.1/20/25%, MM 25.1/32.5/40% by VAC; Clayoquot SCO PR 40%/30%, R 20%, 6-8 m green-up.",
        "required_layer": "Visual landscape inventory / VQO polygons",
        "local_status": "no local TSA 44 VQO payload",
        "status": "deferred",
        "consequence": "No per-visual-polygon cap is applied.",
    },
    {
        "constraint": "Landscape green-up / adjacency",
        "dpkg_rule": "No more than 25% of THLB below 3 m green-up in each landscape unit; 1.3 m in EFZ.",
        "required_layer": "Landscape unit and EFZ mapping",
        "local_status": "no assembled TSA 44 LU/EFZ harvest layer",
        "status": "deferred",
        "consequence": "No 25% adjacency cap is applied.",
    },
    {
        "constraint": "Fisheries sensitive watersheds / community watersheds",
        "dpkg_rule": "FSW ECA limits; community watersheds 910.012 and 930.021 have designated annual harvest limits.",
        "required_layer": "FSW and community watershed boundaries",
        "local_status": "no local TSA 44 hydrology payload",
        "status": "deferred",
        "consequence": "No ECA or community watershed constraint is applied.",
    },
    {
        "constraint": "Ungulate winter range / marbled murrelet / grizzly",
        "dpkg_rule": "UWR 18,777 ha gross, marbled murrelet 2,380 ha, grizzly EBM 592 ha; no-harvest or retention management.",
        "required_layer": "UWR, murrelet and grizzly polygons",
        "local_status": "netdown is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; species habitat is not re-verified spatially.",
    },
    {
        "constraint": "Old growth / seral",
        "dpkg_rule": "OGMA 30,832 ha gross; mature+old seral targets in SMZs and old-seral targets for undeveloped watersheds.",
        "required_layer": "OGMA and seral classification",
        "local_status": "OGMA is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; seral/OGMA is not re-verified spatially.",
    },
    {
        "constraint": "Wildlife tree retention",
        "dpkg_rule": "WTR areas 9,003 ha gross / 13,126 ha CFLB; retention targets and a 10% future-yield reduction in high-retention areas.",
        "required_layer": "WTR polygons and retention mapping",
        "local_status": "no local TSA 44 WTR payload",
        "status": "deferred",
        "consequence": "No within-block WTR haircut is applied.",
    },
    {
        "constraint": "Riparian and ESA spatial verification",
        "dpkg_rule": "Riparian management areas 5,616 ha gross / 28,313 ha CFLB; ESA reductions are part of the THLB netdown.",
        "required_layer": "Riparian and ESA polygons",
        "local_status": "netdown is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; the netdown is not re-verified spatially.",
    },
    {
        "constraint": "Helicopter operability verification",
        "dpkg_rule": "Helicopter harvest areas 9,367 ha THLB; short-term 58,450 m3/yr; marginally economic.",
        "required_layer": "Helicopter operability polygon",
        "local_status": "no local TSA 44 helicopter operability layer; the plan uses a 9,367-ha species-based proxy",
        "status": "deferred",
        "consequence": "The helicopter partition is a volume/area proxy, not a spatial helicopter land base.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Non-recoverable losses (NRL)",
        "dpkg_rule": "Table 7: 18,057 m3/yr average annual unsalvaged loss.",
        "status": "deferred",
        "consequence": "The 10-year harvest partition does not model growing stock, so NRL is not deducted.",
    },
    {
        "constraint": "High-retention yield reduction",
        "dpkg_rule": "Future stand yield reduced by 10% where retention is higher than 7%.",
        "status": "deferred",
        "consequence": "No retention yield reduction is applied.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Cultural cedar supply",
        "dpkg_rule": "First Nations cultural cedar demand is tracked separately; no volume target is specified.",
        "status": "not modelled",
        "consequence": "No cultural cedar constraint is applied.",
    }
]

DATA_AVAILABILITY = {
    "tsa44_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "present (official 46,933-row model universe)",
    "vqo": "missing",
    "ogma": "missing (embedded in THLB)",
    "riparian": "missing (embedded in THLB)",
    "uwh": "missing (embedded in THLB)",
    "murrelet": "missing (embedded in THLB)",
    "grizzly": "missing (embedded in THLB)",
    "wildlife_tree_patches": "missing",
    "clayoquot_partition": "missing",
    "ebm_partition": "missing",
    "helicopter_operability": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa44.constraint_register.v1",
        "tsa": "44",
        "tsa_name": "Pacific",
        "region": "Coast",
        "source": "Pacific TSA Analysis Report / Data Package, August 2016 (2017 TSR)",
        "principle": (
            "The official reconstructed THLB (102,187 ha) already embeds the "
            "land-base netdowns, including UWR, marbled murrelet, grizzly, "
            "OGMA, riparian, WTR and deciduous-leading exclusions. Do not "
            "reapply them. Apply only constraints with a local payload and a "
            "clear tactical representation."
        ),
        "thlb": {
            "aflb_ha": 393_559,
            "thlb_ha": 102_187,
            "embedded": THLB_EMBEDDED,
        },
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_dead_partition",
            "note": "The 2016 analysis has no live/dead AAC partition; NRL is 18,057 m3/yr.",
        },
        "partitions": {
            "total_aac_m3_per_year": 845_286,
            "helicopter_m3_per_year": 58_450,
            "conventional_m3_per_year": 786_836,
            "clayoquot_short_term_m3_per_year": 15_920,
            "clayoquot_long_term_m3_per_year": 14_300,
            "ebm_ha": 11_544,
            "note": "The helicopter partition is applied as a 58,450 m3/yr proxy. Clayoquot and EBM are deferred; their volume is carried in the conventional total.",
        },
        "conclusion": (
            "The TSA 44 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the AAC/helicopter partition, option A "
            "mills, native TSR ages, the multi-mill route, and the 10-year "
            "FHOPS tactical plan. The Clayoquot and EBM partitions, visual, "
            "adjacency, hydrology, UWR/murrelet/grizzly, old growth/seral, "
            "WTR, riparian/ESA and helicopter operability layers are deferred "
            "because the local payloads are missing. NRL and the high-retention "
            "yield reduction are deferred aspatial constraints."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = [
        "| Constraint | TSA 44 rule / value | Status | Evidence |",
        "|---|---|---|---|",
    ]
    for item in APPLIED:
        applied_rows.append(
            f"| {item['constraint']} | {item['value']} | **{item['status']}** | {item['evidence']} |"
        )
    spatial_rows = [
        "| Constraint | TSA 44 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in DEFERRED_SPATIAL:
        spatial_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **deferred** | {item['consequence']} |"
        )
    aspatial_rows = [
        "| Constraint | TSA 44 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in DEFERRED_ASPATIAL:
        aspatial_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **deferred** | {item['consequence']} |"
        )
    not_modelled_rows = [
        "| Constraint | TSA 44 rule / value | Status | Consequence |",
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
    md = f"""# TSA 44 constraint register — Pacific

Source: {register['source']}.

This register ports the TSA 23/29/30/31/38/39/40/41/43 constraint-stack method
to TSA 44. It separates constraints embedded in the official THLB, constraints
applied in the 10-year tactical build, spatial constraints deferred for
missing local payloads, and aspatial constraints not modelled.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## AAC partitions

| Item | Value |
|---|---:|
| Total AAC | **{p['total_aac_m3_per_year']:,} m³/yr** |
| Helicopter partition | **{p['helicopter_m3_per_year']:,} m³/yr** |
| Conventional remainder | **{p['conventional_m3_per_year']:,} m³/yr** |
| Clayoquot short-term | {p['clayoquot_short_term_m3_per_year']:,} m³/yr (deferred) |
| Clayoquot long-term | {p['clayoquot_long_term_m3_per_year']:,} m³/yr (deferred) |
| EBM area | {p['ebm_ha']:,} ha (deferred) |

{p['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 44 TSR instance | {DATA_AVAILABILITY['tsa44_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| UWR | {DATA_AVAILABILITY['uwh']} |
| Marbled murrelet | {DATA_AVAILABILITY['murrelet']} |
| Grizzly | {DATA_AVAILABILITY['grizzly']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| Clayoquot partition | {DATA_AVAILABILITY['clayoquot_partition']} |
| EBM partition | {DATA_AVAILABILITY['ebm_partition']} |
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
