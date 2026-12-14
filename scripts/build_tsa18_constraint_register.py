#!/usr/bin/env python3
"""Build the TSA 18 (Merritt) constraint register.

Source: Merritt TSA AAC Rationale, March 2016 (merritt_tsa_rationale.pdf).
The 2016 determination set 1,500,000 m3/yr for 2016-2021 and 1,200,000 m3/yr
from 2021-03-30.
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa18_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA18_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Community forest agreements, woodlots, private land, non-productive areas and lineal features",
    "Existing roads, trails and landings (19,841 ha net)",
    "Environmentally sensitive areas (48,000 ha) and inoperable areas (35,000 ha)",
    "Known archaeological sites (2,160 ha gross; 588 ha net THLB)",
    "Old growth management areas (114,467 ha gross; 56,758 ha net THLB)",
    "Wildlife habitat areas (3,645 ha net; 34 new Williamson's sapsucker WHAs add 995 ha)",
    "Ungulate winter range area reduction (48,868 ha cover requirement; 5,703 ha deficit)",
    "Riparian buffers (underestimated by about 1%)",
    "Wildlife tree retention (4% FSP plus 8.1% additional actual retention)",
    "Visual quality objectives (about 16% of the TSA)",
    "Community watersheds (9 watersheds, about 10,000 ha, 1.7% of THLB; not modelled)",
    "Stoyoma Mountain (6,969 ha, 1.25% of THLB) and Missezula XeXe (619 ha) included in the THLB",
    "Grizzly bear WHAs 8-083 to 8-089 and other species WHAs",
    "MPB dead pine (about 1.5 million m3 potentially salvageable; outside the live AAC)",
]

APPLIED = [
    {
        "constraint": "AAC",
        "value": "AAC 1,200,000 m3/yr from 2021-03-30; the 2016 determination set 1,500,000 m3/yr for 2016-2021 and 1,200,000 m3/yr thereafter. No AAC partitions.",
        "status": "applied",
        "evidence": "tsa18_tactical/summary.json",
    },
    {
        "constraint": "Mill set",
        "value": "BC-SAW-535 (Merritt), BC-SAW-309 (Princeton), BC-SAW-1335 (West Kelowna).",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa18_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "20,000-block sample; FHOPS optimal. 12,000,000 m3 over 10 years at 1,200,000 m3/yr.",
        "status": "applied",
        "evidence": "tsa18_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Compiled-tsr curves; native minimum harvestable criteria and utilization; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "20,000 blocks, 1,313 component bridges (361.4 km), 9,287.8 km spurs, 3 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa18_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Stoyoma Mountain and Missezula XeXe cultural areas",
        "dpkg_rule": "Stoyoma (6,969 ha, 1.25% of THLB) and XeXe (619 ha) are included in the THLB; excluding Stoyoma reduces short/mid-term supply 1.25%/2.25%.",
        "required_layer": "Stoyoma and XeXe boundary polygons",
        "local_status": "no local cultural-area boundary",
        "status": "deferred",
        "consequence": "The plan may harvest in the Stoyoma/XeXe areas.",
    },
    {
        "constraint": "OGMA, WHA, UWR, riparian and WTR verification",
        "dpkg_rule": "OGMA 56,758 ha net, WHA 3,645 ha net, UWR 48,868 ha cover and riparian/WTR reductions are embedded in the THLB.",
        "required_layer": "OGMA, WHA, UWR, riparian and WTP polygons",
        "local_status": "netdown is embedded; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; these constraints are not re-verified spatially.",
    },
    {
        "constraint": "Visual quality objectives",
        "dpkg_rule": "VQOs cover about 16% of the TSA and were modelled as per-polygon cover constraints.",
        "required_layer": "Visual polygon inventory",
        "local_status": "no local VQO payload",
        "status": "deferred",
        "consequence": "No visual quality cap is applied.",
    },
    {
        "constraint": "Community watersheds",
        "dpkg_rule": "Nine designated community watersheds (about 10,000 ha; 1.7% of THLB) were not modelled; including them would reduce the base case by up to 1%.",
        "required_layer": "Community watershed polygons and ECA layer",
        "local_status": "no local watershed payload",
        "status": "deferred",
        "consequence": "No community-watershed ECA cap is applied.",
    },
    {
        "constraint": "Draft fisheries sensitive watersheds",
        "dpkg_rule": "Draft GAR orders for the Coldwater and Spius rivers and a temperature-sensitive designation for the Nicola River are not yet approved.",
        "required_layer": "Draft FSW polygons",
        "local_status": "no local FSW payload",
        "status": "deferred",
        "consequence": "No FSW constraint is applied.",
    },
    {
        "constraint": "Grizzly bear WHAs",
        "dpkg_rule": "Grizzly WHAs 8-083 to 8-089 and other species WHAs are embedded; the 34 new sapsucker WHAs add 995 ha (0.2% THLB).",
        "required_layer": "WHA polygons",
        "local_status": "no local WHA payload",
        "status": "deferred",
        "consequence": "No WHA constraint is applied beyond the embedded netdown.",
    },
    {
        "constraint": "Low-volume and dry-belt stands",
        "dpkg_rule": "The AAC is predicated on harvesting low-volume stands (150-200 m3/ha) and dry-belt fir, including about 200,000 m3/yr from UWR planning cells.",
        "required_layer": "Per-block volume-per-hectare, UWR-cell and dry-belt attributes",
        "local_status": "no per-block volume/dry-belt attribute in the compiled dataset",
        "status": "deferred",
        "consequence": "The plan does not enforce the low-volume/dry-belt harvest profile the AAC depends on.",
    },
    {
        "constraint": "Adjacency",
        "dpkg_rule": "Maximum 33% of the THLB below 3 m by watershed; operational adjacency is likely more restrictive than modelled.",
        "required_layer": "Watershed and harvested-area height tracking",
        "local_status": "no assembled watershed/height layer",
        "status": "deferred",
        "consequence": "No adjacency cap is applied.",
    },
    {
        "constraint": "MPB dead pine salvage",
        "dpkg_rule": "About 1.5 million m3 of dead pine is potentially salvageable; 50,000 m3/yr was added to the AAC for five years and 100,000 m3 is outside the AAC.",
        "required_layer": "Per-block dead pine volume and shelf life",
        "local_status": "the compiled dataset has live volume only",
        "status": "deferred",
        "consequence": "No dead pine salvage volume is modelled.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Non-recoverable losses (NRL)",
        "dpkg_rule": "Spruce beetle, windthrow and wildfire NRL were not excluded from the base case, resulting in about 47,000 m3/yr (4%) overestimation.",
        "status": "deferred",
        "consequence": "The AAC already reflects the 4% reduction; the tactical plan does not deduct NRL.",
    },
    {
        "constraint": "Wildlife tree retention error",
        "dpkg_rule": "A land-base reduction error for WTR understated short/mid-term supply by 30,000 m3/yr (2.5%).",
        "status": "deferred",
        "consequence": "The AAC already reflects the +30,000 m3/yr adjustment.",
    },
    {
        "constraint": "Regenerating stand volume",
        "dpkg_rule": "Using free-growing survey densities instead of establishment densities understated mid-term supply by 6% from 2066.",
        "status": "deferred",
        "consequence": "The tactical plan uses the compiled curves; the AAC already reflects the adjustment.",
    },
    {
        "constraint": "Genetic gain",
        "dpkg_rule": "Class A seed use was underestimated, understating mid-term supply by 2-5% from 2066.",
        "status": "deferred",
        "consequence": "The AAC already reflects the genetic-gain adjustment.",
    },
    {
        "constraint": "Riparian underestimation",
        "dpkg_rule": "Riparian reserves were underestimated by about 1%, overestimating the base case by 1%.",
        "status": "deferred",
        "consequence": "The AAC already reflects the 1% reduction.",
    },
    {
        "constraint": "UWR deficit",
        "dpkg_rule": "The UWR cover target could not be met in 177 planning cells, a 5,703 ha (1%) deficit.",
        "status": "deferred",
        "consequence": "The AAC already reflects the 1% reduction.",
    },
    {
        "constraint": "Community-watershed overestimate",
        "dpkg_rule": "Not modelling community-watershed constraints resulted in up to a 1% overestimate.",
        "status": "deferred",
        "consequence": "The AAC already reflects the reduction.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Climate change",
        "dpkg_rule": "Projected warming and drying are expected to shift ecosystems and disturbance; no adjustment was made.",
        "status": "not modelled",
        "consequence": "No climate adjustment is applied.",
    },
    {
        "constraint": "Cumulative effects",
        "dpkg_rule": "A cumulative-effects assessment covered fish, moose, grizzly, mule deer, OGMAs and visual quality; no timber supply adjustment was made.",
        "status": "not modelled",
        "consequence": "No cumulative-effects constraint is applied.",
    },
    {
        "constraint": "Partial harvesting / selection systems",
        "dpkg_rule": "The base case assumes clearcuts with reserves; selection harvesting in dry-belt fir is encouraged but not modelled.",
        "status": "not modelled",
        "consequence": "No partial-cutting system is modelled.",
    },
]

DATA_AVAILABILITY = {
    "tsa18_aac_rationale_2016": "present (merritt_tsa_rationale.pdf and extracted text, March 2016)",
    "tsa18_data_package_2009": "present (Merritt_Draft_Data_Package_Final_2009Apr07.pdf and extracted text)",
    "tsa18_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "present (official 2015 THLB mask, 592,687 ha)",
    "vqo": "missing",
    "ogma": "missing (embedded in THLB)",
    "riparian": "missing (embedded in THLB)",
    "uwh": "missing",
    "wildlife_tree_patches": "missing (aspatial reduction embedded)",
    "community_watersheds": "missing",
    "fsw": "missing",
    "cultural_heritage": "missing",
    "dead_pine": "missing (compiled dataset has live volume only)",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa18.constraint_register.v1",
        "tsa": "18",
        "tsa_name": "Merritt",
        "region": "South",
        "source": "Merritt TSA AAC Rationale, March 2016",
        "principle": (
            "The official reconstructed THLB (592,687 ha) already embeds the "
            "land-base netdowns, including OGMA, WHA, UWR, riparian, WTR, VQO "
            "and inoperable/ESA exclusions. Do not reapply them. Apply only "
            "constraints with a local payload and a clear tactical representation."
        ),
        "thlb": {"aflb_ha": 805_857, "thlb_ha": 592_687, "embedded": THLB_EMBEDDED},
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_live_dead_partition",
            "note": "No live/dead partition; the AAC has no partitions. Dead pine salvage is additional to the live AAC.",
        },
        "partitions": {
            "aac_m3_per_year": 1_200_000,
            "aac_2016_2021_m3_per_year": 1_500_000,
            "current_aac_before_2016_m3_per_year": 2_400_000,
            "note": "No partitions in the 2016 determination. The two-tier AAC is 1.5 million m3/yr for 2016-2021 and 1.2 million m3/yr from 2021-03-30.",
        },
        "conclusion": (
            "The TSA 18 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the 1,200,000 m3/yr AAC, the three-mill set, "
            "native TSR ages/utilization, the multi-mill route, and the 10-year "
            "FHOPS tactical plan. Stoyoma/XeXe, OGMA/WHA/UWR/riparian/WTR, VQO, "
            "community watersheds, draft FSWs, grizzly WHAs, low-volume/dry-belt "
            "stands, adjacency and MPB dead pine are deferred because the local "
            "payloads are missing. NRL, WTR error, regenerating stand volume, "
            "genetic gain, riparian, UWR and community-watershed adjustments are "
            "deferred aspatial constraints; climate, cumulative effects and "
            "partial harvesting are not modelled."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = ["| Constraint | TSA 18 rule / value | Status | Evidence |", "|---|---|---|---|"]
    for x in APPLIED:
        applied_rows.append(f"| {x['constraint']} | {x['value']} | **{x['status']}** | {x['evidence']} |")
    spatial_rows = ["| Constraint | TSA 18 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_SPATIAL:
        spatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    aspatial_rows = ["| Constraint | TSA 18 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_ASPATIAL:
        aspatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    nm_rows = ["| Constraint | TSA 18 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in NOT_MODELLED:
        nm_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **not modelled** | {x['consequence']} |")
    embedded_rows = ["| Embedded THLB netdown |", "|---|"] + [f"| {x} |" for x in THLB_EMBEDDED]
    p = register["partitions"]
    md = f"""# TSA 18 constraint register — Merritt

Source: {register['source']}.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## AAC

| Item | Value |
|---|---:|
| AAC from 2021-03-30 | **{p['aac_m3_per_year']:,} m³/yr** |
| AAC 2016-2021 | {p['aac_2016_2021_m3_per_year']:,} m³/yr |
| AAC before 2016 | {p['current_aac_before_2016_m3_per_year']:,} m³/yr |
| Partitions | None |

{p['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 18 2016 AAC rationale | {DATA_AVAILABILITY['tsa18_aac_rationale_2016']} |
| TSA 18 2009 data package | {DATA_AVAILABILITY['tsa18_data_package_2009']} |
| TSA 18 TSR instance | {DATA_AVAILABILITY['tsa18_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| UWR / WHA | {DATA_AVAILABILITY['uwh']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| Community watersheds | {DATA_AVAILABILITY['community_watersheds']} |
| Fisheries sensitive watersheds | {DATA_AVAILABILITY['fsw']} |
| Cultural heritage | {DATA_AVAILABILITY['cultural_heritage']} |
| Dead pine | {DATA_AVAILABILITY['dead_pine']} |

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
