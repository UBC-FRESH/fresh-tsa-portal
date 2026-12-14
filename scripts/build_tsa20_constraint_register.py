#!/usr/bin/env python3
"""Build the TSA 20 (Morice) constraint register.

Sources: Morice TSA AAC Rationale, March 2015 (20ts15ra.pdf); Morice TSA Data
Package, July 2013 (20tsdp13.pdf); BC TSA page for the 2025 FNWL N2M adjustment.
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa20_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA20_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Area-based tenures (woodlots, community forest agreements, First Nations woodland licences)",
    "Economic and physical operability (19,877 ha excluded above 1,360 m, unstable terrain or slopes >40%)",
    "Riparian reserve and management zones (buffer widths by stream/wetland/lake class)",
    "Wildlife tree retention (21,456 ha net; effective 3% of THLB)",
    "Tweedsmuir caribou natal areas (260 ha net) and Takla mountain caribou winter range (480 ha net)",
    "Scenic areas and visual quality objectives",
    "Cutblock adjacency (maximum 25% of THLB below 3 m)",
    "Old seral/old-growth retention targets by landscape unit and BEC zone",
    "Roads, trails and landings (highway/mainline/operational/in-block widths)",
    "Low-site and problem forest types",
    "Cultural heritage resources (largely captured through riparian/WTP overlaps)",
    "MPB dead pine (outside the live AAC)",
]

APPLIED = [
    {
        "constraint": "AAC",
        "value": "AAC 1,395,081 m3/yr from 2025-06-18, after the FNWL N2M adjustment. The 2015 determination set 1,900,000 m3/yr for 2015-2020 (maximum 1,600,000 m3/yr live) and 1,600,000 m3/yr thereafter.",
        "status": "applied",
        "evidence": "tsa20_tactical/summary.json",
    },
    {
        "constraint": "Mill set",
        "value": "BC-SAW-680 (Houston), BC-SAW-352 (Smithers), BC-SAW-384 (Burns Lake).",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa20_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year tactical plan",
        "value": "20,000-block sample; FHOPS optimal. 13,950,810 m3 over 10 years at 1,395,081 m3/yr.",
        "status": "applied",
        "evidence": "tsa20_tactical/summary.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Compiled-tsr curves; native minimum harvestable criteria and utilization; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "20,000 blocks, 829 component bridges (197.4 km), 10,522.2 km spurs, 3 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa20_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Caribou draft WHAs and UWR",
        "dpkg_rule": "Draft WHAs for the Tweedsmuir and Telkwa herds and a draft UWR for the Takla herd are not legally established; they were not in the base case. Telkwa forest cover requirements are modelled.",
        "required_layer": "Caribou WHA/UWR polygons",
        "local_status": "no local caribou payload",
        "status": "deferred",
        "consequence": "No draft caribou WHA/UWR constraint is applied.",
    },
    {
        "constraint": "Grizzly bear road density",
        "dpkg_rule": "Road density above 0.6 km/km2 is associated with grizzly population decline; four road-density scenarios were analysed but no limit was applied.",
        "required_layer": "Grizzly assessment watersheds and road-density layer",
        "local_status": "no local grizzly/road-density payload",
        "status": "deferred",
        "consequence": "No grizzly road-density cap is applied.",
    },
    {
        "constraint": "Fisher habitat",
        "dpkg_rule": "Fisher is red-listed in the sub-boreal zone; habitat suitability declines with open (logged <12 years) area.",
        "required_layer": "Fisher habitat model",
        "local_status": "no local fisher payload",
        "status": "deferred",
        "consequence": "No fisher habitat constraint is applied.",
    },
    {
        "constraint": "Visual quality objectives",
        "dpkg_rule": "Preservation 0%, retention 1.5%, partial retention 7%, modification 18%, maximum modification 30%; 5 m green-up.",
        "required_layer": "Visual polygon inventory",
        "local_status": "no local VQO payload",
        "status": "deferred",
        "consequence": "No visual quality cap is applied.",
    },
    {
        "constraint": "Old seral and old-growth retention",
        "dpkg_rule": "Old seral targets by landscape unit/BEC zone; low-BEO landscape units were modelled at 33% of target.",
        "required_layer": "Landscape unit/BEC seral classification",
        "local_status": "no local seral payload",
        "status": "deferred",
        "consequence": "No seral/old-growth constraint is applied.",
    },
    {
        "constraint": "Riparian and WTR verification",
        "dpkg_rule": "Riparian buffers and WTR 3% effective are embedded; actual WTR is 15%, equivalent to about 7% after overlap.",
        "required_layer": "Riparian and WTP polygons",
        "local_status": "netdown is embedded; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; riparian/WTR are not re-verified spatially.",
    },
    {
        "constraint": "First Nations cultural areas",
        "dpkg_rule": "Lake Babine Nation traditional-use cabin and interim treaty lands, and Wet'suwet'en areas under the Unist'et'en blockade (about 80,000 ha, 43,000 ha in the THLB), are not spatially excluded.",
        "required_layer": "First Nations cultural-area polygons",
        "local_status": "no local cultural-area boundary",
        "status": "deferred",
        "consequence": "The plan may harvest in areas of cultural concern.",
    },
    {
        "constraint": "MPB dead pine salvage",
        "dpkg_rule": "The base case assumed 67% of first-five-year harvest from dead pine-leading stands, but recent harvest was 18% dead pine; shelf life is 15 years.",
        "required_layer": "Per-block dead pine volume and shelf life",
        "local_status": "the compiled dataset has live volume only",
        "status": "deferred",
        "consequence": "No dead pine salvage volume is modelled.",
    },
    {
        "constraint": "Operability and cable systems",
        "dpkg_rule": "No cable harvesting has been demonstrated in 40 years; the 19,877 ha operability exclusion is accepted. No cable-sensitive block attribute is local.",
        "required_layer": "Per-block operability/harvest-system class",
        "local_status": "no operability class in the compiled dataset",
        "status": "deferred",
        "consequence": "The plan does not enforce the operability/cable profile.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Dead potential volume",
        "dpkg_rule": "Not accounting for dead potential (grade 3/5) understated short/mid-term supply by 5.5%.",
        "status": "deferred",
        "consequence": "The live tactical plan does not add dead potential.",
    },
    {
        "constraint": "Wildlife tree retention",
        "dpkg_rule": "Actual WTR is 15% vs the 3% effective assumption; the correction reduces mid-term supply about 1% and long-term about 4%.",
        "status": "deferred",
        "consequence": "The AAC already reflects the WTR adjustment.",
    },
    {
        "constraint": "Inventory and existing-stand volume uncertainty",
        "dpkg_rule": "The VRI and existing-stand volumes have uncertainty; a re-inventory was expected in 2017.",
        "status": "deferred",
        "consequence": "The tactical plan uses the compiled TSR curves.",
    },
    {
        "constraint": "FNWL N2M adjustment",
        "dpkg_rule": "The 2025 FNWL N2M adjustment reduced the AAC to 1,395,081 m3/yr; the adjustment rationale was not fetched.",
        "status": "deferred",
        "consequence": "The plan uses the post-FNWL total AAC.",
    },
    {
        "constraint": "MPB shelf life",
        "dpkg_rule": "Beetle-killed trees are assumed usable for 15 years; the base case and AAC depend on that shelf life.",
        "status": "deferred",
        "consequence": "No shelf-life decay is modelled in the live plan.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Climate change",
        "dpkg_rule": "Climate change is expected to affect growth, fire and pests; no adjustment was made.",
        "status": "not modelled",
        "consequence": "No climate adjustment is applied.",
    },
    {
        "constraint": "Partial harvesting / alternative silviculture",
        "dpkg_rule": "The base case assumes clearcuts with reserves; partial harvesting is not modelled.",
        "status": "not modelled",
        "consequence": "No partial-cutting system is modelled.",
    },
    {
        "constraint": "Future forest health",
        "dpkg_rule": "Future MPB, spruce beetle and other disturbance are not modelled beyond the existing dead pine.",
        "status": "not modelled",
        "consequence": "No future forest-health adjustment is applied.",
    },
    {
        "constraint": "Community watershed ECA",
        "dpkg_rule": "No designated community watersheds are identified in the local data package; no ECA constraint was modelled.",
        "status": "not modelled",
        "consequence": "No community-watershed ECA cap is applied.",
    },
]

DATA_AVAILABILITY = {
    "tsa20_aac_rationale_2015": "present (20ts15ra.pdf and extracted text, March 2015)",
    "tsa20_data_package_2013": "present (20tsdp13.pdf and extracted text, July 2013)",
    "tsa20_data_package_2008": "present (Morice_DPackage_AB2.pdf and extracted text)",
    "tsa20_2025_fnwl_adjustment": "documented on the BC TSA page; no separate rationale fetched",
    "tsa20_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "present (official 2014 THLB layer, 648,956 ha)",
    "vqo": "missing",
    "ogma": "missing (seral/old-growth targets not spatial)",
    "riparian": "missing (embedded in THLB)",
    "uwh": "missing",
    "wildlife_tree_patches": "missing (3% reduction embedded)",
    "caribou": "missing",
    "grizzly": "missing",
    "fisher": "missing",
    "cultural_heritage": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa20.constraint_register.v1",
        "tsa": "20",
        "tsa_name": "Morice",
        "region": "North",
        "source": "Morice TSA AAC Rationale, March 2015; Morice TSA Data Package, July 2013; BC TSA page for the 2025 FNWL N2M adjustment",
        "principle": (
            "The official reconstructed THLB (648,956 ha) already embeds the "
            "land-base netdowns, including operability, riparian, WTR, caribou, "
            "VQO, seral and road exclusions. Do not reapply them. Apply only "
            "constraints with a local payload and a clear tactical representation."
        ),
        "thlb": {"aflb_ha": 932_612, "thlb_ha": 648_956, "embedded": THLB_EMBEDDED},
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "no_current_live_dead_partition",
            "note": "The 2015-2020 AAC had a 1,600,000 m3/yr live maximum; the post-2020 AAC has no live/dead partition. The current 1,395,081 m3/yr is treated as live.",
        },
        "partitions": {
            "aac_m3_per_year": 1_395_081,
            "aac_2015_2020_m3_per_year": 1_900_000,
            "live_max_2015_2020_m3_per_year": 1_600_000,
            "aac_2020_2025_m3_per_year": 1_600_000,
            "note": "No current partitions. The 2015 live maximum applied only to 2015-2020.",
        },
        "conclusion": (
            "The TSA 20 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the 1,395,081 m3/yr AAC, the three-mill set, "
            "native TSR ages/utilization, the multi-mill route, and the 10-year "
            "FHOPS tactical plan. Caribou draft WHA/UWR, grizzly road density, "
            "fisher, VQO, seral/old growth, riparian/WTR, First Nations cultural "
            "areas, MPB dead pine and operability are deferred because the local "
            "payloads are missing. Dead potential, WTR, inventory, FNWL N2M and "
            "MPB shelf life are deferred aspatial constraints; climate, partial "
            "harvesting, future forest health and community-watershed ECA are not "
            "modelled."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = ["| Constraint | TSA 20 rule / value | Status | Evidence |", "|---|---|---|---|"]
    for x in APPLIED:
        applied_rows.append(f"| {x['constraint']} | {x['value']} | **{x['status']}** | {x['evidence']} |")
    spatial_rows = ["| Constraint | TSA 20 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_SPATIAL:
        spatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    aspatial_rows = ["| Constraint | TSA 20 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_ASPATIAL:
        aspatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    nm_rows = ["| Constraint | TSA 20 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in NOT_MODELLED:
        nm_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **not modelled** | {x['consequence']} |")
    embedded_rows = ["| Embedded THLB netdown |", "|---|"] + [f"| {x} |" for x in THLB_EMBEDDED]
    p = register["partitions"]
    md = f"""# TSA 20 constraint register — Morice

Source: {register['source']}.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## AAC

| Item | Value |
|---|---:|
| AAC from 2025-06-18 | **{p['aac_m3_per_year']:,} m³/yr** |
| AAC 2015-2020 | {p['aac_2015_2020_m3_per_year']:,} m³/yr |
| Live maximum 2015-2020 | {p['live_max_2015_2020_m3_per_year']:,} m³/yr |
| AAC 2020-2025 | {p['aac_2020_2025_m3_per_year']:,} m³/yr |

{p['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 20 2015 AAC rationale | {DATA_AVAILABILITY['tsa20_aac_rationale_2015']} |
| TSA 20 2013 data package | {DATA_AVAILABILITY['tsa20_data_package_2013']} |
| TSA 20 2008 data package | {DATA_AVAILABILITY['tsa20_data_package_2008']} |
| TSA 20 2025 FNWL adjustment | {DATA_AVAILABILITY['tsa20_2025_fnwl_adjustment']} |
| TSA 20 TSR instance | {DATA_AVAILABILITY['tsa20_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA / seral | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| UWR / WHA | {DATA_AVAILABILITY['uwh']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| Caribou | {DATA_AVAILABILITY['caribou']} |
| Grizzly | {DATA_AVAILABILITY['grizzly']} |
| Fisher | {DATA_AVAILABILITY['fisher']} |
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
