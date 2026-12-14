#!/usr/bin/env python3
"""Build the TSA 30 (Fraser) constraint register.

The Fraser data package is the May 2003 TSR Data Package. It is a Coast TSA
with no live/dead AAC partition. The register separates constraints embedded
in the official THLB, constraints applied in the TSA 30 tactical build,
spatial constraints deferred for missing local payloads, and aspatial
constraints not modelled in the 10-year partition.

Outputs:
  runtime/industrial/tsa30_setup/constraint_register.json
  docs/TSA30_CONSTRAINTS.md
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa30_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA30_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Land not administered by the Forest Service for timber supply",
    "Non-forest types (alpine, wetland, lakes, rock, shrub)",
    "Environmentally sensitive areas (ESA S1/A1 etc.; Table 5)",
    "Areas considered inoperable (Table 6)",
    "Sites with low timber-growing potential (Table 7)",
    "Unmerchantable / problem forest types (Table 8)",
    "Roads, trails and landings",
    "Cultural heritage resources (Table 9)",
    "Riparian reserve and management zones (Tables 10-12)",
    "Wildlife habitat areas considered unavailable",
    "Long-term spotted owl habitat (LTOH)",
    "Sites with adequate productivity but low projected volume",
    "Old growth management areas",
    "Wildlife tree retention areas (mapped existing)",
]

APPLIED = [
    {
        "constraint": "AAC and 100% live assumption",
        "value": "AAC 1,220,808 m3/yr; 100% live. The May 2003 DPKG has no live/dead partition.",
        "status": "applied",
        "evidence": "tsa30_tactical/summary.json",
    },
    {
        "constraint": "Mill set (option A)",
        "value": "BC-SAW-23, BC-SAW-695, BC-SAW-1703, BC-SAW-363, BC-SAW-488.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa30_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical live plan",
        "value": "1,220,808 m3/yr for 10 years = 12,208,080 m3; 8,000-block sample; FHOPS optimal.",
        "status": "applied",
        "evidence": "tsa30_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Use the compiled-btc TSR curves and native treatment ages; no TSA 23/29 age override.",
        "status": "applied",
        "evidence": "compiled-btc/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "8,000 blocks, 772 component bridges (237.3 km), 5,840 km spurs, 5 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa30_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Visual quality objectives (rVQC)",
        "dpkg_rule": "Table 20: R 3%, PRL 15%, PRM 10%, PRH 6%, M 20% maximum disturbance; 5 m green-up in visual polygons.",
        "required_layer": "rVQC visual polygons",
        "local_status": "no local TSA 30 visual polygon payload",
        "status": "deferred",
        "consequence": "No per-visual-polygon cap is applied to the 10-year plan.",
    },
    {
        "constraint": "IRM adjacency surrogate",
        "dpkg_rule": "Table 20: 25% maximum disturbance, 3 m green-up, THLB within an LU outside visual areas.",
        "required_layer": "Landscape unit boundaries and harvested-area tracking",
        "local_status": "landscape-unit layer not assembled for TSA 30",
        "status": "deferred",
        "consequence": "No IRM 25% adjacency cap is applied.",
    },
    {
        "constraint": "Community watersheds",
        "dpkg_rule": "Table 20: 5% maximum disturbance, 5-year green-up.",
        "required_layer": "Community watershed polygons",
        "local_status": "no local TSA 30 community watershed payload",
        "status": "deferred",
        "consequence": "No community watershed cap is applied.",
    },
    {
        "constraint": "Spotted owl long-term habitat",
        "dpkg_rule": "Table 20: LTOH + replacement area tracked over 100 years in each activity centre; matrix harvest priority in Table 15.",
        "required_layer": "LTOH / RPA activity-centre polygons",
        "local_status": "no local TSA 30 LTOH payload",
        "status": "deferred",
        "consequence": "No LTOH constraint or matrix harvest priority is applied.",
    },
    {
        "constraint": "Deer and goat winter range",
        "dpkg_rule": "Table 20: retain the existing percentage of deer/goat winter range in an LU; 100-year retention age.",
        "required_layer": "Ungulate winter range polygons",
        "local_status": "no local TSA 30 winter-range payload",
        "status": "deferred",
        "consequence": "No winter-range retention constraint is applied.",
    },
    {
        "constraint": "Old-seral forest cover",
        "dpkg_rule": "Table 21: old-growth requirement by NDT and biodiversity emphasis option (L/I/H); old seral >250 years in NDT 1,2,4 and >140 years in NDT 3.",
        "required_layer": "BEC, landscape unit, BEO and NDT classification",
        "local_status": "no assembled TSA 30 LU/BEC/BEO layer",
        "status": "deferred",
        "consequence": "No old-seral retention constraint is applied.",
    },
    {
        "constraint": "Wildlife tree retention by LU/BEC",
        "dpkg_rule": "Table 22: WTR 3-18% by landscape unit and BEC subzone; reduce by 3% where OGMAs are in place; 200 m non-THLB buffer can meet the requirement; WTR <2 ha does not count.",
        "required_layer": "LU/BEC table plus spatial LU boundaries",
        "local_status": "Table 22 text is available; LU/BEC spatial payload is not",
        "status": "deferred",
        "consequence": "No within-block WTR retention haircut is applied. Volume and area are upper bounds before WTR.",
    },
    {
        "constraint": "Riparian and ESA spatial verification",
        "dpkg_rule": "Tables 5 and 10-12: ESA and riparian reserve/management-zone reductions are part of the THLB netdown.",
        "required_layer": "ESA and riparian polygons",
        "local_status": "netdown is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; the netdown is not re-verified spatially.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Non-recoverable losses (NRL)",
        "dpkg_rule": "Table 16: 18,425 m3/yr average annual unsalvaged loss (fire 15,925 + wind 2,500).",
        "status": "deferred",
        "consequence": "The 10-year harvest partition does not model growing stock, so NRL is not deducted. Include it in a full NDY/strategic run.",
    },
    {
        "constraint": "Variable retention / volume retention",
        "dpkg_rule": "Section 6.1.5: variable retention is practiced, but the DPKG says retention percentages were not available and would be gathered later.",
        "status": "deferred",
        "consequence": "No variable-retention volume reduction is applied.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Second-growth harvest priority",
        "dpkg_rule": "Table 15: minimum 20% of the first 20 years from stands under 105 years; spotted owl matrix harvest priority.",
        "status": "not modelled",
        "consequence": "The tactical sample is volume-stratified, not age-priority weighted.",
    }
]

DATA_AVAILABILITY = {
    "tsa30_tsr_instance": "present (model universe, AFLB/LHLB checkpoints, single-LU GPKG)",
    "spatial_thlb": "present (tsa30_thlb.gdb, single THLB layer)",
    "vqo": "missing",
    "ogma": "missing",
    "riparian": "missing",
    "community_watershed": "missing",
    "spotted_owl_ltoh": "missing",
    "ungulate_winter_range": "missing",
    "lu_bec_seral": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa30.constraint_register.v1",
        "tsa": "30",
        "tsa_name": "Fraser",
        "region": "Coast",
        "source": "Fraser TSA Data Package, May 2003",
        "principle": (
            "The official reconstructed THLB (250,405 ha) already embeds the "
            "land-base netdowns. Do not reapply them. Apply only constraints "
            "with a local payload and a clear tactical representation."
        ),
        "thlb": {
            "aflb_ha": 816_847,
            "thlb_ha": 250_405,
            "lhlb_ha": 631_310,
            "embedded": THLB_EMBEDDED,
        },
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "100_percent_live",
            "note": "The May 2003 DPKG has no live/dead partition.",
        },
        "conclusion": (
            "The TSA 30 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the AAC/100% live assumption, option A "
            "mills, native TSR ages, the 8,000-block multi-mill route, and the "
            "10-year FHOPS tactical plan. Visual, IRM, community watershed, "
            "spotted owl, winter range, old-seral, WTR and riparian layers are "
            "deferred because the local payloads are missing. NRL and variable "
            "retention are deferred aspatial constraints."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = [
        "| Constraint | TSA 30 rule / value | Status | Evidence |",
        "|---|---|---|---|",
    ]
    for item in APPLIED:
        applied_rows.append(
            f"| {item['constraint']} | {item['value']} | **{item['status']}** | {item['evidence']} |"
        )
    spatial_rows = [
        "| Constraint | TSA 30 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in DEFERRED_SPATIAL:
        spatial_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **deferred** | {item['consequence']} |"
        )
    aspatial_rows = [
        "| Constraint | TSA 30 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in DEFERRED_ASPATIAL:
        aspatial_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **deferred** | {item['consequence']} |"
        )
    not_modelled_rows = [
        "| Constraint | TSA 30 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in NOT_MODELLED:
        not_modelled_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **not modelled** | {item['consequence']} |"
        )
    embedded_rows = ["| Embedded THLB netdown |", "|---|"]
    for item in THLB_EMBEDDED:
        embedded_rows.append(f"| {item} |")

    md = f"""# TSA 30 constraint register — Fraser

Source: {register['source']}.

This register ports the TSA 23/29 constraint-stack method to TSA 30. It
separates constraints embedded in the official THLB, constraints applied in
the 10-year tactical build, spatial constraints deferred for missing local
payloads, and aspatial constraints not modelled.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 30 TSR instance | {DATA_AVAILABILITY['tsa30_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| VQO | {DATA_AVAILABILITY['vqo']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| Community watershed | {DATA_AVAILABILITY['community_watershed']} |
| Spotted owl LTOH | {DATA_AVAILABILITY['spotted_owl_ltoh']} |
| Ungulate winter range | {DATA_AVAILABILITY['ungulate_winter_range']} |
| LU/BEC seral | {DATA_AVAILABILITY['lu_bec_seral']} |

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
