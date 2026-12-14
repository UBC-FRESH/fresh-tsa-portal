#!/usr/bin/env python3
"""Build the TSA 11 (Kamloops) constraint register.

Sources: Kamloops TSA Data Package, September 2014 (11tsdp_14.pdf); Kamloops
TSA AAC Rationale, May 2016 (11tsra2016_2.pdf). The register separates
constraints embedded in the official THLB, constraints applied in the TSA 11
tactical build, spatial constraints deferred for missing local payloads, and
aspatial constraints not modelled.
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa11_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA11_CONSTRAINTS.md"
PARTITION_RESULT = WS4 / "tsa-instances-consistent/tsa-11/ws4/build/tsa11_tactical_partition/out/result.json"
PARTITION_ENFORCED = PARTITION_RESULT.exists()

THLB_EMBEDDED = [
    "Tenures not managed within the TSA AAC (TFLs 110,854 ha; woodlots 30,909 ha; community forests 38,065 ha; CRAs 6,354 ha)",
    "Protected areas (ecological reserves 259 ha; protected areas 35,554 ha; Class A parks 588,875 ha)",
    "Non-forest and non-productive forest",
    "Unstable terrain and environmentally sensitive areas",
    "Low-site stands",
    "Problem forest types (non-deciduous criteria)",
    "Deciduous-leading stands (83,681 ha, 100%)",
    "Old growth management areas (234,400 ha, 100%)",
    "Mountain caribou no-harvest zones (207,255 + 14,276 ha) and 1,800 ha modified-harvest exclusion",
    "Wildlife habitat areas (412 ha THLB, 100%)",
    "Riparian reserve and management areas (aspatial)",
    "Roads, trails and landings (existing and future)",
    "Wildlife tree retention (1.9% aspatial THLB reduction)",
]

APPLIED = [
    {
        "constraint": "AAC",
        "value": "AAC 2,100,000 m3/yr from 2021-05-05; 2,300,000 m3/yr for 2016-2021. The 200,000 m3/yr cedar/hemlock partition is maintained.",
        "status": "applied",
        "evidence": "tsa11_tactical/summary.json",
    },
    {
        "constraint": "Mill set",
        "value": "BC-SAW-979 (Barriere), BC-SAW-167 (Barriere), BC-SAW-66 (Barriere), BC-SAW-551 (Barriere), BC-PAP-963 (Kamloops).",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa11_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "20,000-block sample; FHOPS optimal. 21,000,000 m3 over 10 years at 2,100,000 m3/yr.",
        "status": "applied",
        "evidence": "tsa11_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Compiled-tsr curves; native minimum harvestable ages and utilization; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "20,000 blocks, 1,543 component bridges (303.9 km), 5,559.4 km spurs, 5 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa11_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Visual quality objectives",
        "dpkg_rule": "Table 26 planimetric alteration by VQO/VAC: preservation 0.17/0.50/0.83%; retention 2/3/4%; partial retention 6.7/10/13.3%; modification 16.7/20/23.3%; Table 27 VEG heights.",
        "required_layer": "Visual landscape inventory / VQO polygons",
        "local_status": "no local TSA 11 VQO payload",
        "status": "deferred",
        "consequence": "No per-visual-polygon cap is applied.",
    },
    {
        "constraint": "Adjacency and patch size",
        "dpkg_rule": "Maximum 33% of the THLB below 3 m by landscape unit/BEC subzone, outside other constrained areas; default maximum cutblock size 40 ha.",
        "required_layer": "Landscape unit/BEC and harvested-area height tracking",
        "local_status": "no assembled TSA 11 LU/height layer",
        "status": "deferred",
        "consequence": "No adjacency/patch-size cap is applied.",
    },
    {
        "constraint": "Community watersheds",
        "dpkg_rule": "Maximum 25.2% of the gross area below 6.6 m in each of 16 community watersheds (97,037 ha).",
        "required_layer": "Community watershed polygons and height tracking",
        "local_status": "no local TSA 11 watershed payload",
        "status": "deferred",
        "consequence": "No equivalent-clearcut-area cap is applied.",
    },
    {
        "constraint": "Mule deer winter range",
        "dpkg_rule": "At least 25% of the DWR zone >20 m thermal cover and less than 20% of the DWR zone <3 m (173,446 ha).",
        "required_layer": "Mule deer winter range polygons",
        "local_status": "no local TSA 11 UWR payload",
        "status": "deferred",
        "consequence": "No mule deer thermal-cover constraint is applied.",
    },
    {
        "constraint": "Mountain caribou modified harvest and corridor",
        "dpkg_rule": "GAR U-3-004 modified harvest zone 68,112 ha (at least 1,800 ha excluded) and corridor 5,692 ha (33% suitable habitat); no-harvest zones are embedded.",
        "required_layer": "Caribou zone polygons and habitat suitability",
        "local_status": "no-harvest netdown is embedded; modified/corridor layers are not local",
        "status": "deferred",
        "consequence": "No modified-harvest or corridor constraint is applied.",
    },
    {
        "constraint": "Fisheries sensitive watersheds",
        "dpkg_rule": "Proposed FSWs (Sinmax, Barriere, Louis, Lemieux, Deadman, Adams upstream) with a maximum 20% below 3 m; not legally established, sensitivity only.",
        "required_layer": "FSW polygons",
        "local_status": "no local FSW payload",
        "status": "deferred",
        "consequence": "No FSW constraint is applied.",
    },
    {
        "constraint": "OGMA, riparian, WTR and WHA verification",
        "dpkg_rule": "OGMA 234,400 ha, riparian buffers, 1.9% WTR and 412 ha WHA are embedded in the THLB or yield curves.",
        "required_layer": "OGMA, riparian, WTP and WHA polygons",
        "local_status": "netdown is embedded; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; these constraints are not re-verified spatially.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Non-recoverable losses (NRL)",
        "dpkg_rule": "The 2014 data package leaves Table 28 TBD; the 2016 rationale states 116,000 m3/yr from the district review, versus 100,000 m3/yr used in the base case (16,000 m3/yr underestimate).",
        "status": "deferred",
        "consequence": "The 10-year harvest partition does not model growing stock, so NRL is not deducted.",
    },
    {
        "constraint": "Dead pine and grade 4",
        "dpkg_rule": "The base case harvested 450,000 m3/yr from dead pine in the first decade and the rationale reduced the short-term forecast by 150,000 m3 for grade 4 credits.",
        "status": "deferred",
        "consequence": "The tactical plan uses live volume only and does not model dead pine or grade 4.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Deciduous-leading stand partition",
        "dpkg_rule": "The 2008 AAC had a 20,000 m3/yr deciduous partition; the 2016 rationale discontinued it and deciduous-leading stands remain excluded from the THLB.",
        "status": "not modelled",
        "consequence": "No deciduous partition is enforced; deciduous volume is not in the tactical plan.",
    },
    {
        "constraint": "Natural disturbance outside the THLB",
        "dpkg_rule": "The base case does not model natural disturbance outside the THLB; a sensitivity analysis uses Biodiversity Guidebook return intervals.",
        "status": "not modelled",
        "consequence": "Forest cover constraints are not adjusted for natural disturbance outside the THLB.",
    },
    {
        "constraint": "Mule deer GAR order (2014 draft)",
        "dpkg_rule": "A new mule deer GAR order was expected in 2014; the base case models the KLRMP thermal-cover requirement and the GAR order is a sensitivity.",
        "status": "not modelled",
        "consequence": "No draft GAR order constraint is applied.",
    },
]

if not PARTITION_ENFORCED:
    DEFERRED_ASPATIAL.insert(
        0,
        {
            "constraint": "Cedar/hemlock partition",
            "dpkg_rule": "200,000 m3/yr of the AAC is attributable to cedar-leading and hemlock-leading stands older than 140 years; the partition is maintained in the 2016 determination.",
            "status": "deferred",
            "consequence": "The cost-minimizing plan harvests only about 10,974 m3/yr from CW/HW-leading stands older than 140 years, far below the 200,000 m3/yr partition.",
        },
    )
else:
    APPLIED.append(
        {
            "constraint": "Cedar/hemlock partition",
            "value": "200,000 m3/yr from CW/HW-leading stands older than 140 years, assigned to BC-SAW-167; the five mill sawlog targets total 1,900,000 m3/yr and the partition adds 200,000 m3/yr.",
            "status": "applied",
            "evidence": "tsa11_tactical_partition/out/result.json",
        }
    )

DATA_AVAILABILITY = {
    "tsa11_data_package": "present (11tsdp_14.pdf and extracted text, September 2014)",
    "tsa11_aac_rationale_2016": "present (11tsra2016_2.pdf and extracted text, May 2016)",
    "tsa11_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "present (official TSA 11 model universe)",
    "vqo": "missing",
    "ogma": "missing (embedded in THLB)",
    "riparian": "missing (embedded in THLB)",
    "uwh": "missing (mule deer and caribou layers not local)",
    "wildlife_tree_patches": "missing (1.9% aspatial reduction embedded)",
    "community_watersheds": "missing",
    "fsw": "missing",
    "caribou": "missing (no-harvest netdown embedded)",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa11.constraint_register.v1",
        "tsa": "11",
        "tsa_name": "Kamloops",
        "region": "South",
        "source": "Kamloops TSA Data Package, September 2014; Kamloops TSA AAC Rationale, May 2016",
        "principle": (
            "The official reconstructed THLB (931,373 ha) already embeds the "
            "land-base netdowns, including OGMA, mountain caribou no-harvest, "
            "WHA, riparian, unstable terrain, low-site and deciduous exclusions. "
            "Do not reapply them. Apply only constraints with a local payload and "
            "a clear tactical representation."
        ),
        "thlb": {"aflb_ha": 1_686_363, "thlb_ha": 931_373, "embedded": THLB_EMBEDDED},
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_live_dead_partition",
            "note": "No live/dead partition. Dead pine (450,000 m3/yr in the first decade) and grade 4 (150,000 m3) are embedded in the AAC but not in the live-volume tactical plan.",
        },
        "partitions": {
            "aac_m3_per_year": 2_100_000,
            "previous_aac_m3_per_year": 2_300_000,
            "cedar_hemlock_m3_per_year": 200_000,
            "cedar_hemlock_enforced": PARTITION_ENFORCED,
            "note": "The 200,000 m3/yr cedar/hemlock partition is maintained; the deciduous partition was discontinued in 2016.",
        },
        "conclusion": (
            "The TSA 11 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the 2,100,000 m3/yr AAC, the five-mill set, "
            "native TSR ages/utilization, the multi-mill route, and the 10-year "
            "FHOPS tactical plan. The 200,000 m3/yr cedar/hemlock partition is "
            + ("enforced in a separate partition variant. " if PARTITION_ENFORCED else "deferred; the base plan harvests about 10,974 m3/yr from those stands. ")
            + "VQO, adjacency/patch size, community watersheds, mule deer winter "
            "range, mountain caribou modified/corridor, FSW and riparian/WTR/WHA "
            "verification are deferred because the local payloads are missing. "
            "NRL and dead pine/grade 4 are deferred aspatial constraints; the "
            "deciduous partition, natural disturbance outside the THLB and the "
            "draft mule deer GAR order are not modelled."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = ["| Constraint | TSA 11 rule / value | Status | Evidence |", "|---|---|---|---|"]
    for x in APPLIED:
        applied_rows.append(f"| {x['constraint']} | {x['value']} | **{x['status']}** | {x['evidence']} |")
    spatial_rows = ["| Constraint | TSA 11 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_SPATIAL:
        spatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    aspatial_rows = ["| Constraint | TSA 11 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_ASPATIAL:
        aspatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    nm_rows = ["| Constraint | TSA 11 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in NOT_MODELLED:
        nm_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **not modelled** | {x['consequence']} |")
    embedded_rows = ["| Embedded THLB netdown |", "|---|"] + [f"| {x} |" for x in THLB_EMBEDDED]
    p = register["partitions"]
    md = f"""# TSA 11 constraint register — Kamloops

Source: {register['source']}.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## AAC

| Item | Value |
|---|---:|
| AAC from 2021-05-05 | **{p['aac_m3_per_year']:,} m³/yr** |
| AAC 2016-2021 | {p['previous_aac_m3_per_year']:,} m³/yr |
| Cedar/hemlock partition | {p['cedar_hemlock_m3_per_year']:,} m³/yr |
| Partition enforced | **{p['cedar_hemlock_enforced']}** |

{p['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 11 data package | {DATA_AVAILABILITY['tsa11_data_package']} |
| TSA 11 AAC rationale | {DATA_AVAILABILITY['tsa11_aac_rationale_2016']} |
| TSA 11 TSR instance | {DATA_AVAILABILITY['tsa11_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| UWR / WHA | {DATA_AVAILABILITY['uwh']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| Community watersheds | {DATA_AVAILABILITY['community_watersheds']} |
| Fisheries sensitive watersheds | {DATA_AVAILABILITY['fsw']} |
| Caribou | {DATA_AVAILABILITY['caribou']} |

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
    print(json.dumps({"json": str(OUT_JSON), "markdown": str(OUT_MD), "partition_enforced": PARTITION_ENFORCED, "embedded": len(THLB_EMBEDDED), "applied": len(APPLIED), "deferred_spatial": len(DEFERRED_SPATIAL), "deferred_aspatial": len(DEFERRED_ASPATIAL), "not_modelled": len(NOT_MODELLED)}, indent=2))


if __name__ == "__main__":
    main()
