# TSA 15 constraint register — Lillooet

Source: Lillooet TSA AAC Rationale, October 2023; Lillooet TSA Data Package, January 2021.

**Principle:** The official reconstructed THLB (163,040 ha) already embeds the land-base netdowns, including OGMA, WHA, riparian, low-productivity, WTR and archaeological exclusions. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 15 rule / value | Status | Evidence |
|---|---|---|---|
| AAC | AAC 375,000 m3/yr effective 2023-10-12; current AAC 570,000 m3/yr. The AAC has a live maximum of 300,000 m3/yr and a 75,000 m3/yr dead component. | **applied** | tsa15_tactical/summary.json |
| Live partition | Maximum 300,000 m3/yr attributable to live trees; the live plan uses exactly 300,000 m3/yr. | **applied** | tsa15_tactical/summary.json |
| Mill set | BC-PLY-168 (Lillooet), BC-PLY-813 (Savona), BC-SAW-535 (Merritt). | **applied** | scenarios/industrial/tsa15_tactical/facilities.csv |
| Ten-year live tactical plan | 27,370-block pool; FHOPS optimal. 3,000,000 m3 live over 10 years at 300,000 m3/yr. | **applied** | tsa15_tactical/summary.json |
| Native TSR harvest ages and utilization | Compiled-tsr curves; native minimum harvestable criteria and utilization; no prior-TSA age override. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 27,370 blocks, 150 component bridges (36.8 km), 28,808.5 km spurs, 3 mills. | **applied** | scenarios/industrial/tsa15_tactical/route_summary.json |

## AAC and partitions

| Item | Value |
|---|---:|
| AAC from 2023-10-12 | **375,000 m³/yr** |
| Current AAC before determination | 570,000 m³/yr |
| Live maximum | 300,000 m³/yr |
| Live slope <40% maximum | 180,000 m³/yr |
| Dead component | 75,000 m³/yr |

The live-slope<40% maximum is a subset of the 300,000 m3/yr live maximum, not an additional volume. Both the dead and slope partitions are deferred.

## Deferred spatial layers

| Constraint | TSA 15 rule / value | Status | Consequence |
|---|---|---|---|
| Live-slope partition | Of the 300,000 m3/yr live volume, no more than 180,000 m3/yr may come from slopes less than 40%; at least 120,000 m3/yr must come from slopes of 40% or more. | **deferred** | The plan does not enforce the 180,000 m3/yr live-slope<40% maximum or the 120,000 m3/yr steep-slope minimum. |
| Dead-volume partition | 75,000 m3/yr of the AAC is the dead component added to encourage salvage; the live plan is capped at 300,000 m3/yr. | **deferred** | The tactical plan covers only the 300,000 m3/yr live partition; the 75,000 m3/yr dead component is not modelled. |
| TAP old-growth deferral areas | 72,000 ha identified for deferral; the 2023 determination made no adjustment because the areas may become OGMAs and overlap is unclear. | **deferred** | The plan may harvest in areas identified for old-growth deferral. |
| OGMA and WHA verification | OGMA 49,568 ha net and WHA 13,590 ha net are embedded; an additional 1% WHA reduction was recommended. | **deferred** | The official THLB is used as-is; OGMA/WHA are not re-verified spatially. |
| Grizzly bear GAR order | The 2021 Specified Area GAR order for grizzly bear reduces long-term timber supply by about 3.5%; no adjustment was made in the determination. | **deferred** | No grizzly habitat constraint is applied. |
| Ungulate winter range and community watersheds | UWR snow-interception cover for mule deer, bighorn sheep and elk; 24 community watersheds (40,974 ha) with a maximum 30% below 15 m; draft mule deer GAR and 94 ha moose wetland buffer recommended. | **deferred** | No UWR or community-watershed cover constraint is applied. |
| Riparian and stand-level retention verification | Riparian 17,092 ha net and WTR 7% (12,341 ha) are embedded; the WTR overlap correction would add 4,137 ha / 2.54%. | **deferred** | The official THLB is used as-is; riparian/WTR are not re-verified spatially. |
| Very dry sites / low-volume stands | About 14% of the THLB is dry-belt IDF/PP; partial cutting is recommended. Low-volume stands (150-220 m3/ha) are projected to supply 49-85% of the short-term harvest versus 25% historically. | **deferred** | The plan does not enforce partial cutting on dry sites or the low-volume harvest profile. |

### Data availability

| Layer | Status |
|---|---|
| TSA 15 2023 AAC rationale | present (15ts_ra_2023.pdf and extracted text, October 2023) |
| TSA 15 2021 data package | present (15ts_dpkg_Jan2021.pdf and extracted text) |
| TSA 15 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | present (official 2023 THLB layer, 163,040 ha) |
| Dead volume | missing (compiled dataset has live volume only) |
| Slope class | missing |
| Visual quality objectives | missing |
| OGMA | missing (embedded in THLB) |
| Riparian | missing (embedded in THLB) |
| UWR / WHA | missing |
| Wildlife tree patches | missing (7% reduction embedded) |
| TAP deferral areas | missing |
| Grizzly | missing |
| Community watersheds | missing |
| Cultural heritage | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 15 rule / value | Status | Consequence |
|---|---|---|---|
| Dead potential volume | Dead potential is up to 9.3% of live volume for stands older than 60 years; the base case does not include it and no adjustment was made. | **deferred** | The live tactical plan does not add dead potential. |
| Cultural heritage resources | Excluding culturally significant sites not yet protected would reduce timber supply by about 7%. | **deferred** | No cultural-heritage exclusion is applied. |
| Net quantified adjustment | Roads +0.7%, stand-level retention +2.5%, new inventory +2.1%, cultural heritage -7%; net about -1.7%. The live AAC is 3.6% below the base case. | **deferred** | The AAC already reflects the net adjustment; the tactical plan uses the compiled curves. |
| Wildfire and forest health | 2021-2023 fires affected 11,792 ha THLB (6.2% of volume); MPB, spruce beetle and WBB remain active. No adjustment was made. | **deferred** | No fire/forest-health volume adjustment is applied. |
| Wildland urban interface | 10,923 ha of THLB is within the 2.75 km WUI; fuel treatments are managed operationally. | **deferred** | No WUI treatment constraint is applied. |

## Not modelled

| Constraint | TSA 15 rule / value | Status | Consequence |
|---|---|---|---|
| Low-volume stand partition | A low-volume partition was considered but not implemented; the AAC depends on shifting harvest to low-volume stands. | **not modelled** | No low-volume partition is enforced. |
| Partial cutting on very dry sites | Partial cutting with assisted reforestation is recommended in IDF/PP dry-belt stands; the base case is clearcut with reserves. | **not modelled** | No partial-cutting system is modelled. |
| Climate change | Climate change is expected to increase mortality and disturbance; the effect is not quantified. | **not modelled** | No climate adjustment is applied. |
| WUI fuel treatments | Community wildfire interface projects are managed by the district manager; no timber supply adjustment was made. | **not modelled** | No WUI fuel-treatment constraint is applied. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Non-provincial lands (private, Indian reserves, federal, municipal) |
| Area-based tenures (CFAs, woodlots, FNWLs) |
| Roads, trails and landings (gross area; net THLB effect reported as an overestimate of 3,798 ha gross / 1,205 ha THLB) |
| Archaeological sites (724 ha gross; 265 ha THLB) |
| Old growth management areas (74,854 ha gross; 49,568 ha net THLB) |
| Wildlife habitat areas (13,590 ha net THLB; additional 1% reduction) |
| Riparian management areas (54,278 ha gross; 17,092 ha net THLB) |
| Low-productivity sites (767,932 ha gross; 96,758 ha net THLB) |
| Wildlife tree retention (7% of THLB; 12,341 ha) |
| Ungulate winter range snow-interception cover (mule deer, bighorn sheep, elk) |
| Very dry IDF/PP sites (about 14% of THLB; partial cutting encouraged) |
| Wildfire-affected stands (2021-2023; 11,792 ha THLB, about 6.2% of THLB volume) |

The official reconstructed THLB is **163,040 ha**;
AFLB is **513,859 ha**.

## Live/dead

**dead_component_deferred** — The AAC has a 75,000 m3/yr dead component and a 300,000 m3/yr live maximum; the compiled dataset is live-only, so the tactical plan covers the 300,000 m3/yr live portion.

## Conclusion

The TSA 15 land-base netdowns are embedded in the official THLB. Applied constraints are the 375,000 m3/yr AAC, the 300,000 m3/yr live maximum, the three-mill set, native TSR ages/utilization, the multi-mill route, and the 10-year FHOPS live tactical plan. The 75,000 m3/yr dead component and the 180,000 m3/yr live-slope<40% partition are deferred because the compiled dataset has no dead volume or slope class. TAP old-growth, OGMA/WHA, grizzly, UWR, community watersheds, riparian/WTR, dry sites and low-volume stands are deferred because the local payloads are missing. Dead potential, cultural heritage, the net quantified adjustment, wildfire/forest health and WUI are deferred aspatial constraints; low-volume partition, partial cutting, climate and WUI fuel treatments are not modelled.
