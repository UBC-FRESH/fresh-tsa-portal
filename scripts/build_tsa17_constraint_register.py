#!/usr/bin/env python3
"""Build the TSA 17 (Robson Valley) constraint register.

Sources: Robson Valley TSA AAC Rationale, May 2014 (17tsra14.pdf); Robson
Valley TSA Data Package, 2012 (robson_valley_tsa_data_package.pdf); BC
government TSA page for the 2021 FNWL N3C adjustment.
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa17_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA17_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Community forest agreements, woodlots, private land, non-productive areas and lineal features",
    "Old growth management areas (northern/southern landscape units and draft South Trench OGMAs)",
    "Riparian/wildlife movement corridors (6,931 ha; 30% <3 m, 200 m clearcut limit, 40% basal area)",
    "Wildlife tree retention (7% of THLB; 11,133 ha)",
    "Caribou UWR U-7-003 and mule deer UWR U-7-010",
    "Scenic areas and VQOs (Highways 5 and 16, Canoe Mountain, side drainages)",
    "Fisheries sensitive watersheds (Goat and Milk Rivers)",
    "Community watersheds and water licences",
    "Grizzly bear avalanche-path buffers (100 m each side)",
    "Inoperable/uneconomic areas (13,660 ha THLB; 45,000 m3/yr)",
    "Low-productivity and non-productive forest",
    "Aspen-leading stands (included, about 11,000 m3/yr in the base case)",
    "Old-growth cedar-hemlock (about 39,000 ha >140 years; two-thirds outside the THLB)",
]

APPLIED = [
    {
        "constraint": "AAC",
        "value": "AAC 337,574 m3/yr effective 2021-02-01, after the FNWL N3C adjustment; the 2014 AAC was 400,000 m3/yr.",
        "status": "applied",
        "evidence": "tsa17_tactical/summary.json",
    },
    {
        "constraint": "Mill set",
        "value": "BC-SAW-754 (Valemount), BC-SAW-994 (McBride), BC-SAW-1253 (Quesnel), BC-SAW-1387 (Hixon).",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa17_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "661-block pool; FHOPS optimal. 3,375,740 m3 over 10 years at 337,574 m3/yr.",
        "status": "applied",
        "evidence": "tsa17_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Compiled-tsr curves; native minimum harvestable criteria and utilization; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "661 blocks, 227 component bridges (57.2 km), 632.0 km spurs, 4 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa17_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Accessible-area partition",
        "dpkg_rule": "The 2014 AAC included a partition of 355,000 m3/yr for the more accessible areas (Figure 1, Accessibility 2014); the 2021 FNWL adjustment reduced the total AAC to 337,574 m3/yr but the partition's post-adjustment level is not documented.",
        "required_layer": "Accessibility 2014 boundary polygon",
        "local_status": "no accessibility boundary in the model universe or instance",
        "status": "deferred",
        "consequence": "The plan may overharvest the accessible area; a pro-rata equivalent would be about 299,600 m3/yr.",
    },
    {
        "constraint": "OGMA, riparian, WTR and UWR verification",
        "dpkg_rule": "OGMA, riparian/wildlife corridors (6,931 ha), WTR 7% and UWR U-7-003/U-7-010 are embedded in the THLB.",
        "required_layer": "OGMA, riparian, WTP and UWR polygons",
        "local_status": "netdown is embedded; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; these constraints are not re-verified spatially.",
    },
    {
        "constraint": "VQO, community watersheds and FSW",
        "dpkg_rule": "Scenic areas/VQOs (Highways 5/16, Canoe Mountain), community watersheds/water licences and the Goat/Milk River FSWs are modelled as forest-cover constraints.",
        "required_layer": "VQO, watershed and FSW polygons",
        "local_status": "no local payload",
        "status": "deferred",
        "consequence": "No visual, watershed or FSW cover constraint is applied.",
    },
    {
        "constraint": "Aspen-leading stands",
        "dpkg_rule": "Aspen contributes about 11,000 m3/yr in the base case but has had no market; excluding aspen was one of the alternative-forecast adjustments.",
        "required_layer": "Per-block aspen/deciduous proportion",
        "local_status": "no deciduous proportion in the compiled dataset",
        "status": "deferred",
        "consequence": "The plan does not exclude or partition aspen-leading stands.",
    },
    {
        "constraint": "Old-growth cedar-hemlock and seral",
        "dpkg_rule": "About 39,000 ha of old-growth cedar-hemlock (>140 years), two-thirds outside the THLB; OGMA/non-spatial old-growth objectives apply.",
        "required_layer": "Old-growth cedar-hemlock and seral polygons",
        "local_status": "no local old-growth payload",
        "status": "deferred",
        "consequence": "No old-growth/seral constraint is applied.",
    },
    {
        "constraint": "Grizzly bear avalanche-path buffers",
        "dpkg_rule": "A 100 m reserve on each side of important avalanche paths, with selective harvesting pending further research.",
        "required_layer": "Grizzly avalanche-path polygons",
        "local_status": "no local grizzly payload",
        "status": "deferred",
        "consequence": "No grizzly buffer is applied.",
    },
    {
        "constraint": "MPB dead pine salvage",
        "dpkg_rule": "About 1.5 million m3 of cumulative dead pine is potentially salvageable, 55% in pine-leading stands.",
        "required_layer": "Per-block dead pine volume and shelf life",
        "local_status": "the compiled dataset has live volume only",
        "status": "deferred",
        "consequence": "No dead pine salvage volume is modelled.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Stand-level retention",
        "dpkg_rule": "The base case reduced the THLB by 7% (11,133 ha); actual retention is 3% with 4% overlap, so mid-term supply is underestimated by about 4% or 29,000 m3/yr.",
        "status": "deferred",
        "consequence": "The tactical plan uses the compiled THLB and curves; the AAC already reflects the adjustment.",
    },
    {
        "constraint": "Inventory stand age",
        "dpkg_rule": "The 1998 audit and 2011 phase II sampling indicate mature stand age is overestimated by 28-32 years; correcting it adds about 9,000 m3/yr.",
        "status": "deferred",
        "consequence": "The tactical plan uses the compiled curves; the AAC already reflects the adjustment.",
    },
    {
        "constraint": "Dead potential volume",
        "dpkg_rule": "The 2006 log-grade change means dead potential (grades 3/5) is now charged to the AAC and was not in the base case.",
        "status": "deferred",
        "consequence": "No dead potential is added to the live plan.",
    },
    {
        "constraint": "Aspen overestimate",
        "dpkg_rule": "The base case includes about 11,000 m3/yr of aspen but there has been no aspen harvesting due to lack of market demand.",
        "status": "deferred",
        "consequence": "The AAC already reflects the aspen adjustment; the tactical plan does not separate aspen.",
    },
    {
        "constraint": "FNWL N3C adjustment",
        "dpkg_rule": "The 2021 AAC was reduced from 400,000 to 337,574 m3/yr for FNWL N3C; the effect on the 355,000 m3/yr accessible partition is not documented.",
        "status": "deferred",
        "consequence": "The plan uses the post-FNWL total AAC; the partition split is not modelled.",
    },
    {
        "constraint": "Uneconomic areas",
        "dpkg_rule": "13,660 ha of THLB in currently uneconomic areas contribute 45,000 m3/yr; the 2014 determination kept them in the AAC but attributed a harvest level to the economic area.",
        "status": "deferred",
        "consequence": "The tactical plan may select blocks in uneconomic areas.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Partial harvesting / alternative silviculture",
        "dpkg_rule": "The base case assumes clearcuts with reserves; alternative silviculture is not modelled.",
        "status": "not modelled",
        "consequence": "No partial-cutting system is modelled.",
    },
    {
        "constraint": "Climate change",
        "dpkg_rule": "Climate change is expected to affect growth and disturbance; the effect is not quantified.",
        "status": "not modelled",
        "consequence": "No climate adjustment is applied.",
    },
    {
        "constraint": "Community watershed ECA",
        "dpkg_rule": "Community watersheds are managed through FSP commitments; no explicit ECA constraint was modelled.",
        "status": "not modelled",
        "consequence": "No ECA cap is applied.",
    },
    {
        "constraint": "Deciduous market development",
        "dpkg_rule": "Aspen harvesting has not occurred due to lack of market demand; no demand scenario is modelled.",
        "status": "not modelled",
        "consequence": "No aspen market or partition is modelled.",
    },
]

DATA_AVAILABILITY = {
    "tsa17_aac_rationale_2014": "present (17tsra14.pdf and extracted text, May 2014)",
    "tsa17_data_package_2012": "present (robson_valley_tsa_data_package.pdf and extracted text)",
    "tsa17_2021_fnwl_adjustment": "documented on the BC TSA page; no separate rationale fetched",
    "tsa17_2025_data_package": "available online but the TSR is in progress; not used",
    "tsa17_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "present (official 2014 THLB layer, 132,497 ha)",
    "accessible_partition": "missing",
    "vqo": "missing",
    "ogma": "missing (embedded in THLB)",
    "riparian": "missing (embedded in THLB)",
    "uwh": "missing",
    "wildlife_tree_patches": "missing (7% reduction embedded)",
    "caribou": "missing",
    "grizzly": "missing",
    "fsw": "missing",
    "community_watersheds": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa17.constraint_register.v1",
        "tsa": "17",
        "tsa_name": "Robson Valley",
        "region": "North",
        "source": "Robson Valley TSA AAC Rationale, May 2014; Robson Valley TSA Data Package, 2012; BC TSA page for the 2021 FNWL N3C adjustment",
        "principle": (
            "The official reconstructed THLB (132,497 ha) already embeds the "
            "land-base netdowns, including OGMA, riparian, WTR, UWR, VQO, FSW "
            "and inoperable/uneconomic exclusions. Do not reapply them. Apply "
            "only constraints with a local payload and a clear tactical representation."
        ),
        "thlb": {"aflb_ha": 462_280, "thlb_ha": 132_497, "embedded": THLB_EMBEDDED},
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_live_dead_partition",
            "note": "No live/dead partition; the AAC has an accessible-area partition instead.",
        },
        "partitions": {
            "aac_m3_per_year": 337_574,
            "aac_2014_m3_per_year": 400_000,
            "accessible_partition_2014_m3_per_year": 355_000,
            "accessible_partition_pro_rata_m3_per_year": 299_597,
            "note": "The 2021 FNWL N3C adjustment reduced the AAC to 337,574 m3/yr; the post-adjustment accessible partition is not documented. A pro-rata equivalent is about 299,600 m3/yr.",
        },
        "conclusion": (
            "The TSA 17 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the 337,574 m3/yr AAC, the four-mill set, "
            "native TSR ages/utilization, the multi-mill route, and the 10-year "
            "FHOPS tactical plan. The accessible-area partition, OGMA/riparian/"
            "WTR/UWR, VQO/watersheds/FSW, aspen, old-growth cedar-hemlock, "
            "grizzly buffers and MPB dead pine are deferred because the local "
            "payloads are missing. Stand-level retention, inventory age, dead "
            "potential, aspen, the FNWL adjustment and uneconomic areas are "
            "deferred aspatial constraints; partial harvesting, climate, "
            "community-watershed ECA and aspen markets are not modelled."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = ["| Constraint | TSA 17 rule / value | Status | Evidence |", "|---|---|---|---|"]
    for x in APPLIED:
        applied_rows.append(f"| {x['constraint']} | {x['value']} | **{x['status']}** | {x['evidence']} |")
    spatial_rows = ["| Constraint | TSA 17 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_SPATIAL:
        spatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    aspatial_rows = ["| Constraint | TSA 17 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_ASPATIAL:
        aspatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    nm_rows = ["| Constraint | TSA 17 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in NOT_MODELLED:
        nm_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **not modelled** | {x['consequence']} |")
    embedded_rows = ["| Embedded THLB netdown |", "|---|"] + [f"| {x} |" for x in THLB_EMBEDDED]
    p = register["partitions"]
    md = f"""# TSA 17 constraint register — Robson Valley

Source: {register['source']}.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## AAC and partition

| Item | Value |
|---|---:|
| AAC from 2021-02-01 | **{p['aac_m3_per_year']:,} m³/yr** |
| 2014 AAC | {p['aac_2014_m3_per_year']:,} m³/yr |
| 2014 accessible partition | {p['accessible_partition_2014_m3_per_year']:,} m³/yr |
| Pro-rata accessible equivalent | {p['accessible_partition_pro_rata_m3_per_year']:,} m³/yr |

{p['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 17 2014 AAC rationale | {DATA_AVAILABILITY['tsa17_aac_rationale_2014']} |
| TSA 17 2012 data package | {DATA_AVAILABILITY['tsa17_data_package_2012']} |
| TSA 17 2021 FNWL adjustment | {DATA_AVAILABILITY['tsa17_2021_fnwl_adjustment']} |
| TSA 17 2025 data package | {DATA_AVAILABILITY['tsa17_2025_data_package']} |
| TSA 17 TSR instance | {DATA_AVAILABILITY['tsa17_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Accessible partition | {DATA_AVAILABILITY['accessible_partition']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| UWR / WHA | {DATA_AVAILABILITY['uwh']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| Caribou | {DATA_AVAILABILITY['caribou']} |
| Grizzly | {DATA_AVAILABILITY['grizzly']} |
| Fisheries sensitive watersheds | {DATA_AVAILABILITY['fsw']} |
| Community watersheds | {DATA_AVAILABILITY['community_watersheds']} |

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
