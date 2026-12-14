#!/usr/bin/env python3
"""Build the TSA 12 (Kispiox) constraint register.

Sources: Kispiox TSA AAC Rationale, July 2026 (kispiox_aac_rationale.pdf);
Kispiox TSA Data Package v4.1, 2007 (kispiox_data_package_v4.1.pdf) for
historical layer detail. The register separates constraints embedded in the
official THLB, constraints applied in the TSA 12 tactical build, spatial
constraints deferred for missing local payloads, and aspatial constraints not
modelled.
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa12_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA12_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Non-provincial lands (FNWLs, TFLs, community forests, woodlots, private, federal, Nisga'a)",
    "FNWL N3A overlap (26,318 ha; base case THLB overestimated 9.9%, accounted in AAC)",
    "Physically inoperable areas (163,025 ha)",
    "Economically inoperable and remote areas (218,971 ha; 372,611 ha excluded after overlap)",
    "Old growth management areas (81,612 ha)",
    "Core ecosystems in the West Babine SRMP (19,664 ha)",
    "Red- and blue-listed ecological communities (1,231 ha; excluded in error, AAC +0.5%)",
    "Riparian management areas (33,148 ha gross; 4,865 ha net THLB exclusion)",
    "Mountain goat UWR U-6-006 (100% of forested area)",
    "Existing wildlife tree retention areas (10,979 ha gross; 7,927 ha net)",
    "Archaeological sites protected under the Heritage Conservation Act (4,149 ha)",
    "Dominion Telegraph Trail and Gitanyow Grease Trail corridors (75% excluded; 25% of 200 m corridor retained)",
    "Low-site and problem forest types",
    "Roads, trails and landings",
    "Future wildlife tree retention (7,775 ha over the analysis horizon)",
]

APPLIED = [
    {
        "constraint": "AAC",
        "value": "AAC 496,000 m3/yr effective 2026-07-02; no partitions. The current AAC before the determination was 987,636 m3/yr after FNWL N3A.",
        "status": "applied",
        "evidence": "tsa12_tactical/summary.json",
    },
    {
        "constraint": "Mill set",
        "value": "BC-SAW-1437 (Kitwanga), BC-SAW-352 (Smithers), BC-SAW-680 (Houston, proxy for the Burns Lake direction).",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa12_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "7,311-block pool; FHOPS optimal. 4,960,000 m3 over 10 years at 496,000 m3/yr.",
        "status": "applied",
        "evidence": "tsa12_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Compiled-tsr curves; native minimum harvestable ages and utilization; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "7,311 blocks, 128 component bridges (26.4 km), 9,897.8 km spurs, 3 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa12_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "TAP priority old-growth deferral areas",
        "dpkg_rule": "21,103 ha of supported deferral areas (18,442 ha unprotected); about 30% of old forest in the THLB. Included in the THLB in the base case; exclusion sensitivity reduces timber supply 6.9%.",
        "required_layer": "TAP deferral polygons and First Nations support areas",
        "local_status": "no local TSA 12 TAP payload",
        "status": "deferred",
        "consequence": "The plan may harvest in areas that are under voluntary old-growth deferral.",
    },
    {
        "constraint": "Moose UWR 6-040 (Xadda Moose - Cranberry, Kitwanga, Nangeese)",
        "dpkg_rule": "Approved March 20, 2025; not in the base case. Core winter habitat exclusion plus retention and managed-stand yield reductions reduce timber supply by 6.9%.",
        "required_layer": "Moose UWR 6-040 polygons and habitat attributes",
        "local_status": "no local moose UWR payload",
        "status": "deferred",
        "consequence": "No moose winter-range constraint is applied; the AAC already accounts for the 6.9% overestimate.",
    },
    {
        "constraint": "Grizzly bear road density and seral habitat",
        "dpkg_rule": "Kispiox/West Babine SRMP legal objectives (100 m no-alteration buffers, mature seral, 20% road density >0.6 km/km2 in Shedin/Hanawald) are partially modelled; sensitivity reduces timber supply 13.7% (road density) or 14.3% (seral).",
        "required_layer": "Grizzly assessment watersheds and road-density layer",
        "local_status": "no local grizzly/road-density payload",
        "status": "deferred",
        "consequence": "No grizzly road-density or seral cap is applied.",
    },
    {
        "constraint": "Hydrological integrity / equivalent clearcut area",
        "dpkg_rule": "ECA maximums in 4th Order Watersheds, community watersheds and mid-sized watersheds per the KEWP and SRMPs.",
        "required_layer": "4th Order Watersheds and ECA recovery curves",
        "local_status": "no local watershed/ECA payload",
        "status": "deferred",
        "consequence": "No ECA cap is applied.",
    },
    {
        "constraint": "Visual quality, patch size and ecosystem networks",
        "dpkg_rule": "Visual quality objectives, patch-size distribution and ecosystem-network cover constraints are listed as accepted factors and modelled in the base case.",
        "required_layer": "VQO, patch-size and ecosystem-network polygons",
        "local_status": "no local TSA 12 payload",
        "status": "deferred",
        "consequence": "No visual, patch-size or ecosystem-network cap is applied.",
    },
    {
        "constraint": "OGMA, core ecosystem, riparian and WTR verification",
        "dpkg_rule": "OGMA 81,612 ha, core ecosystems 19,664 ha, riparian 4,865 ha net and WTR 7,927 ha existing are embedded in the THLB.",
        "required_layer": "OGMA, core ecosystem, riparian and WTP polygons",
        "local_status": "netdown is embedded; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; these constraints are not re-verified spatially.",
    },
    {
        "constraint": "Cedar management and Gitanyow cedar stands",
        "dpkg_rule": "About 697 ha of Gitanyow Cedar Stand Reserves are retained in the THLB with no more than 15% below 40 years; current cedar harvest is 33,500 m3/yr vs about 15,000 m3/yr sustainable; no cedar partition.",
        "required_layer": "Cedar stand reserves and cedar volume by block",
        "local_status": "no local cedar layer; the compiled dataset has no cedar product split",
        "status": "deferred",
        "consequence": "No cedar volume cap or partition is applied.",
    },
    {
        "constraint": "Post-1846 cultural heritage and Wilp boundaries",
        "dpkg_rule": "A 50 m no-harvest reserve on Wilp boundaries reduces timber supply 1.5%; post-1846 cultural features are not explicitly excluded.",
        "required_layer": "SCHRIMP cultural features and Wilp boundaries",
        "local_status": "no local cultural heritage payload",
        "status": "deferred",
        "consequence": "No cultural-heritage or Wilp-boundary reserve is applied.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Dead potential volume",
        "dpkg_rule": "Dead potential is estimated at an additional 16.3% of green volume; about 11.4% of cut-accountable volume historically; cedar is about 2.8% of dead potential and the short-term harvest may be underestimated by up to 0.5%.",
        "status": "deferred",
        "consequence": "The tactical plan uses live volume only and does not model dead potential or grade 4.",
    },
    {
        "constraint": "Forest inventory yield overestimate",
        "dpkg_rule": "The 2026 rationale concludes natural-stand yields are overestimated by 3.8%.",
        "status": "deferred",
        "consequence": "The tactical plan uses the compiled TSR curves; the AAC already accounts for the 3.8% overestimate.",
    },
    {
        "constraint": "Western balsam bark beetle (WBB)",
        "dpkg_rule": "Not accounting for the full WBB impact overestimates timber supply by 1.5%.",
        "status": "deferred",
        "consequence": "The tactical plan does not model future WBB mortality; the AAC already accounts for 1.5%.",
    },
    {
        "constraint": "Harvest scheduling / two remote geographic areas",
        "dpkg_rule": "Two geographic areas with high infrastructure costs were assumed to contribute to timber supply in the base case; excluding them is an unquantified overestimate.",
        "status": "deferred",
        "consequence": "The tactical plan may select blocks in areas that are not economically accessible.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "AAC partitions",
        "dpkg_rule": "The 2008 determination included a 177,000 m3/yr partition for geographically remote areas; the 2026 determination includes no partitions.",
        "status": "not modelled",
        "consequence": "No remote-area, cedar, old-growth or sawlog partition is enforced.",
    },
    {
        "constraint": "Deciduous / cottonwood partition",
        "dpkg_rule": "Deciduous and cottonwood are present but no deciduous partition is included in the 2026 AAC.",
        "status": "not modelled",
        "consequence": "Deciduous volume is not separated or constrained.",
    },
    {
        "constraint": "Red- and blue-listed plants and animals",
        "dpkg_rule": "No legal objectives for individual red- and blue-listed plants and animals; licensees protect occurrences operationally.",
        "status": "not modelled",
        "consequence": "No species-specific constraint is applied beyond the ecological-community THLB exclusion.",
    },
    {
        "constraint": "Pine mushroom habitat",
        "dpkg_rule": "Pine mushroom habitat is listed as an accepted factor; the 2026 rationale does not quantify a separate constraint.",
        "status": "not modelled",
        "consequence": "No pine mushroom habitat constraint is applied.",
    },
]

DATA_AVAILABILITY = {
    "tsa12_aac_rationale_2026": "present (kispiox_aac_rationale.pdf and extracted text, July 2026)",
    "tsa12_data_package_2007": "present (kispiox_data_package_v4.1.pdf and extracted text)",
    "tsa12_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "partial: official 2007/2009 THLB layer covers 49% of AFLB and is 35.9% above the 2026 THLB; instance calibrated to 265,619 ha",
    "vqo": "missing",
    "ogma": "missing (embedded in THLB)",
    "riparian": "missing (embedded in THLB)",
    "uwh": "missing (goat embedded; moose UWR not local)",
    "wildlife_tree_patches": "missing (embedded in THLB)",
    "tap_deferral": "missing",
    "grizzly": "missing",
    "hydrology": "missing",
    "cultural_heritage": "missing",
    "cedar": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa12.constraint_register.v1",
        "tsa": "12",
        "tsa_name": "Kispiox",
        "region": "North",
        "source": "Kispiox TSA AAC Rationale, July 2026; Kispiox TSA Data Package v4.1, 2007",
        "principle": (
            "The official reconstructed THLB (265,619 ha) already embeds the "
            "land-base netdowns, including OGMA, core ecosystems, goat UWR, "
            "riparian, WTR, archaeological sites, inoperable and low-site "
            "exclusions. Do not reapply them. Apply only constraints with a "
            "local payload and a clear tactical representation."
        ),
        "thlb": {"aflb_ha": 762_961, "thlb_ha": 265_619, "embedded": THLB_EMBEDDED},
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_live_dead_partition",
            "note": "No live/dead partition. Dead potential is 16.3% of green volume, but the base case assumed no contribution; cedar is about 2.8% of dead potential.",
        },
        "partitions": {
            "aac_m3_per_year": 496_000,
            "current_aac_before_determination_m3_per_year": 987_636,
            "base_case_m3_per_year": 654_200,
            "note": "No partitions in the 2026 determination. The 2008 remote-area partition of 177,000 m3/yr was not continued.",
        },
        "conclusion": (
            "The TSA 12 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the 496,000 m3/yr AAC, the three-mill set, "
            "native TSR ages/utilization, the multi-mill route, and the 10-year "
            "FHOPS tactical plan. TAP old-growth deferrals, moose UWR 6-040, "
            "grizzly road density/seral, hydrological ECA, visual/patch-size/"
            "ecosystem-network, OGMA/riparian/WTR verification, cedar management "
            "and cultural heritage are deferred because the local payloads are "
            "missing. Dead potential, inventory yield, WBB and remote-area "
            "harvest scheduling are deferred aspatial constraints; AAC "
            "partitions, deciduous, listed species and pine mushroom habitat "
            "are not modelled."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = ["| Constraint | TSA 12 rule / value | Status | Evidence |", "|---|---|---|---|"]
    for x in APPLIED:
        applied_rows.append(f"| {x['constraint']} | {x['value']} | **{x['status']}** | {x['evidence']} |")
    spatial_rows = ["| Constraint | TSA 12 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_SPATIAL:
        spatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    aspatial_rows = ["| Constraint | TSA 12 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_ASPATIAL:
        aspatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    nm_rows = ["| Constraint | TSA 12 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in NOT_MODELLED:
        nm_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **not modelled** | {x['consequence']} |")
    embedded_rows = ["| Embedded THLB netdown |", "|---|"] + [f"| {x} |" for x in THLB_EMBEDDED]
    p = register["partitions"]
    md = f"""# TSA 12 constraint register — Kispiox

Source: {register['source']}.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## AAC

| Item | Value |
|---|---:|
| AAC from 2026-07-02 | **{p['aac_m3_per_year']:,} m³/yr** |
| Current AAC before determination | {p['current_aac_before_determination_m3_per_year']:,} m³/yr |
| Base case | {p['base_case_m3_per_year']:,} m³/yr |
| Partitions | None |

{p['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 12 2026 AAC rationale | {DATA_AVAILABILITY['tsa12_aac_rationale_2026']} |
| TSA 12 2007 data package | {DATA_AVAILABILITY['tsa12_data_package_2007']} |
| TSA 12 TSR instance | {DATA_AVAILABILITY['tsa12_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA / core ecosystems | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| UWR / WHA | {DATA_AVAILABILITY['uwh']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| TAP deferral areas | {DATA_AVAILABILITY['tap_deferral']} |
| Grizzly habitat | {DATA_AVAILABILITY['grizzly']} |
| Hydrology / ECA | {DATA_AVAILABILITY['hydrology']} |
| Cultural heritage | {DATA_AVAILABILITY['cultural_heritage']} |
| Cedar | {DATA_AVAILABILITY['cedar']} |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

{chr(10).join(aspatial_rows)}

## Not modelled

{chr(10).join(nm_rows)}

## Embedded THLB netdowns (do not reapply)

{chr(10).join(embedded_rows)}

The official reconstructed THLB is **{register['thlb']['thlb_ha']:,} ha**;
AFLB is **{register['thlb']['aflb_ha']:,} ha**. The official 2007/2009 THLB layer
covers only 49% of the AFLB and is 35.9% above the 2026 THLB; the instance is
calibrated to 265,619 ha.

## Live/dead

**{register['live_dead']['status']}** — {register['live_dead']['note']}

## Conclusion

{register['conclusion']}
"""
    OUT_MD.write_text(md)
    print(json.dumps({"json": str(OUT_JSON), "markdown": str(OUT_MD), "embedded": len(THLB_EMBEDDED), "applied": len(APPLIED), "deferred_spatial": len(DEFERRED_SPATIAL), "deferred_aspatial": len(DEFERRED_ASPATIAL), "not_modelled": len(NOT_MODELLED)}, indent=2))


if __name__ == "__main__":
    main()
