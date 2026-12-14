#!/usr/bin/env python3
"""Build the TSA 41 (Dawson Creek) constraint register.

The Dawson Creek data package is the September 2011 TSR Data Package. The
register separates constraints embedded in the official THLB, constraints
applied in the TSA 41 tactical build (including the small-pine and deciduous
partitions), spatial constraints deferred for missing local payloads, and
aspatial constraints not modelled.

Outputs:
  runtime/industrial/tsa41_setup/constraint_register.json
  docs/TSA41_CONSTRAINTS.md
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa41_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA41_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Land not administered by the Forest Service for timber supply",
    "Non-forest types",
    "Environmentally sensitive areas (ESA)",
    "Areas considered inoperable / geographically isolated",
    "Sites with low timber-growing potential",
    "Unmerchantable forest types and non-commercial deciduous species",
    "Roads, trails and landings",
    "Cultural heritage resources",
    "Riparian reserve and management zones (Table 7)",
    "Ungulate winter range (U-9-001 and U-9-002)",
    "Wildlife habitat areas",
    "Spatial old growth management areas",
    "Wildlife tree patches (mapped existing)",
]

APPLIED = [
    {
        "constraint": "AAC and partitions",
        "value": "AAC 1,791,846 m3/yr; small-diameter pine 100,000 m3/yr; deciduous 825,200 m3/yr; conifer remainder 866,646 m3/yr. 10-year total 17,918,460 m3.",
        "status": "applied_proxy",
        "evidence": "tsa41_tactical/summary.json",
    },
    {
        "constraint": "Mill set (option A)",
        "value": "BC-SAW-383, BC-SAW-609, BC-SAW-1171 (conifer) plus BC-OSB-382 (deciduous).",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa41_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "7,011-block pool; FHOPS optimal. Conifer 8,666,460 m3, deciduous 8,252,000 m3, small pine 1,000,000 m3.",
        "status": "applied",
        "evidence": "tsa41_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Use the compiled-tsr TSR curves and native treatment ages; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "7,011 blocks, 2,003 component bridges (733.8 km), 4,419 km spurs, 4 real mills plus the small-pine partition.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa41_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Visual quality objectives",
        "dpkg_rule": "Table 17: Preservation 1%, Retention 5%, Partial retention 10%, Modification 20%, Maximum modification 33%; 4.9 m green-up.",
        "required_layer": "2005-2006 visual landscape inventory / VQO polygons",
        "local_status": "no local TSA 41 VQO payload",
        "status": "deferred",
        "consequence": "No per-visual-polygon cap is applied.",
    },
    {
        "constraint": "Integrated resource management adjacency",
        "dpkg_rule": "Table 17: 33% maximum disturbance, 3 m green-up, THLB by landscape unit.",
        "required_layer": "Landscape unit boundaries and harvested-area tracking",
        "local_status": "no assembled TSA 41 LU/harvest layer",
        "status": "deferred",
        "consequence": "No IRM 33% adjacency cap is applied.",
    },
    {
        "constraint": "Ungulate winter range",
        "dpkg_rule": "U-9-001: 20% mature/old conifer with >=40% canopy in the polygon. U-9-002: 100% retention except Category A.",
        "required_layer": "UWR polygons",
        "local_status": "netdown is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; UWR is not re-verified spatially.",
    },
    {
        "constraint": "Grizzly bear early seral retention",
        "dpkg_rule": "Early seral forest cover requirements for priority grizzly habitat, based on the Biodiversity Guidebook intermediate BEO for NDT 1 and 2.",
        "required_layer": "Grizzly bear management zone",
        "local_status": "no local TSA 41 grizzly payload",
        "status": "deferred",
        "consequence": "No grizzly early-seral constraint is applied.",
    },
    {
        "constraint": "Old forest retention / OGMA",
        "dpkg_rule": "Spatial OGMA no-harvest; Table 18 old-forest retention 17-84% by NDU and patch-size distribution.",
        "required_layer": "OGMA and NDU classification",
        "local_status": "OGMA is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; old-forest retention is not re-verified spatially.",
    },
    {
        "constraint": "Wildlife tree patches",
        "dpkg_rule": "Table 19: total WTP 6-7% by landscape unit; 3-3.5% applied in the base case.",
        "required_layer": "Landscape unit and WTP mapping",
        "local_status": "no local TSA 41 WTP payload",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; the 50% WTP reduction is not re-verified.",
    },
    {
        "constraint": "Riparian and ESA spatial verification",
        "dpkg_rule": "Table 7 riparian buffers for streams, wetlands and lakes; ESA reductions are part of the THLB netdown.",
        "required_layer": "Riparian and ESA polygons",
        "local_status": "netdown is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; the netdown is not re-verified spatially.",
    },
    {
        "constraint": "Identified wildlife habitat",
        "dpkg_rule": "Bull trout, trumpeter swan, northern goshawk, fisher, grizzly, mountain goat and caribou habitat objectives.",
        "required_layer": "WHA and species habitat polygons",
        "local_status": "no local TSA 41 wildlife payload",
        "status": "deferred",
        "consequence": "No species-specific habitat constraint is applied.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Non-recoverable losses (NRL)",
        "dpkg_rule": "Table 15 annual unsalvaged losses by stand type (conifer, small pine, deciduous, mixed wood); MPB pine mortality is spatially reflected in the model.",
        "status": "deferred",
        "consequence": "The 10-year harvest partition does not model growing stock, so NRL is not deducted.",
    },
    {
        "constraint": "Pine harvest profile",
        "dpkg_rule": "For the next two decades, at least 70% of the conifer licensee harvest should be pine volume.",
        "status": "deferred",
        "consequence": "The tactical plan does not enforce a 70% pine share; the small-pine partition is the only pine-specific constraint applied.",
    },
    {
        "constraint": "Mixed-wood / variable retention",
        "dpkg_rule": "Mixed-wood stands contribute to conifer or deciduous depending on composition; shelterwood and variable retention are used in some stands.",
        "status": "deferred",
        "consequence": "The plan uses leading-species partitions and does not apply a retention volume adjustment.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "MPB dead-potential grade recovery",
        "dpkg_rule": "Dead potential grades are tracked separately for the AAC determination; the model harvests the deciduous and conifer profiles.",
        "status": "not modelled",
        "consequence": "No dead-potential grade recovery target is applied.",
    }
]

DATA_AVAILABILITY = {
    "tsa41_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "present (official 141,572-row model universe)",
    "vqo": "missing",
    "ogma": "missing",
    "riparian": "missing",
    "uwh": "missing (embedded in THLB)",
    "grizzly": "missing",
    "wildlife_tree_patches": "missing",
    "wildlife_habitat": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa41.constraint_register.v1",
        "tsa": "41",
        "tsa_name": "Dawson Creek",
        "region": "North",
        "source": "Dawson Creek TSA Data Package, September 2011",
        "principle": (
            "The official reconstructed THLB (758,335 ha) already embeds the "
            "land-base netdowns, including UWR, OGMA, riparian and WTP "
            "reductions. Do not reapply them. Apply only constraints with a "
            "local payload and a clear tactical representation."
        ),
        "thlb": {
            "aflb_ha": 1_598_262,
            "thlb_ha": 758_335,
            "embedded": THLB_EMBEDDED,
        },
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_dead_partition",
            "note": "The 2011 DPKG has no live/dead AAC partition; MPB dead-potential grades are tracked separately.",
        },
        "partitions": {
            "small_pine_m3_per_year": 100_000,
            "deciduous_m3_per_year": 825_200,
            "conifer_m3_per_year": 866_646,
            "total_m3_per_year": 1_791_846,
            "note": "Small pine is the DPKG partition. Deciduous is a proxy: 46.05% of the scheduled live volume applied to the AAC; conifer is the remainder.",
        },
        "conclusion": (
            "The TSA 41 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the AAC partitions (small pine, "
            "deciduous proxy, conifer), option A mills, native TSR ages, the "
            "multi-mill route, and the 10-year FHOPS tactical plan. Visual, "
            "IRM adjacency, UWR, grizzly, old forest/OGMA, WTP, riparian/ESA "
            "and identified wildlife habitat layers are deferred because the "
            "local payloads are missing. NRL, the 70% pine profile, and "
            "mixed-wood retention are deferred aspatial constraints."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = [
        "| Constraint | TSA 41 rule / value | Status | Evidence |",
        "|---|---|---|---|",
    ]
    for item in APPLIED:
        applied_rows.append(
            f"| {item['constraint']} | {item['value']} | **{item['status']}** | {item['evidence']} |"
        )
    spatial_rows = [
        "| Constraint | TSA 41 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in DEFERRED_SPATIAL:
        spatial_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **deferred** | {item['consequence']} |"
        )
    aspatial_rows = [
        "| Constraint | TSA 41 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in DEFERRED_ASPATIAL:
        aspatial_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **deferred** | {item['consequence']} |"
        )
    not_modelled_rows = [
        "| Constraint | TSA 41 rule / value | Status | Consequence |",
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
    md = f"""# TSA 41 constraint register — Dawson Creek

Source: {register['source']}.

This register ports the TSA 23/29/30/31/38/39/40 constraint-stack method to
TSA 41. It separates constraints embedded in the official THLB, constraints
applied in the 10-year tactical build, spatial constraints deferred for
missing local payloads, and aspatial constraints not modelled.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## Partitions

| Item | Value |
|---|---:|
| Small-diameter pine | **{p['small_pine_m3_per_year']:,} m³/yr** |
| Deciduous | **{p['deciduous_m3_per_year']:,} m³/yr** |
| Conifer remainder | **{p['conifer_m3_per_year']:,} m³/yr** |
| Total AAC | **{p['total_m3_per_year']:,} m³/yr** |

{p['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 41 TSR instance | {DATA_AVAILABILITY['tsa41_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| UWR | {DATA_AVAILABILITY['uwh']} |
| Grizzly | {DATA_AVAILABILITY['grizzly']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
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
