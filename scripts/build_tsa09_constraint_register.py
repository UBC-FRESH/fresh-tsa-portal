#!/usr/bin/env python3
"""Build the TSA 09 (Invermere) constraint register.

Sources: Invermere TSA Data Package, October 2015 (09tsdp15.pdf); Invermere
TSA AAC Rationale, June 2017 (09ts2017ra.pdf). The register separates
constraints embedded in the official THLB, constraints applied in the TSA 09
tactical build, spatial constraints deferred for missing local payloads, and
aspatial constraints not modelled.
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa09_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA09_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Area-based tenures not managed within the TSA AAC (TFL 14, CFAs, WL, FNWL, private, federal)",
    "Protected areas, parks, conservancies, UREP and miscellaneous reserves",
    "Non-forest and non-productive forest",
    "Non-commercial cover",
    "Inoperable areas (slope >70% 100%; slope 40-70% 50%)",
    "Low-site stands by leading species and slope (Table 14)",
    "Minimum stand criteria for timber harvesting (Table 13)",
    "Non-merchantable forest types: deciduous 100%, whitebark pine 100%, cedar/hemlock >200 yr 100%, subalpine fir >200 yr 100%",
    "Problem forest types: class 1 80%, class 2 35%, class 3 18%, class 4 29% removed; classes 2-4 partly retained with extended rotations",
    "Terrain stability: P/IV in community watersheds 95%, U/V in community watersheds 100%, P/IV outside 5%, U/V outside 95%",
    "Roads, trails and landings (10,059 ha existing + 3,629 ha future)",
    "Old growth management areas (100%)",
    "Woodland caribou UWR U-4-013 (100%)",
    "No-harvest wildlife habitat areas 4-002 and 4-081 to 4-085 (100%)",
    "Riparian reserve and management zones (streams, wetlands, lakes)",
    "Community watershed terrain classes (P/IV 95%, U/V 100%)",
    "Wildlife tree retention (6% yield-curve reduction)",
]

APPLIED = [
    {
        "constraint": "AAC",
        "value": "AAC 424,800 m3/yr from 2022-06-30; 496,720 m3/yr for 2017-2022. No AAC partitions. The determination accounts for a 4.8% PFT overestimate and a 5.8% dead-potential underestimate.",
        "status": "applied",
        "evidence": "tsa09_tactical/summary.json",
    },
    {
        "constraint": "Mill set",
        "value": "BC-SAW-141 (Radium Hot Springs), BC-SAW-132 (Elko), BC-SAW-456 (Cranbrook).",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa09_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "12,689-block pool; FHOPS optimal. 4,248,000 m3 over 10 years at 424,800 m3/yr.",
        "status": "applied",
        "evidence": "tsa09_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Compiled-tsr curves; Table 21 utilization and Table 22 minimum harvestable ages; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "12,689 blocks, 613 component bridges (69.8 km), 7,162.9 km spurs, 3 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa09_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Visual quality objectives",
        "dpkg_rule": "Table 30 maximum alteration by VAC: retention 0.1/0.7/1.5%, partial retention 1.6/4.3/7.0%, modification 7.1/12.5/18.0%; Table 31 P2P ratios and VEG heights by slope class.",
        "required_layer": "Visual landscape inventory / VQO polygons",
        "local_status": "no local TSA 09 VQO payload",
        "status": "deferred",
        "consequence": "No per-visual-polygon cap is applied.",
    },
    {
        "constraint": "Green-up and adjacency",
        "dpkg_rule": "Table 29: ERDZ timber zone maximum 33% below 2 years; IRM zones maximum 33% below 12 years (2.5 m trees).",
        "required_layer": "Landscape unit / IRM zone and harvested-area height tracking",
        "local_status": "no assembled TSA 09 LU/IRM layer",
        "status": "deferred",
        "consequence": "No green-up/adjacency cap is applied.",
    },
    {
        "constraint": "Mature plus old and old seral",
        "dpkg_rule": "Table 32 mature/old seral targets by BEC subzone and NDT (e.g. ESSF wm/wmu old 19/36/54%, IDF dm2 old 17/34/51%).",
        "required_layer": "BEC/NDT seral classification and OGMA membership",
        "local_status": "OGMA netdown is embedded in the official THLB; seral targets are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; mature/old seral targets are not verified.",
    },
    {
        "constraint": "UWR U-4-006 forest cover",
        "dpkg_rule": "Table 34: mature cover 10-20% >100 years and snow-interception cover 10-30% >60 years by habitat type.",
        "required_layer": "UWR U-4-006 habitat-type polygons",
        "local_status": "U-4-013 caribou netdown is embedded; U-4-006 forest cover is not local",
        "status": "deferred",
        "consequence": "No UWR forest-cover constraint is applied.",
    },
    {
        "constraint": "Community and domestic watershed forest cover",
        "dpkg_rule": "Maximum 30% of the CFLB below 6 m within each community or domestic watershed.",
        "required_layer": "Community/domestic watershed polygons and height tracking",
        "local_status": "terrain-class netdown is embedded; watershed forest-cover constraint is not local",
        "status": "deferred",
        "consequence": "No equivalent-clearcut-area cap is applied.",
    },
    {
        "constraint": "Steep-slope harvest distribution",
        "dpkg_rule": "The rationale expects future harvesting to resume a distribution that matches the terrain profile of the THLB (class 2 slopes 40-70%).",
        "required_layer": "Per-block slope/operability class",
        "local_status": "no slope class in the tactical dataset",
        "status": "deferred",
        "consequence": "The plan may concentrate harvest on flatter terrain, as the rationale warns.",
    },
    {
        "constraint": "Riparian, WTR and WHA verification",
        "dpkg_rule": "Riparian reserve/management zones, 6% wildlife tree retention and no-harvest WHA are embedded in the THLB or yield curves.",
        "required_layer": "Riparian, WTP and WHA polygons",
        "local_status": "netdown/yield reduction is embedded; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; these constraints are not re-verified spatially.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Non-recoverable losses (NRL)",
        "dpkg_rule": "Table 24: 14,811 m3/yr average annual unsalvaged loss.",
        "status": "deferred",
        "consequence": "The 10-year harvest partition does not model growing stock, so NRL is not deducted.",
    },
    {
        "constraint": "Dead potential / grade 4 volume",
        "dpkg_rule": "The rationale estimates dead potential at about 5.8% of cut-accountable volume and accounts for it in the AAC; the live yield tables do not record it.",
        "status": "deferred",
        "consequence": "The tactical plan uses live volume only and does not model grade 4/dead recovery.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Harvest priority sequence",
        "dpkg_rule": "Table 23: first stands with >50% lodgepole pine, second open range/open forest restoration, third oldest first.",
        "status": "not modelled",
        "consequence": "The tactical plan optimizes delivered cost and does not enforce the TSR harvest priority sequence.",
    },
    {
        "constraint": "Problem forest type (PFT) partition / priority",
        "dpkg_rule": "The data package created a PFT partition to encourage rehabilitation; the 2017 rationale concluded all PFT classes should have been excluded and adjusted the AAC downward by 4.8%.",
        "status": "not modelled",
        "consequence": "No PFT volume target or priority is enforced; the AAC already reflects the PFT overestimate.",
    },
    {
        "constraint": "Fire-maintained ecosystem restoration (FMER) partition",
        "dpkg_rule": "The previous 5,000 m3/yr FMER partition was removed in the 2017 determination; restoration remains a harvest priority.",
        "status": "not modelled",
        "consequence": "No FMER volume partition or priority is enforced.",
    },
    {
        "constraint": "Patch size distribution",
        "dpkg_rule": "Green-up requirements can be waived when licensees manage for KBLUPO patch-size distribution; patch size is not modelled directly.",
        "status": "not modelled",
        "consequence": "No patch-size cap is enforced.",
    },
    {
        "constraint": "Grizzly bear habitat and connectivity",
        "dpkg_rule": "The data package states there will be no explicit modelling of bear habitat; it is managed through ground operations.",
        "status": "not modelled",
        "consequence": "No grizzly habitat or road-density constraint is applied.",
    },
]

DATA_AVAILABILITY = {
    "tsa09_data_package": "present (09tsdp15.pdf and extracted text, October 2015)",
    "tsa09_aac_rationale": "present (09ts2017ra.pdf and extracted text, June 2017)",
    "tsa09_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "present (official 2016 THLB layer)",
    "vqo": "missing",
    "ogma": "missing (embedded in THLB)",
    "riparian": "missing (embedded in THLB)",
    "uwh": "missing (U-4-013 embedded; U-4-006 not local)",
    "wildlife_tree_patches": "missing (6% yield reduction embedded)",
    "community_watersheds": "missing (terrain netdown embedded; forest cover not local)",
    "slope_class": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa09.constraint_register.v1",
        "tsa": "09",
        "tsa_name": "Invermere",
        "region": "South",
        "source": "Invermere TSA Data Package, October 2015; Invermere TSA AAC Rationale, June 2017",
        "principle": (
            "The official reconstructed THLB (195,614 ha) already embeds the "
            "land-base netdowns, including OGMA, caribou UWR, no-harvest WHA, "
            "riparian, terrain stability, low-site, inoperable and road "
            "exclusions. Do not reapply them. Apply only constraints with a "
            "local payload and a clear tactical representation."
        ),
        "thlb": {"aflb_ha": 577_004, "thlb_ha": 195_614, "embedded": THLB_EMBEDDED},
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_live_dead_partition",
            "note": "The AAC has no live/dead partition; dead potential is about 5.8% of cut-accountable volume and is embedded in the determination.",
        },
        "partitions": {
            "aac_m3_per_year": 424_800,
            "previous_aac_m3_per_year": 496_720,
            "note": "No AAC partitions. The FMER partition was removed in 2017; PFT is a harvest priority, not an AAC partition.",
        },
        "conclusion": (
            "The TSA 09 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the AAC, the three-mill set, native TSR "
            "ages/utilization, the multi-mill route, and the 10-year FHOPS "
            "tactical plan. VQO, green-up/adjacency, mature/old seral, UWR "
            "U-4-006, community-watershed cover, steep-slope distribution and "
            "riparian/WTR/WHA verification are deferred because the local "
            "payloads are missing. NRL and dead potential are deferred "
            "aspatial constraints; the harvest priority sequence, PFT/FMER "
            "priorities, patch size and grizzly habitat are not modelled."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = ["| Constraint | TSA 09 rule / value | Status | Evidence |", "|---|---|---|---|"]
    for x in APPLIED:
        applied_rows.append(f"| {x['constraint']} | {x['value']} | **{x['status']}** | {x['evidence']} |")
    spatial_rows = ["| Constraint | TSA 09 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_SPATIAL:
        spatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    aspatial_rows = ["| Constraint | TSA 09 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_ASPATIAL:
        aspatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    nm_rows = ["| Constraint | TSA 09 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in NOT_MODELLED:
        nm_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **not modelled** | {x['consequence']} |")
    embedded_rows = ["| Embedded THLB netdown |", "|---|"] + [f"| {x} |" for x in THLB_EMBEDDED]
    p = register["partitions"]
    md = f"""# TSA 09 constraint register — Invermere

Source: {register['source']}.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## AAC

| Item | Value |
|---|---:|
| AAC from 2022-06-30 | **{p['aac_m3_per_year']:,} m³/yr** |
| AAC 2017-2022 | {p['previous_aac_m3_per_year']:,} m³/yr |
| Partitions | None |

{p['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 09 data package | {DATA_AVAILABILITY['tsa09_data_package']} |
| TSA 09 AAC rationale | {DATA_AVAILABILITY['tsa09_aac_rationale']} |
| TSA 09 TSR instance | {DATA_AVAILABILITY['tsa09_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA / seral | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| UWR / WHA | {DATA_AVAILABILITY['uwh']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| Community watersheds | {DATA_AVAILABILITY['community_watersheds']} |
| Slope class | {DATA_AVAILABILITY['slope_class']} |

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
