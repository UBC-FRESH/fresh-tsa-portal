#!/usr/bin/env python3
"""Build the TSA 43 (Nass) constraint register.

The Nass data package is the November 2019 TSR Data Package. The register
separates constraints embedded in the official THLB, constraints applied in
the TSA 43 tactical build (accessible conifer only), spatial constraints
deferred for missing local payloads, and aspatial constraints not modelled.

Outputs:
  runtime/industrial/tsa43_setup/constraint_register.json
  docs/TSA43_CONSTRAINTS.md
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa43_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA43_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Land not administered by the Forest Service for timber supply",
    "Non-forest types",
    "Environmentally sensitive areas (ESA)",
    "Areas considered inoperable / no road access",
    "Sites with low timber-growing potential",
    "Unmerchantable forest types",
    "Deciduous-leading stands",
    "Roads, trails and landings",
    "Cultural heritage / archaeological sites",
    "Riparian reserve and management zones (Table 18)",
    "Ungulate winter range (mountain goat U-6-002, moose U-6-018)",
    "Grizzly bear wildlife habitat area 6-282",
    "Old growth management areas (Table 15)",
    "Wildlife tree retention areas",
    "Community watershed (Kas Mintl Am Hawak)",
    "Growth and yield permanent sample plots",
]

APPLIED = [
    {
        "constraint": "AAC and accessible partition",
        "value": "Total AAC 865,000 m3/yr, including a 200,000 m3/yr Upper Nass partition. The Upper Nass partition is deferred (no road access); the plan covers the accessible 665,000 m3/yr.",
        "status": "applied_accessible_only",
        "evidence": "tsa43_tactical/summary.json",
    },
    {
        "constraint": "Deciduous exclusion",
        "value": "Deciduous-leading stands are excluded from the THLB per the DPKG; the tactical pool is conifer-leading only.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa43_tactical/candidate_blocks.csv",
    },
    {
        "constraint": "Mill set (option A)",
        "value": "BC-SAW-1437 (Kitwanga) and BC-SAW-987 (Terrace).",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa43_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "1,676-block conifer pool; FHOPS optimal. 6,650,000 m3 over 10 years at 665,000 m3/yr.",
        "status": "applied",
        "evidence": "tsa43_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Use the compiled-tsr TSR curves and native treatment ages; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "1,676 blocks, 108 component bridges (23.7 km), 2,023 km spurs, 2 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa43_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Upper Nass partition access",
        "dpkg_rule": "200,000 m3/yr partition attributable to the Upper Nass portion; no road access and access development has been historically prohibitive.",
        "required_layer": "Upper Nass partition boundary and access plan",
        "local_status": "no spatial partition/access layer local",
        "status": "deferred",
        "consequence": "The 200,000 m3/yr Upper Nass partition is not included in the tactical plan; only the accessible 665,000 m3/yr is covered.",
    },
    {
        "constraint": "Visual quality objectives",
        "dpkg_rule": "Table 29: Preservation 0-1%, Retention 1.1-5%, Partial retention 5.1-15%, Modification 15.1-25% by VAC; visually effective green-up by slope.",
        "required_layer": "Visual landscape inventory / VQO polygons",
        "local_status": "no local TSA 43 VQO payload",
        "status": "deferred",
        "consequence": "No per-visual-polygon cap is applied.",
    },
    {
        "constraint": "Adjacency / patch size",
        "dpkg_rule": "Maximum 35% of THLB below 3 m height within a landscape unit and BEC subzone; three-pass harvest system.",
        "required_layer": "Landscape unit and BEC subzone mapping",
        "local_status": "no assembled TSA 43 LU/BEC harvest layer",
        "status": "deferred",
        "consequence": "No 35% adjacency cap is applied.",
    },
    {
        "constraint": "Hydrologic stability / ECA",
        "dpkg_rule": "Table 24: maximum ECA thresholds 20-35% for Schedule B watersheds.",
        "required_layer": "Schedule B watershed boundaries",
        "local_status": "no local TSA 43 hydrology payload",
        "status": "deferred",
        "consequence": "No ECA constraint is applied.",
    },
    {
        "constraint": "Ungulate winter range",
        "dpkg_rule": "Mountain goat U-6-002: 71,355 ha no harvest; moose U-6-018: 9,701 ha no harvest forage, 38,144 ha retain 30% mature+old canopy.",
        "required_layer": "UWR polygons",
        "local_status": "netdown is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; UWR is not re-verified spatially.",
    },
    {
        "constraint": "Grizzly bear WHA",
        "dpkg_rule": "Grizzly bear WHA 6-282, 60,589 ha.",
        "required_layer": "WHA polygons",
        "local_status": "no local TSA 43 WHA payload",
        "status": "deferred",
        "consequence": "No grizzly WHA constraint is applied.",
    },
    {
        "constraint": "Old growth / seral",
        "dpkg_rule": "OGMA 34,739 ha excluded; Table 14 seral stage requirements by NDT/BEO.",
        "required_layer": "OGMA and NDU/BEO classification",
        "local_status": "OGMA is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; seral/OGMA is not re-verified spatially.",
    },
    {
        "constraint": "Wildlife tree retention",
        "dpkg_rule": "Minimum 3.5% retention per block and 7% of the annual cutblock area; WTR reserve 971 ha.",
        "required_layer": "WTR polygons / landscape unit mapping",
        "local_status": "no local TSA 43 WTR payload",
        "status": "deferred",
        "consequence": "No within-block WTR haircut is applied.",
    },
    {
        "constraint": "Riparian and ESA spatial verification",
        "dpkg_rule": "Table 18 riparian reserve/management-zone reductions (32,375 ha); ESA reductions are part of the THLB netdown.",
        "required_layer": "Riparian and ESA polygons",
        "local_status": "netdown is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; the netdown is not re-verified spatially.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Non-recoverable losses (NRL)",
        "dpkg_rule": "Table 29: 6,284 m3/yr average annual unsalvaged loss.",
        "status": "deferred",
        "consequence": "The 10-year harvest partition does not model growing stock, so NRL is not deducted.",
    },
    {
        "constraint": "Mixed deciduous reduction",
        "dpkg_rule": "Proportionate reduction in the volume table for the deciduous component of conifer-leading stands that is not expected to be utilized.",
        "status": "deferred",
        "consequence": "The plan uses conifer-leading blocks only; mixed-wood deciduous volume is not separately reduced.",
    },
    {
        "constraint": "Dead potential volume",
        "dpkg_rule": "Average 9.8% dead potential volume; growth and yield models do not incorporate dead tree volumes.",
        "status": "deferred",
        "consequence": "No dead-potential recovery target or grade adjustment is applied.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Pine mushroom habitat",
        "dpkg_rule": "Pine mushroom habitat areas are tracked; the DPKG notes operational considerations.",
        "status": "not modelled",
        "consequence": "No pine mushroom constraint is applied.",
    }
]

DATA_AVAILABILITY = {
    "tsa43_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "present (official 28,038-row model universe)",
    "vqo": "missing",
    "ogma": "missing (embedded in THLB)",
    "riparian": "missing (embedded in THLB)",
    "uwh": "missing (embedded in THLB)",
    "grizzly": "missing",
    "wildlife_tree_patches": "missing",
    "upper_nass_partition": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa43.constraint_register.v1",
        "tsa": "43",
        "tsa_name": "Nass",
        "region": "North",
        "source": "Nass TSA Data Package, November 2019",
        "principle": (
            "The official reconstructed THLB (189,174 ha) already embeds the "
            "land-base netdowns, including OGMA, UWR, riparian, WTR and "
            "deciduous-leading exclusions. Do not reapply them. Apply only "
            "constraints with a local payload and a clear tactical "
            "representation."
        ),
        "thlb": {
            "aflb_ha": 639_368,
            "thlb_ha": 189_174,
            "embedded": THLB_EMBEDDED,
        },
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_dead_partition",
            "note": "The 2019 DPKG has no live/dead AAC partition; the average dead potential is 9.8% and is not in the growth and yield models.",
        },
        "partitions": {
            "total_aac_m3_per_year": 865_000,
            "upper_nass_partition_m3_per_year": 200_000,
            "accessible_aac_m3_per_year": 665_000,
            "note": "The Upper Nass 200,000 m3/yr partition is deferred because there is no road access and the cost of developing access has been prohibitive. The tactical plan covers the accessible 665,000 m3/yr.",
        },
        "conclusion": (
            "The TSA 43 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the accessible AAC, deciduous exclusion, "
            "option A mills, native TSR ages, the multi-mill route, and the "
            "10-year FHOPS tactical plan. The Upper Nass partition, visual, "
            "adjacency, hydrology/ECA, UWR, grizzly, old growth/seral, WTR and "
            "riparian/ESA layers are deferred because the local payloads are "
            "missing or access is unavailable. NRL, mixed deciduous and dead "
            "potential are deferred aspatial constraints."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = [
        "| Constraint | TSA 43 rule / value | Status | Evidence |",
        "|---|---|---|---|",
    ]
    for item in APPLIED:
        applied_rows.append(
            f"| {item['constraint']} | {item['value']} | **{item['status']}** | {item['evidence']} |"
        )
    spatial_rows = [
        "| Constraint | TSA 43 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in DEFERRED_SPATIAL:
        spatial_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **deferred** | {item['consequence']} |"
        )
    aspatial_rows = [
        "| Constraint | TSA 43 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in DEFERRED_ASPATIAL:
        aspatial_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **deferred** | {item['consequence']} |"
        )
    not_modelled_rows = [
        "| Constraint | TSA 43 rule / value | Status | Consequence |",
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
    md = f"""# TSA 43 constraint register — Nass

Source: {register['source']}.

This register ports the TSA 23/29/30/31/38/39/40/41 constraint-stack method to
TSA 43. It separates constraints embedded in the official THLB, constraints
applied in the 10-year tactical build, spatial constraints deferred for
missing local payloads or access, and aspatial constraints not modelled.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## AAC partitions

| Item | Value |
|---|---:|
| Total AAC | **{p['total_aac_m3_per_year']:,} m³/yr** |
| Upper Nass partition | **{p['upper_nass_partition_m3_per_year']:,} m³/yr** |
| Accessible AAC | **{p['accessible_aac_m3_per_year']:,} m³/yr** |

{p['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 43 TSR instance | {DATA_AVAILABILITY['tsa43_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| UWR | {DATA_AVAILABILITY['uwh']} |
| Grizzly | {DATA_AVAILABILITY['grizzly']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| Upper Nass partition | {DATA_AVAILABILITY['upper_nass_partition']} |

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
