#!/usr/bin/env python3
"""Build the TSA 08 (Fort Nelson) constraint register.

Sources: Fort Nelson TSA Data Package, February 2017 (08tsdp_17.pdf); Fort
Nelson TSA AAC Rationale, November 2006 (08ts06ra.pdf) for historical context.
The register separates constraints embedded in the official THLB, constraints
applied in the TSA 08 tactical build, spatial constraints deferred for missing
local payloads, and aspatial constraints not modelled.
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa08_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA08_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Tenures not managed within the TSA AAC (TFL, CFA, WL, FNWL, private, federal)",
    "Protected areas, parks, conservancies, BMTA, UREP and miscellaneous reserves",
    "Recreation sites and trails (2,624 ha)",
    "Boreal caribou wildlife habitat areas 9-074 to 9-088 (208,656 ha)",
    "Boreal caribou ungulate winter range BCAR-001 to BCAR-058 (420,448 ha)",
    "Non-forest and non-productive VRI fmlb=N (3,786,000 ha)",
    "Range burns (12,080 ha)",
    "Existing roads, trails and landings (32,181 ha)",
    "Agriculture land reserves (43,728 ha)",
    "Oil/gas wells, pipelines and seismic lines (16,328 ha)",
    "Environmentally sensitive areas and terrain stability (Ep1 304,032 ha at 100%)",
    "Inoperable areas (elevation >664 m, slope >14.4%, cycle time >20.12 h)",
    "Low site index (spruce <10 928,368 ha; pine <15 1,028,270 ha; deciduous <15 440,688 ha; balsam <10 112,992 ha)",
    "Non-merchantable forest types",
    "Riparian reserve and management zones (18.72%)",
    "Domestic water licence intakes (9.4 ha)",
    "Archaeological sites (3,760 ha)",
    "Stand-level retention (WTP 8.89% + other 5.52%)",
    "Future roads and seismic activities (4.6%)",
]

APPLIED = [
    {
        "constraint": "AAC",
        "value": "AAC 2,582,350 m3/yr (effective 2019-07-16); no partitions.",
        "status": "applied",
        "evidence": "tsa08_tactical/summary.json",
    },
    {
        "constraint": "Mill set",
        "value": "BC-SAW-1171 (Fort St. John), BC-SAW-383 (Chetwynd), BC-SAW-609 (Chetwynd).",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa08_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "15,000-block sample; FHOPS optimal. 25,823,500 m3 over 10 years at 2,582,350 m3/yr.",
        "status": "applied",
        "evidence": "tsa08_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Compiled-tsr curves; minimum DBH 12.5 cm pine / 17.5 cm others; 30 cm stump; 10 cm top DIB.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "15,000 blocks, 480 component bridges (291.0 km), 24,079.4 km spurs, 3 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa08_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Visual quality objectives",
        "dpkg_rule": "Table 26 P2P ratios and VEG heights by slope class; Table 27 maximum alteration: preservation 0, retention 1.5x, partial retention 7x, modification 18x. About 800,000 ha of scenic areas.",
        "required_layer": "Visual landscape inventory / VQO polygons",
        "local_status": "no local TSA 08 VQO payload",
        "status": "deferred",
        "consequence": "No per-visual-polygon cap is applied.",
    },
    {
        "constraint": "Adjacency / green-up",
        "dpkg_rule": "Maximum 39% of the THLB below 3 m by landscape unit.",
        "required_layer": "Landscape unit and harvested-area height tracking",
        "local_status": "no assembled TSA 08 LU/height layer",
        "status": "deferred",
        "consequence": "No green-up/adjacency cap is applied.",
    },
    {
        "constraint": "Old forest retention",
        "dpkg_rule": "Table 25 minimum old-forest retention: Alluvial 44% (conifer 140 yr / deciduous 100 yr); Northern Boreal Mountains 37% (140 yr); Boreal Plains Uplands 17% (conifer 140 yr / deciduous 100 yr).",
        "required_layer": "Landscape unit and natural disturbance unit seral classification",
        "local_status": "no local TSA 08 seral payload",
        "status": "deferred",
        "consequence": "No old-forest seral constraint is applied.",
    },
    {
        "constraint": "Boreal caribou WHA/UWR",
        "dpkg_rule": "WHA 9-074 to 9-088 and UWR BCAR-001 to BCAR-058 prohibit timber harvesting (629,104 ha gross).",
        "required_layer": "WHA and UWR polygons",
        "local_status": "netdown is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; caribou habitat is not re-verified spatially.",
    },
    {
        "constraint": "Riparian and stand-level retention",
        "dpkg_rule": "Riparian RRZ/RMZ 18.72%; WTP 8.89%; other stand-level retention 5.52%.",
        "required_layer": "Riparian and WTP polygons",
        "local_status": "netdown is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; riparian/WTR is not re-verified spatially.",
    },
    {
        "constraint": "Fort Nelson West operability",
        "dpkg_rule": "The western portion is remote with questionable economic operability; the past AAC did not consider these stands to contribute to timber supply, and a new operability map is planned.",
        "required_layer": "Cycle-time / operability map",
        "local_status": "no operability layer in the tactical dataset",
        "status": "deferred",
        "consequence": "The tactical pool includes western stands; the plan may overstate economically accessible supply.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Non-recoverable losses (NRL)",
        "dpkg_rule": "Table 22: 82,835 m3/yr average annual unsalvaged loss (1999-2013).",
        "status": "deferred",
        "consequence": "The 10-year harvest partition does not model growing stock, so NRL is not deducted.",
    },
    {
        "constraint": "Deciduous / coniferous volume separation",
        "dpkg_rule": "The 2006 AAC determination removed the earlier deciduous and coniferous partitions. Aspen-leading stands are a large part of the land base and are harvested below their proportion.",
        "status": "deferred",
        "consequence": "The tactical plan uses one sawlog product and does not separate or constrain deciduous volume.",
    },
    {
        "constraint": "Dead potential volume",
        "dpkg_rule": "The 2016 data package does not report a dead-potential partition for the AAC.",
        "status": "deferred",
        "consequence": "No dead-potential recovery target or grade adjustment is applied.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Patch size distribution",
        "dpkg_rule": "No specific patch size targets are modelled in the base case; licensees may alter adjacency rules to achieve target patch sizes.",
        "status": "not modelled",
        "consequence": "No patch-size or adjacency cap is enforced.",
    }
]

DATA_AVAILABILITY = {
    "tsa08_data_package": "present (08tsdp_17.pdf and extracted text, February 2017)",
    "tsa08_aac_rationale_2019": "not in the document index; guessed rationale URL returned 404",
    "tsa08_aac_rationale_2006": "present (08ts06ra.pdf, historical context)",
    "tsa08_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "partial: official 2022 THLB-factor grid covers 44% of the published THLB; remainder VRI-derived",
    "vqo": "missing",
    "ogma": "missing (old-forest retention embedded in THLB)",
    "riparian": "missing (embedded in THLB)",
    "uwh": "missing (embedded in THLB)",
    "wildlife_tree_patches": "missing (embedded in THLB)",
    "caribou": "missing (embedded in THLB)",
    "operability_west": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa08.constraint_register.v1",
        "tsa": "08",
        "tsa_name": "Fort Nelson",
        "region": "North",
        "source": "Fort Nelson TSA Data Package, February 2017; Fort Nelson TSA AAC Rationale, November 2006",
        "principle": (
            "The official reconstructed THLB (1,432,269 ha) already embeds the "
            "land-base netdowns, including caribou WHA/UWR, riparian, stand-level "
            "retention, ESA, low site, inoperable and future-road exclusions. Do "
            "not reapply them. Apply only constraints with a local payload and a "
            "clear tactical representation."
        ),
        "thlb": {"aflb_ha": 5_741_212, "thlb_ha": 1_432_269, "embedded": THLB_EMBEDDED},
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_dead_partition",
            "note": "The 2019 AAC has no live/dead partition; the data package reports no dead-potential partition.",
        },
        "partitions": {
            "aac_m3_per_year": 2_582_350,
            "note": "No partitions. The 2006 decision removed the earlier deciduous/conifer partitions.",
        },
        "conclusion": (
            "The TSA 08 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the AAC, the three-mill set, native TSR "
            "ages/utilization, the multi-mill route, and the 10-year FHOPS "
            "tactical plan. VQO, adjacency/green-up, old-forest retention, "
            "caribou WHA/UWR, riparian/stand-level retention and western "
            "operability are deferred because the local payloads are missing. "
            "NRL, deciduous/conifer separation and dead potential are deferred "
            "aspatial constraints; patch size is not modelled per the data "
            "package. The official THLB layer is partial (44% coverage)."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = ["| Constraint | TSA 08 rule / value | Status | Evidence |", "|---|---|---|---|"]
    for x in APPLIED:
        applied_rows.append(f"| {x['constraint']} | {x['value']} | **{x['status']}** | {x['evidence']} |")
    spatial_rows = ["| Constraint | TSA 08 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_SPATIAL:
        spatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    aspatial_rows = ["| Constraint | TSA 08 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_ASPATIAL:
        aspatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    nm_rows = ["| Constraint | TSA 08 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in NOT_MODELLED:
        nm_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **not modelled** | {x['consequence']} |")
    embedded_rows = ["| Embedded THLB netdown |", "|---|"] + [f"| {x} |" for x in THLB_EMBEDDED]
    p = register["partitions"]
    md = f"""# TSA 08 constraint register — Fort Nelson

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
| TSA 08 data package | {DATA_AVAILABILITY['tsa08_data_package']} |
| TSA 08 2019 AAC rationale | {DATA_AVAILABILITY['tsa08_aac_rationale_2019']} |
| TSA 08 2006 AAC rationale | {DATA_AVAILABILITY['tsa08_aac_rationale_2006']} |
| TSA 08 TSR instance | {DATA_AVAILABILITY['tsa08_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA / old forest | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| UWR / WHA | {DATA_AVAILABILITY['uwh']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| Caribou | {DATA_AVAILABILITY['caribou']} |
| Western operability | {DATA_AVAILABILITY['operability_west']} |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

{chr(10).join(aspatial_rows)}

## Not modelled

{chr(10).join(nm_rows)}

## Embedded THLB netdowns (do not reapply)

{chr(10).join(embedded_rows)}

The official reconstructed THLB is **{register['thlb']['thlb_ha']:,} ha**;
AFLB is **{register['thlb']['aflb_ha']:,} ha**. The official 2022 THLB-factor
grid covers only 44% of the published THLB; the remainder is VRI-derived.

## Live/dead

**{register['live_dead']['status']}** — {register['live_dead']['note']}

## Conclusion

{register['conclusion']}
"""
    OUT_MD.write_text(md)
    print(json.dumps({"json": str(OUT_JSON), "markdown": str(OUT_MD), "embedded": len(THLB_EMBEDDED), "applied": len(APPLIED), "deferred_spatial": len(DEFERRED_SPATIAL), "deferred_aspatial": len(DEFERRED_ASPATIAL), "not_modelled": len(NOT_MODELLED)}, indent=2))


if __name__ == "__main__":
    main()
