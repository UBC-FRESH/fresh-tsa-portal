#!/usr/bin/env python3
"""Build the TSA 29 constraint register.

Documents which TSA 23 constraint layers are embedded in the official THLB,
which are applied in the TSA 29 build, which are deferred because the local
spatial payload is not fetched, and which the TSA 29 data package explicitly
says do not need modelling.

Outputs:
  runtime/industrial/tsa29_setup/constraint_register.json
  docs/TSA29_CONSTRAINTS.md
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa29_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA29_CONSTRAINTS.md"

# TSA 29 Data Package, Table 3 (preliminary land base classification).
THLB_EMBEDDED = [
    ("Parks, protected areas, area-based tenures", 306327),
    ("Old growth management areas (OGMA)", 210719),
    ("Wildlife habitat areas (WHA)", 154056),
    ("Critical habitat for fish", 11521),
    ("Lakeshore management (Class A no-harvest)", 327),
    ("Community areas of special concern (CASC)", 62460),
    ("Proven Aboriginal Rights areas", 68401),
    ("Areas considered inoperable", 33533),
    ("Sites with low growing-timber potential", 321044),
    ("Non-merchantable timber profiles", 49052),
    ("Recreation features", 9598),
    ("Growth and yield permanent sample plots", 3577),
    ("Riparian areas", 54833),
    ("Buffered trails", 8039),
    ("Wildlife tree retention areas (existing mapped)", 94417),
    ("Cultural heritage and archaeological resources", 34205),
    ("Roads and landings", 32526),
    ("Future roads", 22754),
]

APPLIED = [
    {
        "constraint": "AAC and live/dead partition",
        "value": "AAC 2,937,509 m3/yr; live 1,500,000 m3/yr; dead 1,437,509 m3/yr. Applied: live 1.5M/yr met; dead 1.4375M met in the one-year pulse, 297,500/yr in the sustainable 10-year plan.",
        "status": "applied_with_dead_limit",
        "evidence": "runtime/industrial/tsa29_setup/verification.json",
    },
    {
        "constraint": "Native TSR minimum harvest ages",
        "value": "Keep TSA 29 native TSR treatment ages; no TSA 23 CC min-age 60 override",
        "status": "applied",
        "evidence": "compiled-official-partition treatments",
    },
    {
        "constraint": "Dead-volume shelf life",
        "value": "DPKG Table 38: SBPS/SBS/MS/IDF 50%, ICH/ESSF 25%, zero by 2030",
        "status": "applied",
        "evidence": "runtime/industrial/tsa29_setup/dead_shelflife.json",
    },
    {
        "constraint": "Two-mill partition",
        "value": "BC-SAW-131 / BC-SAW-1009; 750,000 live + 148,750 dead per mill per year in the 10-year plan",
        "status": "applied",
        "evidence": "tsa29_tactical_10yr/out/production.csv",
    },
    {
        "constraint": "Non-pine partition",
        "value": "880,000 m3/yr maximum. Post-hoc species check of the 10-year plan: non-pine 633,649 m3/yr average, 708,880 m3/yr maximum, below the cap in all 10 years.",
        "status": "verified_post_hoc",
        "evidence": "runtime/industrial/tsa29_setup/non_pine_check.json",
    },
    {
        "constraint": "THLB netdown",
        "value": "AFLB 3,098,168 ha; THLB 1,682,843 ha; long-term THLB 1,660,053 ha",
        "status": "embedded",
        "evidence": "TSA 29 DPKG Table 3; do not reapply the embedded layers",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Wildlife tree retention (WTR) within harvest area",
        "dpkg_rule": "Schedule 1 by landscape unit and BEC; typically 6-10%, range 4-17%; 80% of the target reserved inside the harvested area; retained for the full rotation.",
        "required_layer": "CCLUP Schedule 1 LU/BEC table plus landscape-unit boundaries",
        "local_status": "Schedule 1 table not present for TSA 29; landscape-unit payload is a git-annex pointer whose target is missing",
        "status": "deferred",
        "consequence": "The 10-year plan does not apply the within-block retention haircut. Volume and area are therefore upper bounds before WTR retention.",
    },
    {
        "constraint": "Scenic areas / visual quality objectives",
        "dpkg_rule": "Table 35 midpoints: Preservation 0.5%, Retention 3.0%, Partial Retention 10.0%, Modification 20.0% denudation below green-up.",
        "required_layer": "RMP_PLAN_LEGAL / REC_VISUAL_LANDSCAPE",
        "local_status": "GPKG payload is a git-annex pointer (MD5E-s59281408...); target missing",
        "status": "deferred",
        "consequence": "No per-polygon VQO cap is applied to the 10-year plan.",
    },
    {
        "constraint": "Lakeshore management zones",
        "dpkg_rule": "Class A no harvest (embedded in THLB); B 10% clearcut / 20% partial; C 20% / 40%; D 30% / 60%; E 50% / 100% per 20 years (Table 36).",
        "required_layer": "CCLUP lakeshore class polygons",
        "local_status": "RMP_PLAN_LEGAL is a git-annex pointer; target missing",
        "status": "deferred",
        "consequence": "Only Class A is reflected, through the THLB. B-E disturbance limits are not applied.",
    },
    {
        "constraint": "Mature + old seral targets",
        "dpkg_rule": "Table 32 M+O targets by NDT/BEC and BEO; reserve M+O deficits from harvest and recruit mid-seral stands. Old-seral targets are met through spatial OGMAs.",
        "required_layer": "BEC, landscape unit, BEO and NDT classification",
        "local_status": "BEC and landscape-unit GPKGs are git-annex pointers; BEO/NDT attributes not assembled",
        "status": "deferred",
        "consequence": "No LU/BEC seral-deficit reservation is applied. Old-seral targets are already met through OGMA and are not remodelled, per DPKG.",
    },
    {
        "constraint": "Moose habitat (thermal/security cover)",
        "dpkg_rule": "SBPS/IDF/MS: >=30% thermal, >=60% security; SBS: >=33% / >=66%; ICH/ESSF: >=60% / >=80%; HVMW plus 200 m management zone; MMU 100 m.",
        "required_layer": "Cariboo-Chilcotin High Value Wetlands for Moose / WCP ungulate layer",
        "local_status": "WCP ungulate GPKG is a git-annex pointer; target missing",
        "status": "deferred",
        "consequence": "No moose cover constraint is applied to the 10-year plan.",
    },
    {
        "constraint": "Grizzly bear security cover / berry production",
        "dpkg_rule": "CCLUP grizzly capability; retain security cover and berry production in capable units. No numeric cap in the DPKG.",
        "required_layer": "CCLUP Grizzly Bear Capability",
        "local_status": "No local capability layer; wildlife habitat GPKG is a git-annex pointer",
        "status": "deferred",
        "consequence": "No grizzly constraint is applied.",
    },
    {
        "constraint": "Grassland benchmark restoration",
        "dpkg_rule": "25,365 ha; retain large conifers and broadleaf; no reforestation after harvest; exclude from THLB/AFLB after first harvest.",
        "required_layer": "Grassland benchmark polygons",
        "local_status": "Grassland ZIP is a git-annex symlink with a missing target",
        "status": "deferred",
        "consequence": "Only 3 BG-zone blocks (8.8 ha THLB) were selected in the 10-year plan; a spatial grassland exclusion would not materially change the partition.",
    },
    {
        "constraint": "Fisheries sensitive watersheds (ECA)",
        "dpkg_rule": "Table 37 maximum ECA limits by basin/sub-basin, mostly 20-40%.",
        "required_layer": "FSW boundaries and ECA accounting",
        "local_status": "Community watershed GPKG is a git-annex pointer; FSW-specific layer not assembled",
        "status": "deferred",
        "consequence": "No ECA constraint is applied.",
    },
    {
        "constraint": "Dasiqox harvest rate",
        "dpkg_rule": "No more than 5% of the plan area harvested every 10 years.",
        "required_layer": "Dasiqox boundary",
        "local_status": "No local boundary layer",
        "status": "deferred",
        "consequence": "No Dasiqox rate constraint is applied.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Non-recoverable losses (NRL)",
        "dpkg_rule": "Average annual NRL 115,372 m3/yr deducted from growing stock each year in the TSR base case (DPKG Table 39).",
        "status": "deferred",
        "consequence": "The 10-year harvest partition does not model growing stock, so NRL is not deducted. Include it in a full NDY/strategic run.",
    },
    {
        "constraint": "Species / grade product split",
        "dpkg_rule": "The official WS4 matrix carries species products (PLI, SX, FD, etc.); the TSA 29 live partition does not state a grade split.",
        "status": "deferred",
        "consequence": "The FHOPS scenario aggregates all live volume into one sawlog product. Sawlog/pulp and species-grade feasibility is not tested.",
    },
]

NOT_MODELLED_PER_DPKG = [
    {
        "constraint": "Adjacency and cutblock size",
        "dpkg_rule": "FPPR 60 ha net area and green-up adjacency are replaced by landscape-level biodiversity and patch assessment in current FSPs; no modelling consideration required.",
        "status": "not_modelled_per_dpkg",
    },
    {
        "constraint": "Landscape connectivity and cutblock distribution",
        "dpkg_rule": "CCLUP objectives direct spatial design, not the amount of harvest; no modelling consideration required.",
        "status": "not_modelled_per_dpkg",
    },
    {
        "constraint": "Species composition",
        "dpkg_rule": "CCLUP objectives direct spatial design and are accounted for through WTR; no additional modelling consideration required.",
        "status": "not_modelled_per_dpkg",
    },
    {
        "constraint": "Old-seral targets",
        "dpkg_rule": "Met through spatial OGMAs; FSP holders exempted under FPPR 12(5); no modelling consideration required.",
        "status": "not_modelled_per_dpkg",
    },
    {
        "constraint": "Old growth deferral areas",
        "dpkg_rule": "Provincial deferral is ongoing; no consideration applied in the base case.",
        "status": "not_modelled_per_dpkg",
    },
]

WS4_10YR = {
    "status": "not_run",
    "decision": "formally skipped; FHOPS tactical-operational is the authoritative 10-year model",
    "reason": (
        "The WS4 dataset represents dead volume as a static feature "
        "(feature.DeadVolume) and the dead product curve has no calendar-time "
        "shelf-life dimension. A 10-year WS4 run would allow dead harvest in "
        "years 6-10, which violates DPKG Table 38 (zero merchantable dead by "
        "2030). The FHOPS tactical model applies per-period live/dead demand "
        "and the shelf-life-adjusted dead pool, so it is the correct 10-year "
        "tool."
    ),
    "evidence": [
        "compiled-official-partition/features.parquet: static feature.DeadVolume",
        "compiled-official-partition/products.parquet: dead product curve, no period dimension",
        "tsa29_tactical_10yr/summary.json: FHOPS 10-year optimal plan",
    ],
}


def local_status(path: str) -> str:
    p = WS4 / path
    if p.is_symlink():
        return "annex_pointer_target_missing" if not p.resolve().exists() else "present"
    if not p.exists():
        return "missing"
    if p.stat().st_size < 200:
        try:
            text = p.read_text(errors="ignore")
        except Exception:
            text = ""
        if text.startswith("/annex/objects/"):
            return "annex_pointer_target_missing"
    return "present"


def main() -> None:
    register = {
        "schema": "fresh.tsa29.constraint_register.v1",
        "tsa": "29",
        "tsa_name": "Williams Lake",
        "source": "Williams Lake TSA Timber Supply Review Data Package, September 2024",
        "principle": (
            "Do not reapply constraints already embedded in the official THLB. "
            "The Table 3 netdowns are sequential and are already reflected in "
            "the 1,660,053 ha long-term THLB."
        ),
        "thlb": {
            "aflb_ha": 3_098_168,
            "thlb_ha": 1_682_843,
            "long_term_thlb_ha": 1_660_053,
            "embedded": [
                {"constraint": name, "area_removed_ha": area}
                for name, area in THLB_EMBEDDED
            ],
        },
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled_per_dpkg": NOT_MODELLED_PER_DPKG,
        "ws4_10yr_partition": WS4_10YR,
        "data_availability": {
            "fresh_hectaresbc_demo": {
                "vqo_zip": local_status(
                    "fresh-hectaresbc-demo/external/fresh-hectaresbc-data/raw/hectaresbc_2022_export/data_layers/mgtdes_vqo.zip"
                ),
                "grassland_zip": local_status(
                    "fresh-hectaresbc-demo/external/fresh-hectaresbc-data/raw/hectaresbc_2022_export/data_layers/grasslands_grasslands.zip"
                ),
                "moose_zip": local_status(
                    "fresh-hectaresbc-demo/external/fresh-hectaresbc-data/raw/hectaresbc_2022_export/data_layers/species_akmoose.zip"
                ),
            },
            "femic_tsa29": {
                "rmp_plan_legal": local_status(
                    "femic/external/femic-tsa29-instance/data/downloads/bcdc/RMP_PLAN_LEGAL/RMP_PLAN_LEGAL.gpkg"
                ),
                "visual_landscape": local_status(
                    "femic/external/femic-tsa29-instance/data/downloads/bcdc/WHSE_FOREST_VEGETATION_REC_VISUAL_LANDSCAPE/WHSE_FOREST_VEGETATION_REC_VISUAL_LANDSCAPE.gpkg"
                ),
                "wcp_ungulate": local_status(
                    "femic/external/femic-tsa29-instance/data/downloads/bcdc/WCP_UNGULATE_WINTER_RANGE/WCP_UNGULATE_WINTER_RANGE.gpkg"
                ),
                "ogma_legal": local_status(
                    "femic/external/femic-tsa29-instance/data/downloads/bcdc/RMP_OGMA_LEGAL/RMP_OGMA_LEGAL.gpkg"
                ),
            },
        },
        "conclusion": (
            "The constrainable TSA 23 stack is either embedded in the TSA 29 "
            "THLB (Table 3 netdowns), applied (AAC/live/dead partition, native "
            "TSR ages, two-mill targets, dead shelf life, post-hoc non-pine "
            "check, 10-year FHOPS tactical plan), or deferred (9 spatial layers "
            "with missing local payloads; NRL and species/grade split). The "
            "10-year WS4 partition is formally skipped because the WS4 dead "
            "feature is static."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = [
        "| Constraint | TSA 29 rule / value | Status | Evidence |",
        "|---|---|---|---|",
    ]
    for item in APPLIED:
        applied_rows.append(
            f"| {item['constraint']} | {item['value']} | **{item['status']}** | {item['evidence']} |"
        )
    deferred_rows = [
        "| Constraint | TSA 29 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in DEFERRED_SPATIAL:
        deferred_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **deferred** | {item['consequence']} |"
        )
    aspatial_rows = [
        "| Constraint | TSA 29 rule / value | Status | Consequence |",
        "|---|---|---|---|",
    ]
    for item in DEFERRED_ASPATIAL:
        aspatial_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **deferred** | {item['consequence']} |"
        )
    not_modelled_rows = [
        "| Constraint | TSA 29 rule / value | Status |",
        "|---|---|---|",
    ]
    for item in NOT_MODELLED_PER_DPKG:
        not_modelled_rows.append(
            f"| {item['constraint']} | {item['dpkg_rule']} | **not modelled per DPKG** |"
        )
    embedded_rows = [
        "| Embedded THLB netdown | Area removed (ha) |",
        "|---|---:|",
    ]
    for name, area in THLB_EMBEDDED:
        embedded_rows.append(f"| {name} | {area:,} |")

    md = f"""# TSA 29 constraint register

Source: {register['source']}.

This register ports the TSA 23 constraint stack to TSA 29. It separates what
is already embedded in the official THLB, what is applied in the TSA 29 build,
what is deferred because the local spatial payload is not fetched, and what
the data package explicitly says does not need modelling.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## Deferred spatial layers

{chr(10).join(deferred_rows)}

### Why deferred

The local copies of the CCLUP/BCGW layers are git-annex pointers whose target
objects are not present:

| Layer | Local status |
|---|---|
| VQO ZIP | `{register['data_availability']['fresh_hectaresbc_demo']['vqo_zip']}` |
| Grassland ZIP | `{register['data_availability']['fresh_hectaresbc_demo']['grassland_zip']}` |
| Moose ZIP | `{register['data_availability']['fresh_hectaresbc_demo']['moose_zip']}` |
| RMP_PLAN_LEGAL GPKG | `{register['data_availability']['femic_tsa29']['rmp_plan_legal']}` |
| Visual landscape GPKG | `{register['data_availability']['femic_tsa29']['visual_landscape']}` |
| WCP ungulate GPKG | `{register['data_availability']['femic_tsa29']['wcp_ungulate']}` |
| OGMA legal GPKG | `{register['data_availability']['femic_tsa29']['ogma_legal']}` |

Fetching the payloads is a manual DataLad/BCGW step. Until then, the spatial
constraints are documented but not applied. This is a **deferral**, not a claim
that the 10-year plan satisfies them.

## Deferred aspatial constraints

{chr(10).join(aspatial_rows)}

## Not modelled per the data package

{chr(10).join(not_modelled_rows)}

## Embedded THLB netdowns (do not reapply)

{chr(10).join(embedded_rows)}

The netdowns are sequential (area net of overlaps with prior items), so the
individual areas are not additive. The long-term THLB is **{register['thlb']['long_term_thlb_ha']:,} ha**.

## 10-year WS4 partition decision

**Status:** {WS4_10YR['status']} — {WS4_10YR['decision']}.

{WS4_10YR['reason']}

Evidence: {', '.join(WS4_10YR['evidence'])}.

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
        "not_modelled": len(NOT_MODELLED_PER_DPKG),
        "local_status": register["data_availability"],
    }, indent=2))


if __name__ == "__main__":
    main()
