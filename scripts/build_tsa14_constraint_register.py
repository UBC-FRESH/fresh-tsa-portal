#!/usr/bin/env python3
"""Build the TSA 14 (Lakes) constraint register.

Sources: Lakes TSA AAC Rationale, November 2019 (14tsra_2019.pdf); Lakes TSA
Data Package, June 2018 (14tsdp_2018.pdf).
"""
from __future__ import annotations

import json
from pathlib import Path

WS4 = Path(__file__).resolve().parents[2]
OUT_JSON = WS4 / "fresh-tsa-portal/runtime/industrial/tsa14_setup/constraint_register.json"
OUT_MD = WS4 / "fresh-tsa-portal/docs/TSA14_CONSTRAINTS.md"

THLB_EMBEDDED = [
    "Non-provincial lands (private, Indian reserves, federal, municipal; about 71,000 ha)",
    "Area-based tenures (CFAs, woodlots, FNWLs; 10,088 ha FNWL / 7,965 ha THLB excluded in error; AAC +2%)",
    "Cheslatta Carrier settlement fee-simple lands (future transfer; AAC -1.6% short / -2.9% long)",
    "Existing roads, trails and landings (10,698 ha CMFLB) and future permanent access (4,673 ha THLB)",
    "Slopes greater than 40% (13,471 ha CMFLB; 7,193 ha THLB removed)",
    "Old growth management areas (86,864 ha)",
    "Riparian buffers (31,821 ha CFMLB; 19,619 ha THLB removed)",
    "Problem forest types (deciduous-leading; SBS >140 yr <140 m3/ha; ESSF >250 yr <140 m3/ha)",
    "Low-site and inoperable stands",
    "Mountain goat UWR and caribou migration corridor (seral constraints)",
    "Wildlife tree retention (base-case reduction; source value not stated in the rationale)",
    "Fire-impacted and MPB-killed dead volume (inventory dead layer; not a live THLB netdown)",
]

APPLIED = [
    {
        "constraint": "AAC",
        "value": "AAC 970,000 m3/yr effective 2019-11-21; current AAC 1,648,660 m3/yr. The AAC includes live conifer (max 400,000), live deciduous (max 20,000) and dead (max 550,000) partitions.",
        "status": "applied",
        "evidence": "tsa14_tactical_partition/out/result.json",
    },
    {
        "constraint": "Live conifer / deciduous partition",
        "value": "400,000 m3/yr live conifer maximum and 20,000 m3/yr live deciduous maximum, enforced in the tactical plan.",
        "status": "applied",
        "evidence": "tsa14_tactical_partition/out/result.json",
    },
    {
        "constraint": "Mill set",
        "value": "BC-SAW-1014 (Burns Lake), BC-SAW-1377 (Burns Lake), BC-SAW-1731 (Burns Lake).",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa14_tactical/facilities.csv",
    },
    {
        "constraint": "Ten-year live tactical plan",
        "value": "20,000-block sample; FHOPS optimal. 4,200,000 m3 live over 10 years at 420,000 m3/yr.",
        "status": "applied",
        "evidence": "tsa14_tactical_partition/out/result.json",
    },
    {
        "constraint": "Native TSR harvest ages and utilization",
        "value": "Compiled-tsr curves; native minimum harvestable ages (170 m3/ha; 80 years for managed stands) and utilization; no prior-TSA age override.",
        "status": "applied",
        "evidence": "compiled-tsr/treatments.parquet",
    },
    {
        "constraint": "Multi-mill route",
        "value": "20,000 blocks, 714 component bridges (150.3 km), 8,717.8 km spurs, 3 mills.",
        "status": "applied",
        "evidence": "scenarios/industrial/tsa14_tactical/route_summary.json",
    },
]

DEFERRED_SPATIAL = [
    {
        "constraint": "Dead-volume partition",
        "dpkg_rule": "Maximum 550,000 m3/yr attributable to dead volume; the base case assumed 400,000 m3/yr of merchantable dead pine in the first decade and the AAC adds 150,000 m3/yr for fire-impacted dead volume.",
        "required_layer": "Per-block dead volume and MPB/fire shelf-life attributes",
        "local_status": "the compiled dataset has live volume only; no dead-volume attribute or curve",
        "status": "deferred",
        "consequence": "The tactical plan covers only the 420,000 m3/yr live partition; the 550,000 m3/yr dead partition is not modelled.",
    },
    {
        "constraint": "OGMA, riparian, WTR and UWR verification",
        "dpkg_rule": "OGMA 86,864 ha, riparian 19,619 ha net, WTR and mountain goat UWR are embedded in the THLB.",
        "required_layer": "OGMA, riparian, WTP and UWR polygons",
        "local_status": "netdown is embedded; source polygons are not local",
        "status": "deferred",
        "consequence": "The official THLB is used as-is; these constraints are not re-verified spatially.",
    },
    {
        "constraint": "Seral stage and caribou migration corridor",
        "dpkg_rule": "Lakes North/South SRMP mature/old seral targets and early-seral limits in the Chelaslie Caribou Migration Corridor; ESSF old-growth deficit.",
        "required_layer": "Seral stage and caribou corridor polygons",
        "local_status": "no local seral/caribou payload",
        "status": "deferred",
        "consequence": "No seral or caribou corridor constraint is applied.",
    },
    {
        "constraint": "Grizzly bear, moose and deer habitat",
        "dpkg_rule": "FSP commitments for grizzly, moose and deer; road density is a concern for aquatic ecosystems and grizzly survival.",
        "required_layer": "Wildlife habitat and road-density layers",
        "local_status": "no local wildlife payload",
        "status": "deferred",
        "consequence": "No grizzly/moose/deer habitat constraint is applied.",
    },
    {
        "constraint": "Visual quality objectives",
        "dpkg_rule": "VQOs were legally established in 2010 and modelled in the base case; sensitivity impacts are small (0.3% short-term, 2% long-term).",
        "required_layer": "VQO polygons",
        "local_status": "no local VQO payload",
        "status": "deferred",
        "consequence": "No visual quality cap is applied.",
    },
    {
        "constraint": "Hydrological integrity / ECA and cumulative effects",
        "dpkg_rule": "No designated community watersheds or FSWs; an ECA protocol and comprehensive watershed assessment are recommended for the next TSR. Aquatic and grizzly cumulative-effects assessments were completed.",
        "required_layer": "Watershed and ECA layer",
        "local_status": "no local watershed/ECA payload",
        "status": "deferred",
        "consequence": "No ECA or cumulative-effects constraint is applied.",
    },
    {
        "constraint": "Low live-volume stand performance",
        "dpkg_rule": "The 400,000 m3/yr live conifer level depends on shifting harvest to stands with <170 m3/ha and beetle-affected stands (125 m3/ha balsam, 80 pine, 82 spruce); no low-volume partition was implemented.",
        "required_layer": "Per-block live volume and stand-quality attributes",
        "local_status": "no live-volume-per-hectare attribute in the compiled dataset",
        "status": "deferred",
        "consequence": "The plan does not enforce the low-live-volume harvest profile the AAC depends on.",
    },
]

DEFERRED_ASPATIAL = [
    {
        "constraint": "Dead potential volume",
        "dpkg_rule": "Endemic dead potential is about 6.7% of existing stands older than 60 years; after accounting for dead volume already in the VRI, about 3% remains and the base case underestimates timber supply by up to 3%.",
        "status": "deferred",
        "consequence": "The live tactical plan does not add dead potential.",
    },
    {
        "constraint": "Deciduous by-catch",
        "dpkg_rule": "Including the deciduous component of coniferous-leading stands is a 5% short-term underestimate; the AAC adds a 20,000 m3/yr deciduous partition.",
        "status": "deferred",
        "consequence": "The plan enforces the 20,000 m3/yr deciduous cap but does not model by-catch volume separately.",
    },
    {
        "constraint": "Fire-impacted dead volume",
        "dpkg_rule": "Dead volume from low- and medium-severity fire-impacted stands results in a 150,000 m3/yr underestimate in the base case.",
        "status": "deferred",
        "consequence": "No fire-impacted dead volume is added to the live plan.",
    },
    {
        "constraint": "Non-provincial land and FNWL adjustments",
        "dpkg_rule": "Cheslatta settlement fee-simple transfer overestimates timber supply 1.6% short / 2.9% long; two FNWLs incorrectly excluded underestimate it 2%; net effect about a 3% underestimate.",
        "status": "deferred",
        "consequence": "The AAC accounts for the net adjustment; the tactical plan uses the compiled THLB as-is.",
    },
    {
        "constraint": "Grade 4 volume and credit",
        "dpkg_rule": "Grade 4 volume delivered to a non-sawlog facility can be adjusted downward in cut control; recent amendments charge all grade 4 residual volume.",
        "status": "deferred",
        "consequence": "No grade 4 credit or volume adjustment is modelled.",
    },
]

NOT_MODELLED = [
    {
        "constraint": "Low live-volume partition",
        "dpkg_rule": "District staff recommended a partition limiting live volume from stands with >140 m3/ha; the chief forester did not implement it, relying on monitoring and potential future adjustment.",
        "status": "not modelled",
        "consequence": "No low-live-volume partition is enforced.",
    },
    {
        "constraint": "Partial harvesting and commercial thinning",
        "dpkg_rule": "Commercial thinning is not a current management practice; the base case assumes clearcuts with reserves.",
        "status": "not modelled",
        "consequence": "No partial harvesting or thinning is modelled.",
    },
    {
        "constraint": "Climate change and carbon",
        "dpkg_rule": "Climate and carbon analyses were completed; no adjustment was made to the AAC.",
        "status": "not modelled",
        "consequence": "No climate or carbon objective is included.",
    },
    {
        "constraint": "Community watersheds and fisheries sensitive watersheds",
        "dpkg_rule": "There are no designated community watersheds or FSWs in the Lakes TSA; no specific hydrological constraints were modelled.",
        "status": "not modelled",
        "consequence": "No watershed constraint is applied.",
    },
]

DATA_AVAILABILITY = {
    "tsa14_aac_rationale_2019": "present (14tsra_2019.pdf and extracted text, November 2019)",
    "tsa14_data_package_2018": "present (14tsdp_2018.pdf and extracted text, June 2018)",
    "tsa14_tsr_instance": "present (model universe, AFLB/LHLB checkpoints)",
    "spatial_thlb": "present (official 2018 THLB layer, 363,194 ha)",
    "dead_volume": "missing (compiled dataset has live volume only)",
    "vqo": "missing",
    "ogma": "missing (embedded in THLB)",
    "riparian": "missing (embedded in THLB)",
    "uwh": "missing",
    "wildlife_tree_patches": "missing",
    "seral": "missing",
    "caribou": "missing",
    "grizzly": "missing",
    "hydrology": "missing",
    "cultural_heritage": "missing",
}


def main() -> None:
    register = {
        "schema": "fresh.tsa14.constraint_register.v1",
        "tsa": "14",
        "tsa_name": "Lakes",
        "region": "North",
        "source": "Lakes TSA AAC Rationale, November 2019; Lakes TSA Data Package, June 2018",
        "principle": (
            "The official reconstructed THLB (363,194 ha) already embeds the "
            "land-base netdowns, including OGMA, riparian, UWR, roads, steep "
            "slopes and problem forest types. Do not reapply them. Apply only "
            "constraints with a local payload and a clear tactical representation."
        ),
        "thlb": {"aflb_ha": 552_983, "thlb_ha": 363_194, "embedded": THLB_EMBEDDED},
        "applied": APPLIED,
        "deferred_spatial": DEFERRED_SPATIAL,
        "deferred_aspatial": DEFERRED_ASPATIAL,
        "not_modelled": NOT_MODELLED,
        "data_availability": DATA_AVAILABILITY,
        "live_dead": {
            "status": "dead_partition_deferred",
            "note": "The AAC has a 550,000 m3/yr dead partition but the compiled dataset has live volume only; the tactical plan covers the 400,000 m3/yr live conifer + 20,000 m3/yr live deciduous partition.",
        },
        "partitions": {
            "aac_m3_per_year": 970_000,
            "current_aac_before_determination_m3_per_year": 1_648_660,
            "live_conifer_max_m3_per_year": 400_000,
            "live_deciduous_max_m3_per_year": 20_000,
            "dead_max_m3_per_year": 550_000,
            "note": "The live tactical plan is 420,000 m3/yr; the 550,000 m3/yr dead partition is deferred for missing dead-volume data.",
        },
        "conclusion": (
            "The TSA 14 land-base netdowns are embedded in the official THLB. "
            "Applied constraints are the 970,000 m3/yr AAC, the live conifer/"
            "deciduous partition, the three-mill set, native TSR ages/utilization, "
            "the multi-mill route, and the 10-year FHOPS live tactical plan. The "
            "550,000 m3/yr dead partition is deferred because the compiled dataset "
            "has no dead-volume attribute. OGMA/riparian/WTR/UWR, seral/caribou, "
            "grizzly/moose/deer, VQO, hydrological ECA and low-live-volume "
            "performance are deferred because the local payloads are missing. "
            "Dead potential, deciduous by-catch, fire-impacted dead, non-provincial "
            "land/FNWL and grade 4 are deferred aspatial constraints; the low-volume "
            "partition, partial harvesting, climate/carbon and watershed constraints "
            "are not modelled."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(register, indent=2) + "\n")

    applied_rows = ["| Constraint | TSA 14 rule / value | Status | Evidence |", "|---|---|---|---|"]
    for x in APPLIED:
        applied_rows.append(f"| {x['constraint']} | {x['value']} | **{x['status']}** | {x['evidence']} |")
    spatial_rows = ["| Constraint | TSA 14 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_SPATIAL:
        spatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    aspatial_rows = ["| Constraint | TSA 14 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in DEFERRED_ASPATIAL:
        aspatial_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **deferred** | {x['consequence']} |")
    nm_rows = ["| Constraint | TSA 14 rule / value | Status | Consequence |", "|---|---|---|---|"]
    for x in NOT_MODELLED:
        nm_rows.append(f"| {x['constraint']} | {x['dpkg_rule']} | **not modelled** | {x['consequence']} |")
    embedded_rows = ["| Embedded THLB netdown |", "|---|"] + [f"| {x} |" for x in THLB_EMBEDDED]
    p = register["partitions"]
    md = f"""# TSA 14 constraint register — Lakes

Source: {register['source']}.

**Principle:** {register['principle']}

## Applied

{chr(10).join(applied_rows)}

## AAC and partitions

| Item | Value |
|---|---:|
| AAC from 2019-11-21 | **{p['aac_m3_per_year']:,} m³/yr** |
| Current AAC before determination | {p['current_aac_before_determination_m3_per_year']:,} m³/yr |
| Live conifer maximum | {p['live_conifer_max_m3_per_year']:,} m³/yr |
| Live deciduous maximum | {p['live_deciduous_max_m3_per_year']:,} m³/yr |
| Dead maximum | {p['dead_max_m3_per_year']:,} m³/yr |

{p['note']}

## Deferred spatial layers

{chr(10).join(spatial_rows)}

### Data availability

| Layer | Status |
|---|---|
| TSA 14 2019 AAC rationale | {DATA_AVAILABILITY['tsa14_aac_rationale_2019']} |
| TSA 14 2018 data package | {DATA_AVAILABILITY['tsa14_data_package_2018']} |
| TSA 14 TSR instance | {DATA_AVAILABILITY['tsa14_tsr_instance']} |
| Spatial THLB | {DATA_AVAILABILITY['spatial_thlb']} |
| Dead volume | {DATA_AVAILABILITY['dead_volume']} |
| Visual quality objectives | {DATA_AVAILABILITY['vqo']} |
| OGMA | {DATA_AVAILABILITY['ogma']} |
| Riparian | {DATA_AVAILABILITY['riparian']} |
| UWR / WHA | {DATA_AVAILABILITY['uwh']} |
| Wildlife tree patches | {DATA_AVAILABILITY['wildlife_tree_patches']} |
| Seral / caribou | {DATA_AVAILABILITY['seral']} |
| Grizzly / moose / deer | {DATA_AVAILABILITY['grizzly']} |
| Hydrology / ECA | {DATA_AVAILABILITY['hydrology']} |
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
