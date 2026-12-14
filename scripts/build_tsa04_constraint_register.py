#!/usr/bin/env python3
"""Build the TSA 04 (Cassiar) constraint register.

Source: Cassiar TSA Data Package, September 2013. The register separates
constraints embedded in the official THLB, constraints applied in the TSA 04
tactical build, spatial constraints deferred for missing local payloads, and
aspatial constraints not modelled.
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa04_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA04_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Tenures not managed within the TSA AAC",
    "Protected areas and conservancies",
    "Non-forest types",
    "Environmentally sensitive areas (ESA)",
    "Areas considered inoperable",
    "Sites with low timber-growing potential",
    "Problem forest types",
    "Deciduous-leading stands",
    "Roads, trails and landings",
    "Riparian reserve and management zones",
    "Wildlife habitat areas and ungulate winter range",
    "Old growth management areas",
    "Wildlife tree patches",
]

APPLIED = [
    {
        "constraint": "AAC",
        "value": "Current AAC 119,791 m3/yr (2020; Iskut supply block). The 2002 TSA AAC was 305,000 m3/yr with Iskut 120,000, Dease-Liard 150,000 and Atlin 32,000.",
        "status": "applied_iskut_block",
        "evidence": "tsa04_tactical/summary.json",
    },
    {
        "constraint": "Mill set",
        "value": "BC-SAW-1437 (Kitwanga) and BC-SAW-987 (Terrace).",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa04_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "2,394-block pool; FHOPS optimal. 1,197,910 m3 over 10 years at 119,791 m3/yr.",
        "status": "applied",
        "evidence": "tsa04_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Use the compiled-btc TSR curves and native treatment ages; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-btc/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "2,394 blocks, 115 component bridges (57.1 km), 7,575.2 km spurs, 2 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa04_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Geographic supply-block partitions",
        "dpkg_rule": "2002 AAC partitioned into Iskut 120,000, Dease-Liard 150,000 and Atlin 32,000 m3/yr; the Dease-Liard block was not apportioned.",
        "required_layer": "Supply-block boundaries and block membership",
        "local_status": "no supply-block membership for the tactical pool",
        "status": "deferred",
        "consequence": "The tactical plan covers the current 119,791 m3/yr Iskut-block AAC; the Dease-Liard and Atlin blocks are not modelled.",
    },
    {
        "constraint": "Pulp-quality stand partition / priority",
        "dpkg_rule": "Pulpwood stands in the Iskut blocks are included in the THLB; pulp is a secondary harvest priority, higher in Iskut-A than Iskut-B.",
        "required_layer": "Pulp-quality stand classification",
        "local_status": "no stand-quality attribute in the tactical dataset",
        "status": "deferred",
        "consequence": "The tactical plan uses one sawlog product and does not enforce a pulp partition or priority.",
    },
    {
        "constraint": "Visual quality objectives",
        "dpkg_rule": "Table 33: Preservation 0; Retention 1.1/3.0/5.0%; Partial retention 5.1/10/15%; Modification 15.1/20/25.1% by VAC.",
        "required_layer": "Visual sensitivity unit polygons",
        "local_status": "no local TSA 04 VQO payload",
        "status": "deferred",
        "consequence": "No per-VSU visual cap is applied.",
    },
    {
        "constraint": "Old seral and seral-stage distribution",
        "dpkg_rule": "Table 31 old-seral retention for all LUs except Dease-Liard; Table 32 seral targets for Dease-Liard.",
        "required_layer": "LU/BEC seral classification",
        "local_status": "no local TSA 04 seral payload",
        "status": "deferred",
        "consequence": "No seral constraint is applied.",
    },
    {
        "constraint": "Patch size distribution",
        "dpkg_rule": "Maximum 33% of THLB below 3 m by landscape unit and NDT, outside habitat/SMZ/VQO areas.",
        "required_layer": "Landscape unit, NDT and harvested-area tracking",
        "local_status": "no assembled TSA 04 LU/NDT layer",
        "status": "deferred",
        "consequence": "No patch-size/adjacency cap is applied.",
    },
    {
        "constraint": "Sensitive watersheds / critical grizzly habitat",
        "dpkg_rule": "Dease-Liard sensitive watersheds maximum 5% age <27 years; critical grizzly habitat minimum 30% >250 years and maximum 25% <3 m.",
        "required_layer": "Watershed and grizzly habitat polygons",
        "local_status": "no local TSA 04 watershed/wildlife payload",
        "status": "deferred",
        "consequence": "No watershed or grizzly constraint is applied.",
    },
    {
        "constraint": "Riparian, WTR and OGMA verification",
        "dpkg_rule": "Riparian, wildlife tree patch and OGMA reductions are part of the THLB netdown.",
        "required_layer": "Riparian, WTP and OGMA polygons",
        "local_status": "netdown is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; the netdown is not re-verified spatially.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Non-recoverable losses (NRL)",
        "dpkg_rule": "Table 28: average annual wildfire loss 41,546 m3/yr.",
        "status": "deferred",
        "consequence": "The 10-year harvest partition does not model growing stock, so NRL is not deducted.",
    },
    {
        "constraint": "Dead potential volume",
        "dpkg_rule": "Dead potential is not in the VDYP yield tables and is reported separately for the AAC decision.",
        "status": "deferred",
        "consequence": "No dead-potential recovery target or grade adjustment is applied.",
    },
    {
        "constraint": "Deciduous-leading stands",
        "dpkg_rule": "Deciduous-leading stands are excluded from the THLB.",
        "status": "deferred",
        "consequence": "The tactical plan uses one sawlog product and does not separate deciduous volume.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Sawlog/pulp harvest priority",
        "dpkg_rule": "Pulp stands are a secondary harvest priority in Iskut-A and lower priority in Iskut-B; sawlog remains primary.",
        "status": "not modelled",
        "consequence": "No sawlog/pulp priority sequence is enforced.",
    }
]

DATA_AVAILABILITY = {
    "tsa04_data_package": "present (04tsdp13.pdf and extracted text)",
    "tsa04_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "present (official 106,033-block model universe)",
    "vqo": "missing",
    "ogma": "missing (embedded in THLB)",
    "riparian": "missing (embedded in THLB)",
    "uwh": "missing (embedded in THLB)",
    "wildlife_tree_patches": "missing",
    "stand_quality": "missing",
    "supply_blocks": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa04.constraint_register.v1",
        "tsa": "04",
        "tsa_name": "Cassiar",
        "region": "North",
        "source": "Cassiar TSA Data Package, September 2013",
        "principle": (
            "The official reconstructed THLB (207,581 ha) already embeds the "
            "land-base netdowns, including OGMA, riparian, WHA/UWR, WTR and "
            "deciduous exclusions. Do not reapply them. Apply only constraints "
            "with a local payload and a clear tactical representation."
        ),
        "thlb": {"aflb_ha": 2_504_089, "thlb_ha": 207_581, "embedded": THLB_EMBEDDED},
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_dead_partition",
            "note": "The 2013 DPKG has no live/dead AAC partition; dead potential is separate.",
        },
        "partitions": {
            "current_aac_m3_per_year": 119_791,
            "tsa_aac_m3_per_year": 305_000,
            "iskut_m3_per_year": 120_000,
            "dease_liard_m3_per_year": 150_000,
            "atlin_m3_per_year": 32_000,
            "note": "The current 119,791 m3/yr AAC is modelled as the Iskut supply-block allocation. Dease-Liard and Atlin are not modelled.",
        },
        "conclusion": (
            "The TSA 04 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the Iskut-block AAC, the two-mill set, "
            "native TSR ages, the multi-mill route, and the 10-year FHOPS "
            "tactical plan. Supply-block partitions, pulp priority, VQO, seral, "
            "patch size, watersheds, grizzly, riparian/WTR/OGMA are deferred "
            "because the local payloads or membership are missing. NRL, dead "
            "potential and deciduous are deferred aspatial constraints."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = ["| Constraint | TSA 04 rule / value | Status | Evidence |", "|---|---|---|---|"]
    for x in APPLIED:
        applied_rows.append(f"| {x['constraint']} | {x['value']} | **{x['status']}** | {x['evidence']} |")
    spatial_rows = ["| Constraint | TSA 04 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_SPATIAL:
        spatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    aspatial_rows = ["| Constraint | TSA 04 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_ASPATIAL:
        aspatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    nm_rows = ["| Constraint | TSA 04 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in NOT_MODELLED:
        nm_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **not modelled** | {x['consequence']} |")
    embedded_rows = ["| Embedded THLB netdown |", "|---|"] + [f"| {x} |" for x in THLB_EMBEDDED]
    p = register["partitions"]
    md = f"""# TSA 04 constraint register — Cassiar

Source: {register['source']}.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## AAC partitions

| Item | Value |
|---|---:|
| Current AAC | **{p['current_aac_m3_per_year']:,} m³/yr** |
| 2002 TSA AAC | {p['tsa_aac_m3_per_year']:,} m³/yr |
| Iskut | {p['iskut_m3_per_year']:,} m³/yr |
| Dease-Liard | {p['dease_liard_m3_per_year']:,} m³/yr |
| Atlin | {p['atlin_m3_per_year']:,} m³/yr |

{p['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 04 data package | {DATA_AVAILABILITY['tsa04_data_package']} |
| TSA 04 TSR instance | {DATA_AVAILABILITY['tsa04_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| UWR / WHA | {DATA_AVAILABILITY['uwh']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| Stand quality | {DATA_AVAILABILITY['stand_quality']} |
| Supply blocks | {DATA_AVAILABILITY['supply_blocks']} |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

{chr(10).join(aspatial_rows)}

## Not modelled

{chr(10).join(nm_rows)}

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
