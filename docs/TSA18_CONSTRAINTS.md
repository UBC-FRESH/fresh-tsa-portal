# TSA 18 constraint register — Merritt

Source: Merritt TSA AAC Rationale, March 2016.

**Principle:** The official reconstructed THLB (592,687 ha) already embeds the land-base netdowns, including OGMA, WHA, UWR, riparian, WTR, VQO and inoperable/ESA exclusions. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 18 rule / value | Status | Evidence |
|---|---|---|---|
| AAC | AAC 1,200,000 m3/yr from 2021-03-30; the 2016 determination set 1,500,000 m3/yr for 2016-2021 and 1,200,000 m3/yr thereafter. No AAC partitions. | **applied** | tsa18_tactical/summary.json |
| Mill set | BC-SAW-535 (Merritt), BC-SAW-309 (Princeton), BC-SAW-1335 (West Kelowna). | **applied** | scenarios/industrial/tsa18_tactical/facilities.csv |
| Ten-year tactical plan | 20,000-block sample; FHOPS optimal. 12,000,000 m3 over 10 years at 1,200,000 m3/yr. | **applied** | tsa18_tactical/summary.json |
| Native TSR harvest ages and utilization | Compiled-tsr curves; native minimum harvestable criteria and utilization; no prior-TSA age override. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 20,000 blocks, 1,313 component bridges (361.4 km), 9,287.8 km spurs, 3 mills. | **applied** | scenarios/industrial/tsa18_tactical/route_summary.json |

## AAC

| Item | Value |
|---|---:|
| AAC from 2021-03-30 | **1,200,000 m³/yr** |
| AAC 2016-2021 | 1,500,000 m³/yr |
| AAC before 2016 | 2,400,000 m³/yr |
| Partitions | None |

No partitions in the 2016 determination. The two-tier AAC is 1.5 million m3/yr for 2016-2021 and 1.2 million m3/yr from 2021-03-30.

## Deferred spatial layers

| Constraint | TSA 18 rule / value | Status | Consequence |
|---|---|---|---|
| Stoyoma Mountain and Missezula XeXe cultural areas | Stoyoma (6,969 ha, 1.25% of THLB) and XeXe (619 ha) are included in the THLB; excluding Stoyoma reduces short/mid-term supply 1.25%/2.25%. | **deferred** | The plan may harvest in the Stoyoma/XeXe areas. |
| OGMA, WHA, UWR, riparian and WTR verification | OGMA 56,758 ha net, WHA 3,645 ha net, UWR 48,868 ha cover and riparian/WTR reductions are embedded in the THLB. | **deferred** | The official THLB is used as-is; these constraints are not re-verified spatially. |
| Visual quality objectives | VQOs cover about 16% of the TSA and were modelled as per-polygon cover constraints. | **deferred** | No visual quality cap is applied. |
| Community watersheds | Nine designated community watersheds (about 10,000 ha; 1.7% of THLB) were not modelled; including them would reduce the base case by up to 1%. | **deferred** | No community-watershed ECA cap is applied. |
| Draft fisheries sensitive watersheds | Draft GAR orders for the Coldwater and Spius rivers and a temperature-sensitive designation for the Nicola River are not yet approved. | **deferred** | No FSW constraint is applied. |
| Grizzly bear WHAs | Grizzly WHAs 8-083 to 8-089 and other species WHAs are embedded; the 34 new sapsucker WHAs add 995 ha (0.2% THLB). | **deferred** | No WHA constraint is applied beyond the embedded netdown. |
| Low-volume and dry-belt stands | The AAC is predicated on harvesting low-volume stands (150-200 m3/ha) and dry-belt fir, including about 200,000 m3/yr from UWR planning cells. | **deferred** | The plan does not enforce the low-volume/dry-belt harvest profile the AAC depends on. |
| Adjacency | Maximum 33% of the THLB below 3 m by watershed; operational adjacency is likely more restrictive than modelled. | **deferred** | No adjacency cap is applied. |
| MPB dead pine salvage | About 1.5 million m3 of dead pine is potentially salvageable; 50,000 m3/yr was added to the AAC for five years and 100,000 m3 is outside the AAC. | **deferred** | No dead pine salvage volume is modelled. |

### Data availability

| Layer | Status |
|---|---|
| TSA 18 2016 AAC rationale | present (merritt_tsa_rationale.pdf and extracted text, March 2016) |
| TSA 18 2009 data package | present (Merritt_Draft_Data_Package_Final_2009Apr07.pdf and extracted text) |
| TSA 18 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | present (official 2015 THLB mask, 592,687 ha) |
| Visual quality objectives | missing |
| OGMA | missing (embedded in THLB) |
| Riparian | missing (embedded in THLB) |
| UWR / WHA | missing |
| Wildlife tree patches | missing (aspatial reduction embedded) |
| Community watersheds | missing |
| Fisheries sensitive watersheds | missing |
| Cultural heritage | missing |
| Dead pine | missing (compiled dataset has live volume only) |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 18 rule / value | Status | Consequence |
|---|---|---|---|
| Non-recoverable losses (NRL) | Spruce beetle, windthrow and wildfire NRL were not excluded from the base case, resulting in about 47,000 m3/yr (4%) overestimation. | **deferred** | The AAC already reflects the 4% reduction; the tactical plan does not deduct NRL. |
| Wildlife tree retention error | A land-base reduction error for WTR understated short/mid-term supply by 30,000 m3/yr (2.5%). | **deferred** | The AAC already reflects the +30,000 m3/yr adjustment. |
| Regenerating stand volume | Using free-growing survey densities instead of establishment densities understated mid-term supply by 6% from 2066. | **deferred** | The tactical plan uses the compiled curves; the AAC already reflects the adjustment. |
| Genetic gain | Class A seed use was underestimated, understating mid-term supply by 2-5% from 2066. | **deferred** | The AAC already reflects the genetic-gain adjustment. |
| Riparian underestimation | Riparian reserves were underestimated by about 1%, overestimating the base case by 1%. | **deferred** | The AAC already reflects the 1% reduction. |
| UWR deficit | The UWR cover target could not be met in 177 planning cells, a 5,703 ha (1%) deficit. | **deferred** | The AAC already reflects the 1% reduction. |
| Community-watershed overestimate | Not modelling community-watershed constraints resulted in up to a 1% overestimate. | **deferred** | The AAC already reflects the reduction. |

## Not modelled

| Constraint | TSA 18 rule / value | Status | Consequence |
|---|---|---|---|
| Climate change | Projected warming and drying are expected to shift ecosystems and disturbance; no adjustment was made. | **not modelled** | No climate adjustment is applied. |
| Cumulative effects | A cumulative-effects assessment covered fish, moose, grizzly, mule deer, OGMAs and visual quality; no timber supply adjustment was made. | **not modelled** | No cumulative-effects constraint is applied. |
| Partial harvesting / selection systems | The base case assumes clearcuts with reserves; selection harvesting in dry-belt fir is encouraged but not modelled. | **not modelled** | No partial-cutting system is modelled. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Community forest agreements, woodlots, private land, non-productive areas and lineal features |
| Existing roads, trails and landings (19,841 ha net) |
| Environmentally sensitive areas (48,000 ha) and inoperable areas (35,000 ha) |
| Known archaeological sites (2,160 ha gross; 588 ha net THLB) |
| Old growth management areas (114,467 ha gross; 56,758 ha net THLB) |
| Wildlife habitat areas (3,645 ha net; 34 new Williamson's sapsucker WHAs add 995 ha) |
| Ungulate winter range area reduction (48,868 ha cover requirement; 5,703 ha deficit) |
| Riparian buffers (underestimated by about 1%) |
| Wildlife tree retention (4% FSP plus 8.1% additional actual retention) |
| Visual quality objectives (about 16% of the TSA) |
| Community watersheds (9 watersheds, about 10,000 ha, 1.7% of THLB; not modelled) |
| Stoyoma Mountain (6,969 ha, 1.25% of THLB) and Missezula XeXe (619 ha) included in the THLB |
| Grizzly bear WHAs 8-083 to 8-089 and other species WHAs |
| MPB dead pine (about 1.5 million m3 potentially salvageable; outside the live AAC) |

The official reconstructed THLB is **592,687 ha**;
AFLB is **805,857 ha**.

## Live/dead

**no_live_dead_partition** — No live/dead partition; the AAC has no partitions. Dead pine salvage is additional to the live AAC.

## Conclusion

The TSA 18 land-base netdowns are embedded in the official THLB. Applied constraints are the 1,200,000 m3/yr AAC, the three-mill set, native TSR ages/utilization, the multi-mill route, and the 10-year FHOPS tactical plan. Stoyoma/XeXe, OGMA/WHA/UWR/riparian/WTR, VQO, community watersheds, draft FSWs, grizzly WHAs, low-volume/dry-belt stands, adjacency and MPB dead pine are deferred because the local payloads are missing. NRL, WTR error, regenerating stand volume, genetic gain, riparian, UWR and community-watershed adjustments are deferred aspatial constraints; climate, cumulative effects and partial harvesting are not modelled.
