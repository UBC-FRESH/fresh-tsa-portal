# TSA 24 constraint register — Prince George

Source: Prince George TSA AAC Rationale, October 2017; Prince George TSA Data Package, 2015; BC TSA page for the 2022 partition reduction and 2025 CF K1N adjustment.

**Principle:** The official reconstructed THLB (3,070,301 ha) already embeds the land-base netdowns, including inoperable, low-productivity, parks, problem forest types, OGMA, UWR, WHA, FSW and stand-level retention. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 24 rule / value | Status | Evidence |
|---|---|---|---|
| AAC | AAC 6,917,231 m3/yr from 2025-08-28 after the Community Forest K1N expansion. The 2017 determination set 8,350,000 m3/yr for the first five years and 7,350,000 m3/yr thereafter. | **applied** | tsa24_tactical/summary.json |
| Mill set | BC-SAW-1472 (Fort St. James), BC-SAW-210 (Mackenzie), BC-SAW-1014 (Burns Lake), BC-SAW-389 (Prince George), BC-SAW-1387 (Hixon), BC-SAW-1253 (Quesnel). | **applied** | scenarios/industrial/tsa24_tactical/facilities.csv |
| Ten-year tactical plan | 20,000-block sample; FHOPS optimal. 69,172,310 m3 over 10 years at 6,917,231 m3/yr. | **applied** | tsa24_tactical/summary.json |
| Native TSR harvest ages and utilization | Compiled-tsr curves; native minimum harvestable criteria and utilization; no prior-TSA age override. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 20,000 blocks, 3,775 component bridges (722.4 km), 26,077.1 km spurs, 6 mills. | **applied** | scenarios/industrial/tsa24_tactical/route_summary.json |

## AAC and partitions

| Item | Value |
|---|---:|
| AAC from 2025-08-28 | **6,917,231 m³/yr** |
| 2017 AAC first five years | 8,350,000 m³/yr |
| 2017 AAC next five years | 7,350,000 m³/yr |
| Supply blocks A/B maximum | 1,500,000 m³/yr |
| Other supply blocks maximum | 5,100,000 m³/yr |
| Deciduous maximum | 62,000 m³/yr |
| Bioenergy maximum | 750,000 m³/yr |

The 2025 AAC is the 2017 two-tier AAC adjusted for the CF K1N expansion. The A/B, C-H, bioenergy and deciduous partition levels after 2025 are not documented and are deferred.

## Deferred spatial layers

| Constraint | TSA 24 rule / value | Status | Consequence |
|---|---|---|---|
| Supply blocks A and B partition | Maximum 1,500,000 m3/yr attributed to supply blocks A and B. | **deferred** | The 1.5M m3/yr A/B cap is not enforced. |
| Other supply blocks (C-H) partition | Maximum 6,100,000 m3/yr for supply blocks C-H, reduced to 5,100,000 m3/yr in October 2022; 62,000 m3/yr of that is deciduous-leading. | **deferred** | The C-H cap and 62,000 m3/yr deciduous partition are not enforced. |
| Bioenergy partition | Maximum 750,000 m3/yr attributed to bioenergy stands (mature, damaged pine-leading stands with <140 m3/ha net merchantable sawlog volume). | **deferred** | The 750,000 m3/yr bioenergy cap is not enforced. |
| UWR-7-026 and proposed UWRs | UWR-7-026 (2016) protects 40,000 ha of northern caribou core and 100,000 ha of conditional moose winter habitat; it was established after the data package and is not in the base case. | **deferred** | The UWR-7-026 constraint is not applied. |
| Proposed fisheries sensitive watersheds | 17 proposed FSWs are near completion; sensitivity analysis shows a 1% mid-term impact. Three established FSWs are modelled. | **deferred** | The 17 proposed FSWs are not applied. |
| Tl'oba grizzly bear WHA | The proposed Tl'oba grizzly WHA is being developed with Tl'azt'en First Nation and is not yet established. | **deferred** | No Tl'oba WHA constraint is applied. |
| OGMA, old forest and seral verification | Spatial OGMAs/old-forest retention are excluded; aspatial LBO old-forest thresholds are modelled. Old interior forest and young patch-size targets are not modelled. | **deferred** | Old-forest and seral constraints are not re-verified spatially. |
| VQO verification | Scenic areas and VQOs are modelled as aspatial limits in the base case. | **deferred** | No visual quality cap is applied. |
| Caribou and grizzly habitat | Caribou and grizzly analyses were completed; UWRs and WHAs cover part of the habitat, but road density and core security are concerns. | **deferred** | No additional caribou/grizzly constraint is applied. |
| Area-based tenure undercount | New area-based tenures not reflected in the base case remove 72,720 ha (2.3%) from the THLB. | **deferred** | The plan may harvest in newly issued tenure areas. |

### Data availability

| Layer | Status |
|---|---|
| TSA 24 2017 AAC rationale | present (prince_george_tsa_rationale_2017.pdf and extracted text, October 2017) |
| TSA 24 2015 data package | present (24tsdp_2015.pdf and extracted text) |
| TSA 24 2025 CF adjustment | documented on the BC TSA page; no separate rationale fetched |
| TSA 24 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | present (official 2017 THLB 100 m grid, 3,070,301 ha) |
| Supply blocks | missing (PDF map only) |
| Bioenergy classification | missing |
| Visual quality objectives | missing |
| OGMA | missing (spatial OGMA embedded in THLB) |
| Riparian | missing (9.5% stand-level retention embedded) |
| UWR / WHA | missing |
| Wildlife tree patches | missing (9.5% stand-level retention embedded) |
| Fisheries sensitive watersheds | missing |
| Caribou | missing |
| Grizzly | missing |
| Cultural heritage | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 24 rule / value | Status | Consequence |
|---|---|---|---|
| Balsam decline | Balsam-leading stands in supply blocks A and B have a 23% mean volume reduction from mortality and heart rot. | **deferred** | The tactical plan uses the compiled curves; the AAC reflects the balsam adjustment. |
| MPB and spruce beetle | MPB salvage and the spruce beetle outbreak drive the short- and mid-term profile; dead pine is no longer economic after five years in the base case. | **deferred** | No dead pine or spruce beetle volume is modelled. |
| Managed-stand yield | YSM data indicate 1980-1986 stands are better modelled with TIPSY; this raises the mid-term 11.5% and could raise the short term 30%. | **deferred** | The AAC reflects the adjustment; the tactical plan uses the compiled curves. |
| Non-recoverable losses | Unsalvaged losses exclude above-normal MPB, spruce beetle and balsam mortality, which are treated separately. | **deferred** | No NRL deduction is applied to the tactical plan. |
| Grade 4 credit | Grade 4 volume can be adjusted in cut control and may allow harvesting above the AAC. | **deferred** | No grade 4 adjustment is applied. |
| Climate and cumulative effects | Climate change and cumulative effects (watershed health, caribou, grizzly) add unquantified risk. | **deferred** | No climate/cumulative-effects adjustment is applied. |

## Not modelled

| Constraint | TSA 24 rule / value | Status | Consequence |
|---|---|---|---|
| Spatial block size, green-up and adjacency | FRPA block-size, green-up and adjacency requirements are in FSPs; salvage/sanitation harvest may be exempt. | **not modelled** | The tactical plan is a volume/route screen, not a spatial schedule. |
| Partial harvesting / alternative silviculture | The base case assumes clearcuts with reserves; partial harvesting is not modelled. | **not modelled** | No partial-cutting system is modelled. |
| Future forest health | Spruce beetle, balsam decline and other future disturbance are not modelled beyond existing dead volume. | **not modelled** | No future forest-health adjustment is applied. |
| Carbon sequestration | A carbon analysis was completed; no adjustment was made to the AAC. | **not modelled** | No carbon objective is included. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Area-based tenures (CFAs, woodlots, FNWLs, research forests) |
| Inoperable areas (500,054 ha) |
| Low-productivity and non-economic stands |
| Parks and protected areas (334,565 ha; Ancient Forest/Chun T'oh Whudujut adds 4,497 ha THLB) |
| Problem forest types (western hemlock 32,544 ha excluded; black spruce 8,292 ha included) |
| Old growth management areas and spatial old-forest retention areas |
| Stand-level retention (9.5% aspatial reduction) |
| Ungulate winter ranges (8; about 281,000 ha no-harvest; 100,000 ha conditional) |
| Wildlife habitat areas (one existing caribou mineral lick WHA) |
| Fisheries sensitive watersheds (3 established) |
| Scenic areas and visual quality objectives |
| Old seral and landscape-level biodiversity targets (LBO) |
| MPB and spruce beetle dead volume |

The official reconstructed THLB is **3,070,301 ha**;
AFLB is **4,762,224 ha**.

## Live/dead

**no_live_dead_partition** — No live/dead partition; the AAC has supply-block, bioenergy and deciduous partitions instead.

## Conclusion

The TSA 24 land-base netdowns are embedded in the official THLB. Applied constraints are the 6,917,231 m3/yr AAC, the six-mill set, native TSR ages/utilization, the multi-mill route, and the 10-year FHOPS tactical plan. The A/B, C-H, bioenergy and deciduous partitions, UWR-7-026, proposed FSWs, Tl'oba WHA, OGMA/seral, VQO, caribou/grizzly and area-based tenure undercount are deferred because the local payloads are missing. Balsam decline, MPB/spruce beetle, managed-stand yield, NRL, grade 4 and climate/cumulative effects are deferred aspatial constraints; spatial block patterns, partial harvesting, future forest health and carbon are not modelled.
