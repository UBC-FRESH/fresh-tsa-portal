#!/usr/bin/env python3
"""Build the TSA 31 (Soo) constraint register.

The Soo data package is the September 2008 TSR Data Package. The register
separates constraints embedded in the official THLB, constraints applied in
the TSA 31 tactical build (including the helicopter-partition proxy), spatial
constraints deferred for missing local payloads, and aspatial constraints not
modelled.

Outputs:
  runtime/industrial/tsa31_setup/constraint_register.json
  docs/TSA31_CONSTRAINTS.md
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa31_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA31_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Land not administered by the Forest Service for timber supply",
    "Non-forest types",
    "Environmentally sensitive areas (ESA)",
    "Areas considered inoperable",
    "Sites with low timber-growing potential",
    "Unmerchantable forest types (including deciduous-leading stands)",
    "Roads, trails and landings",
    "Cultural heritage resources",
    "Riparian reserve and management zones (Tables 5-6)",
    "Wildlife habitat areas and ungulate winter range (retention zones)",
    "Spotted owl long-term habitat (LTOH) no-harvest zone",
    "Sites with adequate productivity but low projected volume",
    "Old growth management areas (approved and draft)",
    "Wildlife tree patches (mapped existing)",
]

APPLIED = [
    {
        "constraint": "AAC and 100% live assumption",
        "value": "AAC 368,276 m3/yr; 100% live. The 2008 DPKG has no live/dead AAC partition.",
        "status": "applied",
        "evidence": "tsa31_tactical/summary.json",
    },
    {
        "constraint": "Mill set (option A local coastal)",
        "value": "BC-SAW-718, BC-PAP-589, BC-PLY-24, BC-SAW-992.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa31_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "368,276 m3/yr for 10 years = 3,682,760 m3; 3,491-block pool; FHOPS optimal. Destination totals exact; annual live 353,157-383,395 m3 (95.9-104.1% of AAC).",
        "status": "applied",
        "evidence": "tsa31_tactical/summary.json",
    },
    {
        "constraint": "Helicopter partition proxy",
        "value": "17.9% of AAC = 65,900 m3/yr, enforced with a separate sawlog_heli product and HELI_PARTITION facility. Proxy pool: 789 BA/HW/HM-leading blocks, 4.336M m3 (17.91% of the scheduled live volume).",
        "status": "applied_proxy",
        "evidence": "scenarios/industrial/tsa31_tactical/route_summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Use the compiled-tsr TSR curves and native treatment ages; no TSA 23/29/30 age override.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "3,491 blocks, 363 component bridges (44.5 km), 1,171.7 km spurs, 4 real mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa31_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Visual quality objectives",
        "dpkg_rule": "Table 18: R 3%, PRL 15%, PRM 10%, PRH 6%, M 20% maximum disturbance; 5 m green-up in visual polygons; VSC/VAC classes.",
        "required_layer": "Updated Visual Quality Classes (LRDW 2008)",
        "local_status": "no local TSA 31 VQC payload",
        "status": "deferred",
        "consequence": "No per-visual-polygon cap is applied.",
    },
    {
        "constraint": "IRM adjacency and opening size",
        "dpkg_rule": "Table 18: cutblock size distribution, 3 m green-up; maximum opening 40 ha; average blocks 10-15 ha.",
        "required_layer": "Landscape unit boundaries and harvested-area tracking",
        "local_status": "no assembled TSA 31 LU/harvest layer",
        "status": "deferred",
        "consequence": "No 40 ha opening or 3 m adjacency constraint is applied.",
    },
    {
        "constraint": "Community watersheds",
        "dpkg_rule": "23 community watersheds; modified harvesting practices permitted; stream buffers assumed fish-bearing.",
        "required_layer": "Recognized Community Watershed Supply Areas",
        "local_status": "no local TSA 31 community watershed payload",
        "status": "deferred",
        "consequence": "No community watershed constraint is applied.",
    },
    {
        "constraint": "Spotted owl SRMZ / matrix",
        "dpkg_rule": "SOMP: 67% LTOH suitable habitat in each LTAC; LTOH no-harvest; FMA max 33% harvest; matrix 50-year phase-out.",
        "required_layer": "Spotted Owl SRMZ and Matrix Areas (ILMB 2008)",
        "local_status": "no local TSA 31 spotted owl payload",
        "status": "deferred",
        "consequence": "No LTOH/FMA/matrix constraint is applied.",
    },
    {
        "constraint": "Marbled murrelet WHA",
        "dpkg_rule": "Draft 2008 WHAs; retention management (no harvest).",
        "required_layer": "Proposed WHA - Marbled Murrelet (ILMB 2008)",
        "local_status": "no local TSA 31 marbled murrelet payload",
        "status": "deferred",
        "consequence": "No marbled murrelet constraint is applied.",
    },
    {
        "constraint": "Ungulate winter range",
        "dpkg_rule": "UWR #U-2-002; mountain goat winter range no harvest; deer/moose retention and rotation zones.",
        "required_layer": "Ungulate Winter Range (LRDW 2008)",
        "local_status": "no local TSA 31 UWR payload",
        "status": "deferred",
        "consequence": "No UWR constraint is applied.",
    },
    {
        "constraint": "Old growth management areas",
        "dpkg_rule": "Approved and draft OGMAs for 12 of 20 landscape units; use in the base case.",
        "required_layer": "OGMA and proposed OGMA (ILMB 2008)",
        "local_status": "no local TSA 31 OGMA payload",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; OGMA is not re-verified spatially.",
    },
    {
        "constraint": "Wildlife tree retention",
        "dpkg_rule": "1.6% volume retention in non-spotted-owl areas; higher in spotted owl areas; WTPs from FSP yearly.",
        "required_layer": "Wildlife Tree Patches (FSP yearly)",
        "local_status": "no local TSA 31 WTP payload",
        "status": "deferred",
        "consequence": "No within-block WTR haircut is applied.",
    },
    {
        "constraint": "Riparian and ESA spatial verification",
        "dpkg_rule": "Tables 5-6 riparian reserve/management-zone buffer widths; ESA reductions are part of the THLB netdown.",
        "required_layer": "Riparian Management (ILMB/MFR 2008) and ESA polygons",
        "local_status": "netdown is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; the netdown is not re-verified spatially.",
    },
    {
        "constraint": "Helicopter operability verification",
        "dpkg_rule": "Heli-logging operability code 'H' plus additional area identified through previous harvesting.",
        "required_layer": "Operability code H / helicopter land-base polygon",
        "local_status": "no local TSA 31 helicopter operability field; the plan uses a species-based proxy",
        "status": "deferred",
        "consequence": "The 17.9% helicopter partition is a volume proxy, not a spatial helicopter land base.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Non-recoverable losses (NRL)",
        "dpkg_rule": "Table 16: 34,000 m3/yr average annual unsalvaged loss (fire 30,000 + insects 4,000).",
        "status": "deferred",
        "consequence": "The 10-year harvest partition does not model growing stock, so NRL is not deducted.",
    },
    {
        "constraint": "Deciduous volume exclusion",
        "dpkg_rule": "Section 6.1.2: all deciduous species are excluded from stand volume.",
        "status": "deferred",
        "consequence": "The compiled-tsr dataset carries deciduous species curves (ACT, BL, DR); the tactical plan does not separately subtract deciduous volume.",
    },
    {
        "constraint": "Variable retention / volume retention",
        "dpkg_rule": "Coastal variable retention is practiced; the DPKG's WTR estimate is 1.6% of volume outside spotted owl areas.",
        "status": "deferred",
        "consequence": "No variable-retention volume reduction is applied.",
    },
    {
        "constraint": "Pulp / chip grade split",
        "dpkg_rule": "The local mill set includes a paper mill (BC-PAP-589); the DPKG does not give a sawlog/pulp ratio.",
        "status": "deferred",
        "consequence": "The FHOPS scenario uses one sawlog product for the real mills; it does not test sawlog/pulp grade feasibility.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Spotted owl matrix harvest priority",
        "dpkg_rule": "Matrix activity centres follow a 50-year phase-out; outer rings are phased out first.",
        "status": "not modelled",
        "consequence": "No spatial phase-out priority is applied.",
    }
]

DATA_AVAILABILITY = {
    "tsa31_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "present (FAIB TSA 31 THLB overlay)",
    "vqc": "missing",
    "ogma": "missing",
    "riparian": "missing",
    "community_watershed": "missing",
    "spotted_owl": "missing",
    "marbled_murrelet": "missing",
    "ungulate_winter_range": "missing",
    "wildlife_tree_patches": "missing",
    "helicopter_operability": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa31.constraint_register.v1",
        "tsa": "31",
        "tsa_name": "Soo",
        "region": "Coast",
        "source": "Soo TSA Data Package, September 2008",
        "principle": (
            "The official reconstructed THLB (93,144 ha) already embeds the "
            "land-base netdowns. Do not reapply them. Apply only constraints "
            "with a local payload and a clear tactical representation. The "
            "helicopter partition is a documented volume proxy because the "
            "operability code 'H' layer is not local."
        ),
        "thlb": {
            "aflb_ha": 266_517,
            "thlb_ha": 93_144,
            "embedded": THLB_EMBEDDED,
        },
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "100_percent_live",
            "note": "The 2008 DPKG has no live/dead AAC partition. Deciduous exclusion is deferred.",
        },
        "helicopter_partition": {
            "status": "proxy_applied",
            "dpkg_share": 0.179,
            "current_aac_m3": 368_276,
            "target_m3_per_year": 65_900,
            "proxy_method": (
                "17.9% of the scheduled live volume, selected with seed 42 from "
                "BA/HW/HM/B/BL/DR/ACT/EP/MB/PLC/PL/PW-leading blocks. Enforced "
                "with a sawlog_heli product and a HELI_PARTITION facility."
            ),
            "proxy_blocks": 789,
            "proxy_live_m3": 4_336_011.7,
            "proxy_share": 0.1791,
        },
        "conclusion": (
            "The TSA 31 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the AAC/100% live assumption, option A "
            "local mills, native TSR ages, the 17.9% helicopter partition "
            "proxy, the multi-mill route, and the 10-year FHOPS tactical plan. "
            "Visual, IRM, watershed, spotted owl, marbled murrelet, UWR, OGMA, "
            "WTR, riparian/ESA and helicopter-operability layers are deferred "
            "because the local payloads are missing. NRL, deciduous exclusion, "
            "variable retention and the pulp/grade split are deferred aspatial "
            "constraints."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = [
        "| Constraint | TSA 31 rule / value | Status | Evidence |",
        "|---|---|---|---|",
    ]
    for item in APPLIED:
        applied_rows.append(
            f"| {item['constraint']} | {item['value']} | **{item['status']}** | {item['evidence']} |"
        )
    spatial_rows = [
        "| Constraint | TSA 31 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in DEFERRED_SPATIAL:
        spatial_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **deferred** | {item['consequence']} |"
        )
    aspatial_rows = [
        "| Constraint | TSA 31 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in DEFERRED_ASPATIAL:
        aspatial_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **deferred** | {item['consequence']} |"
        )
    not_modelled_rows = [
        "| Constraint | TSA 31 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in NOT_MODELLED:
        not_modelled_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **not modelled** | {item['consequence']} |"
        )
    embedded_rows = ["| Embedded THLB netdown |", "|---|"]
    for item in THLB_EMBEDDED:
        embedded_rows.append(f"| {item} |")

    hp = register["helicopter_partition"]
    md = f"""# TSA 31 constraint register — Soo

Source: {register['source']}.

This register ports the TSA 23/29/30 constraint-stack method to TSA 31. It
separates constraints embedded in the official THLB, constraints applied in
the 10-year tactical build, spatial constraints deferred for missing local
payloads, and aspatial constraints not modelled.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## Helicopter partition proxy

| Item | Value |
|---|---:|
| DPKG share | {hp['dpkg_share']:.1%} |
| Current AAC | {hp['current_aac_m3']:,} m³/yr |
| Target | {hp['target_m3_per_year']:,} m³/yr |
| Proxy blocks | {hp['proxy_blocks']} |
| Proxy live volume | {hp['proxy_live_m3']:,.1f} m³ |
| Proxy share | {hp['proxy_share']:.2%} |

Method: {hp['proxy_method']}

The proxy is a volume partition, not a spatial helicopter land base. The
operability code 'H' layer is not local.

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 31 TSR instance | {DATA_AVAILABILITY['tsa31_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Visual quality classes | {DATA_AVAILABILITY['vqc']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| Community watershed | {DATA_AVAILABILITY['community_watershed']} |
| Spotted owl | {DATA_AVAILABILITY['spotted_owl']} |
| Marbled murrelet | {DATA_AVAILABILITY['marbled_murrelet']} |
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
