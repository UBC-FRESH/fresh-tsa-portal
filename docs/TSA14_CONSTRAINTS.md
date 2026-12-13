# TSA 14 constraint register — Lakes

Source: Lakes TSA AAC Rationale, November 2019; Lakes TSA Data Package, June 2018.

**Principle:** The official reconstructed THLB (363,194 ha) already embeds the land-base netdowns, including OGMA, riparian, UWR, roads, steep slopes and problem forest types. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 14 rule / value | Status | Evidence |
|---|---|---|---|
| AAC | AAC 970,000 m3/yr effective 2019-11-21; current AAC 1,648,660 m3/yr. The AAC includes live conifer (max 400,000), live deciduous (max 20,000) and dead (max 550,000) partitions. | **applied** | tsa14_tactical_partition/out/result.json |
| Live conifer / deciduous partition | 400,000 m3/yr live conifer maximum and 20,000 m3/yr live deciduous maximum, enforced in the tactical plan. | **applied** | tsa14_tactical_partition/out/result.json |
| Mill set | BC-SAW-1014 (Burns Lake), BC-SAW-1377 (Burns Lake), BC-SAW-1731 (Burns Lake). | **applied** | scenarios/industrial/tsa14_tactical/facilities.csv |
| Ten-year live tactical plan | 20,000-block sample; FHOPS optimal. 4,200,000 m3 live over 10 years at 420,000 m3/yr. | **applied** | tsa14_tactical_partition/out/result.json |
| Native TSR harvest ages and utilization | Compiled-tsr curves; native minimum harvestable ages (170 m3/ha; 80 years for managed stands) and utilization; no prior-TSA age override. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 20,000 blocks, 714 component bridges (150.3 km), 8,717.8 km spurs, 3 mills. | **applied** | scenarios/industrial/tsa14_tactical/route_summary.json |

## AAC and partitions

| Item | Value |
|---|---:|
| AAC from 2019-11-21 | **970,000 m³/yr** |
| Current AAC before determination | 1,648,660 m³/yr |
| Live conifer maximum | 400,000 m³/yr |
| Live deciduous maximum | 20,000 m³/yr |
| Dead maximum | 550,000 m³/yr |

The live tactical plan is 420,000 m3/yr; the 550,000 m3/yr dead partition is deferred for missing dead-volume data.

## Deferred spatial layers

| Constraint | TSA 14 rule / value | Status | Consequence |
|---|---|---|---|
| Dead-volume partition | Maximum 550,000 m3/yr attributable to dead volume; the base case assumed 400,000 m3/yr of merchantable dead pine in the first decade and the AAC adds 150,000 m3/yr for fire-impacted dead volume. | **deferred** | The tactical plan covers only the 420,000 m3/yr live partition; the 550,000 m3/yr dead partition is not modelled. |
| OGMA, riparian, WTR and UWR verification | OGMA 86,864 ha, riparian 19,619 ha net, WTR and mountain goat UWR are embedded in the THLB. | **deferred** | The official THLB is used as-is; these constraints are not re-verified spatially. |
| Seral stage and caribou migration corridor | Lakes North/South SRMP mature/old seral targets and early-seral limits in the Chelaslie Caribou Migration Corridor; ESSF old-growth deficit. | **deferred** | No seral or caribou corridor constraint is applied. |
| Grizzly bear, moose and deer habitat | FSP commitments for grizzly, moose and deer; road density is a concern for aquatic ecosystems and grizzly survival. | **deferred** | No grizzly/moose/deer habitat constraint is applied. |
| Visual quality objectives | VQOs were legally established in 2010 and modelled in the base case; sensitivity impacts are small (0.3% short-term, 2% long-term). | **deferred** | No visual quality cap is applied. |
| Hydrological integrity / ECA and cumulative effects | No designated community watersheds or FSWs; an ECA protocol and comprehensive watershed assessment are recommended for the next TSR. Aquatic and grizzly cumulative-effects assessments were completed. | **deferred** | No ECA or cumulative-effects constraint is applied. |
| Low live-volume stand performance | The 400,000 m3/yr live conifer level depends on shifting harvest to stands with <170 m3/ha and beetle-affected stands (125 m3/ha balsam, 80 pine, 82 spruce); no low-volume partition was implemented. | **deferred** | The plan does not enforce the low-live-volume harvest profile the AAC depends on. |

### Data availability

| Layer | Status |
|---|---|
| TSA 14 2019 AAC rationale | present (14tsra_2019.pdf and extracted text, November 2019) |
| TSA 14 2018 data package | present (14tsdp_2018.pdf and extracted text, June 2018) |
| TSA 14 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | present (official 2018 THLB layer, 363,194 ha) |
| Dead volume | missing (compiled dataset has live volume only) |
| Visual quality objectives | missing |
| OGMA | missing (embedded in THLB) |
| Riparian | missing (embedded in THLB) |
| UWR / WHA | missing |
| Wildlife tree patches | missing |
| Seral / caribou | missing |
| Grizzly / moose / deer | missing |
| Hydrology / ECA | missing |
| Cultural heritage | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 14 rule / value | Status | Consequence |
|---|---|---|---|
| Dead potential volume | Endemic dead potential is about 6.7% of existing stands older than 60 years; after accounting for dead volume already in the VRI, about 3% remains and the base case underestimates timber supply by up to 3%. | **deferred** | The live tactical plan does not add dead potential. |
| Deciduous by-catch | Including the deciduous component of coniferous-leading stands is a 5% short-term underestimate; the AAC adds a 20,000 m3/yr deciduous partition. | **deferred** | The plan enforces the 20,000 m3/yr deciduous cap but does not model by-catch volume separately. |
| Fire-impacted dead volume | Dead volume from low- and medium-severity fire-impacted stands results in a 150,000 m3/yr underestimate in the base case. | **deferred** | No fire-impacted dead volume is added to the live plan. |
| Non-provincial land and FNWL adjustments | Cheslatta settlement fee-simple transfer overestimates timber supply 1.6% short / 2.9% long; two FNWLs incorrectly excluded underestimate it 2%; net effect about a 3% underestimate. | **deferred** | The AAC accounts for the net adjustment; the tactical plan uses the compiled THLB as-is. |
| Grade 4 volume and credit | Grade 4 volume delivered to a non-sawlog facility can be adjusted downward in cut control; recent amendments charge all grade 4 residual volume. | **deferred** | No grade 4 credit or volume adjustment is modelled. |

## Not modelled

| Constraint | TSA 14 rule / value | Status | Consequence |
|---|---|---|---|
| Low live-volume partition | District staff recommended a partition limiting live volume from stands with >140 m3/ha; the chief forester did not implement it, relying on monitoring and potential future adjustment. | **not modelled** | No low-live-volume partition is enforced. |
| Partial harvesting and commercial thinning | Commercial thinning is not a current management practice; the base case assumes clearcuts with reserves. | **not modelled** | No partial harvesting or thinning is modelled. |
| Climate change and carbon | Climate and carbon analyses were completed; no adjustment was made to the AAC. | **not modelled** | No climate or carbon objective is included. |
| Community watersheds and fisheries sensitive watersheds | There are no designated community watersheds or FSWs in the Lakes TSA; no specific hydrological constraints were modelled. | **not modelled** | No watershed constraint is applied. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Non-provincial lands (private, Indian reserves, federal, municipal; about 71,000 ha) |
| Area-based tenures (CFAs, woodlots, FNWLs; 10,088 ha FNWL / 7,965 ha THLB excluded in error; AAC +2%) |
| Cheslatta Carrier settlement fee-simple lands (future transfer; AAC -1.6% short / -2.9% long) |
| Existing roads, trails and landings (10,698 ha CMFLB) and future permanent access (4,673 ha THLB) |
| Slopes greater than 40% (13,471 ha CMFLB; 7,193 ha THLB removed) |
| Old growth management areas (86,864 ha) |
| Riparian buffers (31,821 ha CFMLB; 19,619 ha THLB removed) |
| Problem forest types (deciduous-leading; SBS >140 yr <140 m3/ha; ESSF >250 yr <140 m3/ha) |
| Low-site and inoperable stands |
| Mountain goat UWR and caribou migration corridor (seral constraints) |
| Wildlife tree retention (base-case reduction; source value not stated in the rationale) |
| Fire-impacted and MPB-killed dead volume (inventory dead layer; not a live THLB netdown) |

The official reconstructed THLB is **363,194 ha**;
AFLB is **552,983 ha**.

## Live/dead

**dead_partition_deferred** — The AAC has a 550,000 m3/yr dead partition but the compiled dataset has live volume only; the tactical plan covers the 400,000 m3/yr live conifer + 20,000 m3/yr live deciduous partition.

## Conclusion

The TSA 14 land-base netdowns are embedded in the official THLB. Applied constraints are the 970,000 m3/yr AAC, the live conifer/deciduous partition, the three-mill set, native TSR ages/utilization, the multi-mill route, and the 10-year FHOPS live tactical plan. The 550,000 m3/yr dead partition is deferred because the compiled dataset has no dead-volume attribute. OGMA/riparian/WTR/UWR, seral/caribou, grizzly/moose/deer, VQO, hydrological ECA and low-live-volume performance are deferred because the local payloads are missing. Dead potential, deciduous by-catch, fire-impacted dead, non-provincial land/FNWL and grade 4 are deferred aspatial constraints; the low-volume partition, partial harvesting, climate/carbon and watershed constraints are not modelled.
