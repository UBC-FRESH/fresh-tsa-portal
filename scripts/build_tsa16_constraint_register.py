#!/usr/bin/env python3
"""Build the TSA 16 (Mackenzie) constraint register.

Sources: Mackenzie TSA AAC Rationale, May 2023 (16ts_ra_2023.pdf); Klinse-za /
Twin Sisters Park AAC Reduction Rationale, June 2024 (klinse_za_aac.pdf).
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa16_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA16_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Excluded and private lands",
    "Area-based tenures (CFAs, woodlots, FNWLs)",
    "Old growth management areas (62,192 ha gross; 46,293 ha net THLB)",
    "Ungulate winter range (high-elevation caribou/goat and other UWR)",
    "Wildlife tree retention and reserves (aspatial)",
    "Riparian reserve and management areas (aspatial)",
    "Low-productivity and inoperable stands",
    "Roads, trails and landings",
    "Cottonwood-, birch- and willow-leading stands (excluded)",
    "Klinse-za / Twin Sisters Park expansion (25,310 ha THLB; 2.1% of THLB; AAC reduced 68,524 m3/yr)",
    "Aspen-leading stands (included in the THLB)",
    "Cable/mixed operability (about 25% of THLB; not a netdown but a harvest-cost constraint)",
]

APPLIED = [
    {
        "constraint": "AAC",
        "value": "AAC 2,321,476 m3/yr effective 2024-06-20; the May 2023 AAC was 2.39 million m3/yr, reduced by 68,524 m3/yr for the Klinse-za / Twin Sisters Park expansion.",
        "status": "applied",
        "evidence": "tsa16_tactical/summary.json",
    },
    {
        "constraint": "Mill set",
        "value": "BC-SAW-210 (Mackenzie), BC-SAW-1472 (Fort St. James), BC-SAW-383 (Chetwynd), BC-SAW-389 (Prince George).",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa16_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "20,000-block sample; FHOPS optimal. 23,214,760 m3 over 10 years at 2,321,476 m3/yr.",
        "status": "applied",
        "evidence": "tsa16_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Compiled-tsr curves; native minimum harvestable criteria and utilization; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "20,000 blocks, 1,068 component bridges (180.1 km), 34,505.3 km spurs, 4 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa16_tactical/route_summary.json",
    },
    {
        "constraint": "Klinse-za park reduction",
        "value": "The 2024 AAC already excludes the 25,310 ha THLB inside the expanded park; the tactical plan uses the post-park AAC.",
        "status": "applied",
        "evidence": "klinse_za_aac.pdf",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Southwestern geographic partition",
        "dpkg_rule": "A maximum of 1.17 million m3/yr may be harvested in the southwestern partition zone (west of Williston Reservoir and south of Omineca Provincial Park). Historically 72% of the harvest came from this zone, and licensees exceeded the prior partition limit by about 65%.",
        "required_layer": "Southwestern partition boundary polygon",
        "local_status": "no partition boundary in the model universe or instance",
        "status": "deferred",
        "consequence": "The cost-minimizing plan is likely to overconcentrate harvest in the southwest; the 1.17 million m3/yr cap is not enforced.",
    },
    {
        "constraint": "OGMA and TAP old-growth areas",
        "dpkg_rule": "OGMA 46,293 ha net is embedded; the Old Growth Technical Advisory Panel identified additional areas in October 2021, and a government decision on their status is pending.",
        "required_layer": "OGMA and TAP polygons",
        "local_status": "netdown is embedded; TAP polygons are not local",
        "status": "deferred",
        "consequence": "The plan may harvest in TAP-identified old-growth areas.",
    },
    {
        "constraint": "M-KMA, Ingenika IPCA and Chuyaza conservancy",
        "dpkg_rule": "The M-KMA access-management area, the proposed Ingenika IPCA and the Chuyaza (Helicopter Lakes) conservancy are included in the THLB; sensitivities reduce short-term supply 8.3% (M-KMA) and 10% (Ingenika IPCA).",
        "required_layer": "M-KMA, Ingenika IPCA and Chuyaza boundaries",
        "local_status": "no local boundaries",
        "status": "deferred",
        "consequence": "No IPCA/conservancy exclusion is applied.",
    },
    {
        "constraint": "Caribou, fisher and grizzly habitat",
        "dpkg_rule": "Caribou herds (Wolverine, Scott, Kennedy Siding, Graham, Chase, Moberly, Finlay) are at risk; fisher occupancy is low in the southwest; grizzly core security and road density are below/above recovery thresholds in many assessment units.",
        "required_layer": "Caribou/fisher/grizzly habitat and road-density layers",
        "local_status": "no local wildlife payload",
        "status": "deferred",
        "consequence": "No species-specific habitat constraint is applied.",
    },
    {
        "constraint": "Fisheries sensitive watersheds",
        "dpkg_rule": "44 draft FSWs cover about 25% of the THLB; enhanced small-stream retention and ECA thresholds would reduce the harvest 2.5% to 18% depending on the natural-disturbance assumption. The FSWs are not legally established.",
        "required_layer": "Draft FSW polygons and ECA layer",
        "local_status": "no local FSW payload",
        "status": "deferred",
        "consequence": "No FSW constraint is applied.",
    },
    {
        "constraint": "UWR, VQO and community watersheds",
        "dpkg_rule": "Ungulate winter range, scenic resources/VQOs and community watersheds are accepted factors; local polygons are not in the tactical dataset.",
        "required_layer": "UWR, VQO and community-watershed polygons",
        "local_status": "no local payload",
        "status": "deferred",
        "consequence": "No UWR, visual or watershed cap is applied.",
    },
    {
        "constraint": "Riparian and WTR verification",
        "dpkg_rule": "Riparian reserve/management areas and wildlife tree retention are embedded as aspatial reductions.",
        "required_layer": "Riparian and WTP polygons",
        "local_status": "netdown is embedded; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; riparian/WTR are not re-verified spatially.",
    },
    {
        "constraint": "Cable and mixed operability",
        "dpkg_rule": "Cable/mixed systems comprise about 25% of the THLB (35% in the north) but only 11% of the historic harvest; excluding cable-only areas reduces the initial harvest 3%, and excluding cable+mixed in the north reduces it 18%.",
        "required_layer": "Per-block harvest-system/operability class",
        "local_status": "no operability class in the compiled dataset",
        "status": "deferred",
        "consequence": "The plan does not enforce the cable/mixed harvest profile.",
    },
    {
        "constraint": "Aspen-leading stand partition",
        "dpkg_rule": "Aspen-leading stands are included in the THLB; a separate timber type with >75% deciduous could sustain 63,000 m3/yr.",
        "required_layer": "Per-block deciduous proportion",
        "local_status": "no deciduous proportion in the compiled dataset",
        "status": "deferred",
        "consequence": "No aspen partition or priority is applied.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Blister rust and gall rust",
        "dpkg_rule": "Improved rust estimates reduce mid-term timber supply by about 3.5%.",
        "status": "deferred",
        "consequence": "The tactical plan uses the compiled curves; the AAC already reflects the rust adjustment.",
    },
    {
        "constraint": "Site productivity estimates",
        "dpkg_rule": "Young stand monitoring indicates regenerating spruce site productivity is underestimated; correcting it increases short-term supply 3% and long-term up to 14%.",
        "status": "deferred",
        "consequence": "The tactical plan uses the compiled curves; the AAC already reflects the productivity adjustment.",
    },
    {
        "constraint": "Net quantified adjustment",
        "dpkg_rule": "The 2023 determination found a net underestimation of short-term supply of about 3% (site productivity +3%, rust -3.5% mid-term).",
        "status": "deferred",
        "consequence": "The AAC already reflects the net adjustment; the tactical plan does not reapply it.",
    },
    {
        "constraint": "Genetic worth",
        "dpkg_rule": "Select seed genetic worth is greater than modelled; the long-term benefit is unquantified.",
        "status": "deferred",
        "consequence": "No genetic-gain adjustment is applied.",
    },
    {
        "constraint": "Climate change",
        "dpkg_rule": "Warming and changing precipitation are expected to increase disturbance and reduce future supply; the effect is unquantified.",
        "status": "deferred",
        "consequence": "No climate adjustment is applied.",
    },
    {
        "constraint": "Harvest concentration / risk classes",
        "dpkg_rule": "The TSA has four access/risk classes; the southwest has the highest historic concentration and the lowest fisher occupancy.",
        "status": "deferred",
        "consequence": "The plan does not constrain harvest by risk class.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Partial harvesting / cable expansion",
        "dpkg_rule": "The base case assumes clearcuts with reserves; cable and mixed systems are under-represented in the historic harvest.",
        "status": "not modelled",
        "consequence": "No partial-cutting or cable-expansion scenario is modelled.",
    },
    {
        "constraint": "Carbon sequestration",
        "dpkg_rule": "A carbon analysis was completed; no adjustment was made to the AAC.",
        "status": "not modelled",
        "consequence": "No carbon objective is included.",
    },
    {
        "constraint": "Community watershed ECA",
        "dpkg_rule": "Community watersheds are managed through FSP hydrologic assessments; no explicit ECA constraint was modelled.",
        "status": "not modelled",
        "consequence": "No community-watershed ECA cap is applied.",
    },
    {
        "constraint": "Grade 4 credit",
        "dpkg_rule": "Grade 4 volume delivered to a non-sawlog facility can be adjusted in cut control; the effect is not modelled.",
        "status": "not modelled",
        "consequence": "No grade 4 credit or volume adjustment is modelled.",
    },
]

DATA_AVAILABILITY = {
    "tsa16_aac_rationale_2023": "present (16ts_ra_2023.pdf and extracted text, May 2023)",
    "tsa16_klinse_za_2024": "present (klinse_za_aac.pdf and extracted text, June 2024)",
    "tsa16_data_package_2012": "present (tsa16_DP_DMK_September_2012_final.pdf and extracted text)",
    "tsa16_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "partial: official 2023 layer covers 81.9% of the target THLB; the instance is 1,500,726 ha vs 1,228,612 ha in the 2023 rationale",
    "sw_partition": "missing",
    "vqo": "missing",
    "ogma": "missing (embedded in THLB)",
    "riparian": "missing (embedded in THLB)",
    "uwh": "missing",
    "wildlife_tree_patches": "missing (aspatial reduction embedded)",
    "caribou": "missing",
    "grizzly": "missing",
    "fisher": "missing",
    "fsw": "missing",
    "cultural_heritage": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa16.constraint_register.v1",
        "tsa": "16",
        "tsa_name": "Mackenzie",
        "region": "North",
        "source": "Mackenzie TSA AAC Rationale, May 2023; Klinse-za / Twin Sisters Park AAC Reduction Rationale, June 2024",
        "principle": (
            "The official reconstructed THLB already embeds the land-base "
            "netdowns, including OGMA, UWR, riparian, WTR, low-productivity, "
            "roads and the Klinse-za park. Do not reapply them. Apply only "
            "constraints with a local payload and a clear tactical representation."
        ),
        "thlb": {"aflb_ha": 3_312_997, "thlb_ha": 1_500_726, "embedded": THLB_EMBEDDED},
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_live_dead_partition",
            "note": "No live/dead partition; the AAC has a southwestern geographic partition instead.",
        },
        "partitions": {
            "aac_m3_per_year": 2_321_476,
            "aac_2023_m3_per_year": 2_390_000,
            "park_reduction_m3_per_year": 68_524,
            "sw_partition_max_m3_per_year": 1_170_000,
            "note": "The southwestern partition cap is 1.17 million m3/yr. The 2024 park reduction removed 25,310 ha of THLB and reduced the AAC by 68,524 m3/yr.",
        },
        "conclusion": (
            "The TSA 16 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the 2,321,476 m3/yr AAC, the four-mill set, "
            "native TSR ages/utilization, the multi-mill route, the Klinse-za park "
            "reduction, and the 10-year FHOPS tactical plan. The 1.17 million "
            "m3/yr southwestern partition, TAP old growth, M-KMA/Ingenika/Chuyaza, "
            "caribou/fisher/grizzly, draft FSWs, UWR/VQO/watersheds, riparian/WTR, "
            "cable/mixed operability and aspen are deferred because the local "
            "payloads are missing. Rust, site productivity, genetic worth, climate "
            "and harvest concentration are deferred aspatial constraints; partial "
            "harvesting, carbon, community-watershed ECA and grade 4 are not "
            "modelled."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = ["| Constraint | TSA 16 rule / value | Status | Evidence |", "|---|---|---|---|"]
    for x in APPLIED:
        applied_rows.append(f"| {x['constraint']} | {x['value']} | **{x['status']}** | {x['evidence']} |")
    spatial_rows = ["| Constraint | TSA 16 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_SPATIAL:
        spatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    aspatial_rows = ["| Constraint | TSA 16 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_ASPATIAL:
        aspatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    nm_rows = ["| Constraint | TSA 16 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in NOT_MODELLED:
        nm_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **not modelled** | {x['consequence']} |")
    embedded_rows = ["| Embedded THLB netdown |", "|---|"] + [f"| {x} |" for x in THLB_EMBEDDED]
    p = register["partitions"]
    md = f"""# TSA 16 constraint register — Mackenzie

Source: {register['source']}.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## AAC and partitions

| Item | Value |
|---|---:|
| AAC from 2024-06-20 | **{p['aac_m3_per_year']:,} m³/yr** |
| 2023 AAC | {p['aac_2023_m3_per_year']:,} m³/yr |
| Klinse-za park reduction | {p['park_reduction_m3_per_year']:,} m³/yr |
| Southwestern partition maximum | {p['sw_partition_max_m3_per_year']:,} m³/yr |

{p['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 16 2023 AAC rationale | {DATA_AVAILABILITY['tsa16_aac_rationale_2023']} |
| TSA 16 2024 Klinse-za rationale | {DATA_AVAILABILITY['tsa16_klinse_za_2024']} |
| TSA 16 2012 data package | {DATA_AVAILABILITY['tsa16_data_package_2012']} |
| TSA 16 TSR instance | {DATA_AVAILABILITY['tsa16_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Southwestern partition | {DATA_AVAILABILITY['sw_partition']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| UWR / WHA | {DATA_AVAILABILITY['uwh']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| Caribou | {DATA_AVAILABILITY['caribou']} |
| Grizzly | {DATA_AVAILABILITY['grizzly']} |
| Fisher | {DATA_AVAILABILITY['fisher']} |
| Fisheries sensitive watersheds | {DATA_AVAILABILITY['fsw']} |
| Cultural heritage | {DATA_AVAILABILITY['cultural_heritage']} |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

{chr(10).join(aspatial_rows)}

## Not modelled

{chr(10).join(nm_rows)}

## Embedded THLB netdowns (do not reapply)

{chr(10).join(embedded_rows)}

The official reconstructed THLB is **{register['thlb']['thlb_ha']:,} ha**;
AFLB is **{register['thlb']['aflb_ha']:,} ha**. The 2023 rationale reports a
THLB of 1,228,612 ha; the instance's 1,500,726 ha is 22% higher, reflecting the
partial official layer and VRI-derived additions.

## Live/dead

**{register['live_dead']['status']}** — {register['live_dead']['note']}

## Conclusion

{register['conclusion']}
"""
    OUT_MD.write_text(md)
    print(json.dumps({"json": str(OUT_JSON), "markdown": str(OUT_MD), "embedded": len(THLB_EMBEDDED), "applied": len(APPLIED), "deferred_spatial": len(DEFERRED_SPATIAL), "deferred_aspatial": len(DEFERRED_ASPATIAL), "not_modelled": len(NOT_MODELLED)}, indent=2))


if __name__ == "__main__":
    main()
