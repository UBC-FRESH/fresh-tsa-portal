#!/usr/bin/env python3
"""Build the TSA 07 (Golden) constraint register.

Sources: Golden TSA Data Package, November 2008; Golden TSA AAC Rationale,
June 2010. The register separates constraints embedded in the official THLB,
constraints applied in the TSA 07 tactical build, spatial constraints deferred
for missing local payloads, and aspatial constraints not modelled.
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa07_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA07_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Tenures not managed within the TSA AAC",
    "Protected areas",
    "Non-forest types",
    "Environmentally sensitive areas (ESA)",
    "Areas considered inoperable",
    "Sites with low timber-growing potential",
    "Problem forest types",
    "Deciduous-leading stands and deciduous volume",
    "Roads, trails and landings",
    "Riparian reserve and management zones (5,194 ha THLB)",
    "Caribou HLPO/SARCO no-harvest areas (23,529 ha gross / 8,348 ha THLB)",
    "Old growth and mature-plus-old management areas (9,910 ha)",
    "Wildlife tree retention areas (1,543 ha)",
    "Ungulate winter range",
]

APPLIED = [
    {
        "constraint": "AAC",
        "value": "AAC 485,000 m3/yr (June 2010 determination); no partitions.",
        "status": "applied",
        "evidence": "tsa07_tactical/summary.json",
    },
    {
        "constraint": "Mill set",
        "value": "BC-PLY-1690 (Golden), BC-SAW-1704 (Revelstoke), BC-SAW-163 (Golden).",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa07_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "13,973-block pool; FHOPS optimal. 4,850,000 m3 over 10 years at 485,000 m3/yr.",
        "status": "applied",
        "evidence": "tsa07_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Use the compiled-reconstructed TSR curves and native treatment ages; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-reconstructed/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "13,973 blocks, 229 component bridges (51.8 km), 10,598.5 km spurs, 3 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa07_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Visual quality objectives",
        "dpkg_rule": "Table 49 maximum planimetric disturbance by VQO; Table 50 visually effective green-up by slope; Table 51 area-weighted VEG by LU/VQO.",
        "required_layer": "Visual landscape inventory / VQO polygons",
        "local_status": "no local TSA 07 VQO payload",
        "status": "deferred",
        "consequence": "No per-visual-polygon cap is applied.",
    },
    {
        "constraint": "Green-up, adjacency and patch size",
        "dpkg_rule": "Table 48 green-up requirements by management zone; KBLUP adjacency and patch-size objectives.",
        "required_layer": "Management zone and harvested-area tracking",
        "local_status": "no assembled TSA 07 management-zone/harvest layer",
        "status": "deferred",
        "consequence": "No green-up/adjacency cap is applied.",
    },
    {
        "constraint": "Old seral and mature-plus-old seral",
        "dpkg_rule": "OGMA and MOGMA no-harvest areas; old-seral and mature-plus-old targets by LU/BEC.",
        "required_layer": "OGMA/MOGMA and LU/BEC seral classification",
        "local_status": "OGMA/MOGMA is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; seral targets are not re-verified spatially.",
    },
    {
        "constraint": "Caribou HLPO/SARCO habitat",
        "dpkg_rule": "Caribou HLPO and SARCO areas are no-harvest; 23,529 ha gross / 8,348 ha THLB.",
        "required_layer": "Caribou HLPO/SARCO polygons",
        "local_status": "netdown is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; caribou habitat is not re-verified spatially.",
    },
    {
        "constraint": "Riparian and WTR",
        "dpkg_rule": "Riparian reserve/management-zone buffers; wildlife tree retention areas 1,543 ha.",
        "required_layer": "Riparian and WTP polygons",
        "local_status": "netdown is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; riparian/WTR is not re-verified spatially.",
    },
    {
        "constraint": "Ungulate winter range",
        "dpkg_rule": "Table 52 ungulate winter range requirements.",
        "required_layer": "UWR polygons",
        "local_status": "no local TSA 07 UWR payload",
        "status": "deferred",
        "consequence": "No UWR forest-cover constraint is applied.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Non-recoverable losses (NRL)",
        "dpkg_rule": "Table 45: 7,627 m3/yr average annual unsalvaged loss.",
        "status": "deferred",
        "consequence": "The 10-year harvest partition does not model growing stock, so NRL is not deducted.",
    },
    {
        "constraint": "Dead potential volume",
        "dpkg_rule": "Dead potential is not in the VDYP yield tables and is reported separately.",
        "status": "deferred",
        "consequence": "No dead-potential recovery target or grade adjustment is applied.",
    },
    {
        "constraint": "Deciduous-leading stands",
        "dpkg_rule": "Deciduous-leading stands are excluded from the THLB; deciduous volume is netted out of conifer-leading stands.",
        "status": "deferred",
        "consequence": "The tactical plan uses one sawlog product and does not separate deciduous volume.",
    },
]

NOT_MODELLED = []

DATA_AVAILABILITY = {
    "tsa07_data_package": "present (Golden_TSR4_Data_Pack_Nov22_2008.pdf and extracted text)",
    "tsa07_aac_rationale": "present (07ts10ra.pdf and extracted text)",
    "tsa07_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "present (official 67,528-block model universe)",
    "vqo": "missing",
    "ogma": "missing (embedded in THLB)",
    "riparian": "missing (embedded in THLB)",
    "uwh": "missing",
    "wildlife_tree_patches": "missing",
    "caribou": "missing (embedded in THLB)",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa07.constraint_register.v1",
        "tsa": "07",
        "tsa_name": "Golden",
        "region": "South",
        "source": "Golden TSA Data Package, November 2008; Golden TSA AAC Rationale, June 2010",
        "principle": (
            "The official reconstructed THLB (141,530 ha) already embeds the "
            "land-base netdowns, including OGMA/MOGMA, caribou, riparian, WTR, "
            "UWR and deciduous exclusions. Do not reapply them. Apply only "
            "constraints with a local payload and a clear tactical "
            "representation."
        ),
        "thlb": {"aflb_ha": 432_677, "thlb_ha": 141_530, "embedded": THLB_EMBEDDED},
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_dead_partition",
            "note": "The 2010 AAC has no live/dead partition; dead potential is separate.",
        },
        "partitions": {
            "aac_m3_per_year": 485_000,
            "note": "No partitions. The MPB salvage uplift (up to 20%) is not a partition.",
        },
        "conclusion": (
            "The TSA 07 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the AAC, the three-mill set, native TSR "
            "ages, the multi-mill route, and the 10-year FHOPS tactical plan. "
            "VQO, green-up/adjacency, old/mature seral, caribou, riparian/WTR "
            "and UWR layers are deferred because the local payloads are "
            "missing. NRL, dead potential and deciduous are deferred aspatial "
            "constraints."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = ["| Constraint | TSA 07 rule / value | Status | Evidence |", "|---|---|---|---|"]
    for x in APPLIED:
        applied_rows.append(f"| {x['constraint']} | {x['value']} | **{x['status']}** | {x['evidence']} |")
    spatial_rows = ["| Constraint | TSA 07 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_SPATIAL:
        spatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    aspatial_rows = ["| Constraint | TSA 07 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_ASPATIAL:
        aspatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    embedded_rows = ["| Embedded THLB netdown |", "|---|"] + [f"| {x} |" for x in THLB_EMBEDDED]
    p = register["partitions"]
    md = f"""# TSA 07 constraint register — Golden

Source: {register['source']}.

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
| TSA 07 data package | {DATA_AVAILABILITY['tsa07_data_package']} |
| TSA 07 AAC rationale | {DATA_AVAILABILITY['tsa07_aac_rationale']} |
| TSA 07 TSR instance | {DATA_AVAILABILITY['tsa07_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| UWR | {DATA_AVAILABILITY['uwh']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| Caribou | {DATA_AVAILABILITY['caribou']} |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

{chr(10).join(aspatial_rows)}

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
