#!/usr/bin/env python3
"""Build the TSA 03 (Bulkley) constraint register.

Source: Bulkley TSA Data Package, June 2011. The register separates
constraints embedded in the official THLB, constraints applied in the TSA 03
tactical build, spatial constraints deferred for missing local payloads, and
aspatial constraints not modelled.
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa03_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA03_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Tenures not managed within the TSA AAC",
    "Protected areas",
    "Non-forest types",
    "Environmentally sensitive areas (ESA)",
    "Areas considered inoperable",
    "Sites with low timber-growing potential",
    "Problem forest types",
    "Deciduous-leading and black spruce-leading stands",
    "Roads, trails and landings",
    "Riparian reserve and management zones (Table 17)",
    "Ungulate winter range and wildlife habitat areas",
    "Old growth management areas",
    "Wildlife tree patches (Table 18)",
]

APPLIED = [
    {
        "constraint": "AAC",
        "value": "AAC 833,268 m3/yr effective 2025-06-18 after the FNWL N2M adjustment. The 2014 determination was 852,000 m3/yr (TSA AAC 882,000 less 30,000 community forest). The TSA AAC has sawlog 520,000 and marginal sawlog/pulp 362,000 partitions.",
        "status": "applied_aggregate",
        "evidence": "tsa03_tactical/summary.json",
    },
    {
        "constraint": "Mill set",
        "value": "BC-SAW-352 (Smithers), BC-SAW-680 (Houston), BC-SAW-384 (Burns Lake).",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa03_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "10,000-block sample; FHOPS optimal. 8,332,680 m3 over 10 years at 833,268 m3/yr.",
        "status": "applied",
        "evidence": "tsa03_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Use the compiled-35au-gw TSR curves and native treatment ages; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-35au-gw/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "10,000 blocks, 392 component bridges (140.4 km), 5,962.2 km spurs, 3 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa03_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Marginal sawlog / pulp (M/P) partition",
        "dpkg_rule": "At least 41% of annual harvest must target marginal sawlog or pulp quality stands; the TSA AAC partitions are sawlog 520,000 and M/P 362,000 m3/yr.",
        "required_layer": "Stand-quality classification (HMM/PFT/M/P) per block",
        "local_status": "no stand-quality attribute in the compiled dataset",
        "status": "deferred",
        "consequence": "The tactical plan meets the aggregate AAC but does not enforce the 41% M/P partition.",
    },
    {
        "constraint": "Visual quality objectives",
        "dpkg_rule": "Table 34 VQO assignments with preservation removed from THLB; retention, partial retention and modification forest cover constraints.",
        "required_layer": "Visual landscape inventory / VQO polygons",
        "local_status": "no local TSA 03 VQO payload",
        "status": "deferred",
        "consequence": "No per-visual-polygon cap is applied.",
    },
    {
        "constraint": "Seral stage and patch size",
        "dpkg_rule": "Table 33 seral-stage targets by landscape unit and BEC subzone; patch-size distribution objectives.",
        "required_layer": "LU/BEC seral classification",
        "local_status": "no local TSA 03 seral payload",
        "status": "deferred",
        "consequence": "No seral/patch-size constraint is applied.",
    },
    {
        "constraint": "Riparian and WTR",
        "dpkg_rule": "Table 17 riparian reserve/management-zone reductions; Table 18 wildlife tree retention by LU/BEC.",
        "required_layer": "Riparian and WTP polygons",
        "local_status": "netdown is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; riparian/WTR is not re-verified spatially.",
    },
    {
        "constraint": "Community watersheds / fisheries sensitive watersheds",
        "dpkg_rule": "Community watershed and FSW forest cover/ECA constraints.",
        "required_layer": "Community watershed and FSW boundaries",
        "local_status": "no local TSA 03 hydrology payload",
        "status": "deferred",
        "consequence": "No watershed/ECA constraint is applied.",
    },
    {
        "constraint": "Grizzly / caribou / moose / goat / mule deer",
        "dpkg_rule": "Bulkley LRMP high-value habitat and forest cover objectives; Telkwa Caribou Herd Recovery Area; grizzly moderate-value habitat.",
        "required_layer": "WHA and UWR polygons",
        "local_status": "netdown is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; wildlife habitat is not re-verified spatially.",
    },
    {
        "constraint": "Old growth management areas",
        "dpkg_rule": "OGMAs established under the Bulkley LRMP; old-seral targets.",
        "required_layer": "OGMA polygons",
        "local_status": "OGMA is embedded in the official THLB; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; OGMA is not re-verified spatially.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Non-recoverable losses (NRL)",
        "dpkg_rule": "Table 25: 8,100 m3/yr average annual unsalvaged loss.",
        "status": "deferred",
        "consequence": "The 10-year harvest partition does not model growing stock, so NRL is not deducted.",
    },
    {
        "constraint": "Dead potential / MPB shelf life",
        "dpkg_rule": "Dead potential is not in the yield tables; dead pine is assumed to persist as standing inventory for 15 years.",
        "status": "deferred",
        "consequence": "No dead-potential recovery target or shelf-life constraint is applied.",
    },
    {
        "constraint": "Deciduous-leading stands",
        "dpkg_rule": "Deciduous-leading stands are excluded from the THLB and are not targeted for harvest.",
        "status": "deferred",
        "consequence": "The tactical plan uses one sawlog product and does not separate deciduous volume.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Community forest AAC",
        "dpkg_rule": "The Wetzink'wa Community Forest has a separate AAC; the 2014 TSA AAC of 852,000 m3/yr is the 882,000 m3/yr TSA AAC minus the 30,000 m3/yr community forest. The current AAC is 833,268 m3/yr after the FNWL N2M adjustment.",
        "status": "not modelled",
        "consequence": "The community forest is outside the tactical model.",
    }
]

DATA_AVAILABILITY = {
    "tsa03_data_package": "present (03ts11dp.pdf and extracted text)",
    "tsa03_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "present (official 45,627-row model universe)",
    "vqo": "missing",
    "ogma": "missing (embedded in THLB)",
    "riparian": "missing (embedded in THLB)",
    "uwh": "missing (embedded in THLB)",
    "wildlife_tree_patches": "missing",
    "stand_quality": "missing",
    "community_watershed": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa03.constraint_register.v1",
        "tsa": "03",
        "tsa_name": "Bulkley",
        "region": "North",
        "source": "Bulkley TSA Data Package, June 2011",
        "principle": (
            "The official reconstructed THLB (283,510 ha) already embeds the "
            "land-base netdowns, including OGMA, riparian, UWR/WHA, WTR and "
            "deciduous/black spruce exclusions. Do not reapply them. Apply only "
            "constraints with a local payload and a clear tactical "
            "representation."
        ),
        "thlb": {"aflb_ha": 500_034, "thlb_ha": 283_510, "embedded": THLB_EMBEDDED},
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_dead_partition",
            "note": "The 2011 DPKG has no live/dead AAC partition; dead potential/MPB shelf life is separate.",
        },
        "partitions": {
            "current_aac_m3_per_year": 833_268,
            "pre_adjustment_aac_m3_per_year": 852_000,
            "fnwl_adjustment_m3_per_year": -18_732,
            "effective_date": "2025-06-18",
            "tsa_aac_m3_per_year": 882_000,
            "sawlog_m3_per_year": 520_000,
            "marginal_pulp_m3_per_year": 362_000,
            "community_forest_m3_per_year": 30_000,
            "mp_share_min": 0.41,
            "note": "The 2014 determination was 852,000 m3/yr (TSA AAC 882,000 less the 30,000 m3/yr community forest). The current AAC is 833,268 m3/yr effective 2025-06-18 after the First Nation Woodlands Licence (FNWL) N2M adjustment of -18,732 m3/yr. The 41% M/P partition is documented but not enforced.",
        },
        "conclusion": (
            "The TSA 03 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the aggregate AAC, the three-mill set, "
            "native TSR ages, the multi-mill route, and the 10-year FHOPS "
            "tactical plan. The M/P partition, VQO, seral/patch size, riparian/"
            "WTR, watersheds, wildlife habitat and OGMA layers are deferred "
            "because the local payloads or stand-quality attribute are missing. "
            "NRL, dead potential/MPB shelf life and deciduous are deferred "
            "aspatial constraints. The current AAC is the FNWL N2M-adjusted "
            "833,268 m3/yr, not the 2014 determination of 852,000 m3/yr."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = ["| Constraint | TSA 03 rule / value | Status | Evidence |", "|---|---|---|---|"]
    for x in APPLIED:
        applied_rows.append(f"| {x['constraint']} | {x['value']} | **{x['status']}** | {x['evidence']} |")
    spatial_rows = ["| Constraint | TSA 03 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_SPATIAL:
        spatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    aspatial_rows = ["| Constraint | TSA 03 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_ASPATIAL:
        aspatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    nm_rows = ["| Constraint | TSA 03 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in NOT_MODELLED:
        nm_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **not modelled** | {x['consequence']} |")
    embedded_rows = ["| Embedded THLB netdown |", "|---|"] + [f"| {x} |" for x in THLB_EMBEDDED]
    p = register["partitions"]
    md = f"""# TSA 03 constraint register — Bulkley

Source: {register['source']}.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## AAC partitions

| Item | Value |
|---|---:|
| Current AAC | **{p['current_aac_m3_per_year']:,} m³/yr** |
| 2014 determination | {p['pre_adjustment_aac_m3_per_year']:,} m³/yr |
| FNWL N2M adjustment | {p['fnwl_adjustment_m3_per_year']:,} m³/yr |
| Effective date | {p['effective_date']} |
| TSA AAC | {p['tsa_aac_m3_per_year']:,} m³/yr |
| Sawlog partition | {p['sawlog_m3_per_year']:,} m³/yr |
| Marginal sawlog / pulp | {p['marginal_pulp_m3_per_year']:,} m³/yr |
| Community forest | {p['community_forest_m3_per_year']:,} m³/yr |
| Minimum M/P share | {p['mp_share_min']:.0%} |

{p['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 03 data package | {DATA_AVAILABILITY['tsa03_data_package']} |
| TSA 03 TSR instance | {DATA_AVAILABILITY['tsa03_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| UWR / WHA | {DATA_AVAILABILITY['uwh']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| Stand quality | {DATA_AVAILABILITY['stand_quality']} |
| Community watershed | {DATA_AVAILABILITY['community_watershed']} |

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
