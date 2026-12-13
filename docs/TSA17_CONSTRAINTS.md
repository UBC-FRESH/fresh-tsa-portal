# TSA 17 constraint register — Robson Valley

Source: Robson Valley TSA AAC Rationale, May 2014; Robson Valley TSA Data Package, 2012; BC TSA page for the 2021 FNWL N3C adjustment.

**Principle:** The official reconstructed THLB (132,497 ha) already embeds the land-base netdowns, including OGMA, riparian, WTR, UWR, VQO, FSW and inoperable/uneconomic exclusions. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 17 rule / value | Status | Evidence |
|---|---|---|---|
| AAC | AAC 337,574 m3/yr effective 2021-02-01, after the FNWL N3C adjustment; the 2014 AAC was 400,000 m3/yr. | **applied** | tsa17_tactical/summary.json |
| Mill set | BC-SAW-754 (Valemount), BC-SAW-994 (McBride), BC-SAW-1253 (Quesnel), BC-SAW-1387 (Hixon). | **applied** | scenarios/industrial/tsa17_tactical/facilities.csv |
| Ten-year tactical plan | 661-block pool; FHOPS optimal. 3,375,740 m3 over 10 years at 337,574 m3/yr. | **applied** | tsa17_tactical/summary.json |
| Native TSR harvest ages and utilization | Compiled-tsr curves; native minimum harvestable criteria and utilization; no prior-TSA age override. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 661 blocks, 227 component bridges (57.2 km), 632.0 km spurs, 4 mills. | **applied** | scenarios/industrial/tsa17_tactical/route_summary.json |

## AAC and partition

| Item | Value |
|---|---:|
| AAC from 2021-02-01 | **337,574 m³/yr** |
| 2014 AAC | 400,000 m³/yr |
| 2014 accessible partition | 355,000 m³/yr |
| Pro-rata accessible equivalent | 299,597 m³/yr |

The 2021 FNWL N3C adjustment reduced the AAC to 337,574 m3/yr; the post-adjustment accessible partition is not documented. A pro-rata equivalent is about 299,600 m3/yr.

## Deferred spatial layers

| Constraint | TSA 17 rule / value | Status | Consequence |
|---|---|---|---|
| Accessible-area partition | The 2014 AAC included a partition of 355,000 m3/yr for the more accessible areas (Figure 1, Accessibility 2014); the 2021 FNWL adjustment reduced the total AAC to 337,574 m3/yr but the partition's post-adjustment level is not documented. | **deferred** | The plan may overharvest the accessible area; a pro-rata equivalent would be about 299,600 m3/yr. |
| OGMA, riparian, WTR and UWR verification | OGMA, riparian/wildlife corridors (6,931 ha), WTR 7% and UWR U-7-003/U-7-010 are embedded in the THLB. | **deferred** | The official THLB is used as-is; these constraints are not re-verified spatially. |
| VQO, community watersheds and FSW | Scenic areas/VQOs (Highways 5/16, Canoe Mountain), community watersheds/water licences and the Goat/Milk River FSWs are modelled as forest-cover constraints. | **deferred** | No visual, watershed or FSW cover constraint is applied. |
| Aspen-leading stands | Aspen contributes about 11,000 m3/yr in the base case but has had no market; excluding aspen was one of the alternative-forecast adjustments. | **deferred** | The plan does not exclude or partition aspen-leading stands. |
| Old-growth cedar-hemlock and seral | About 39,000 ha of old-growth cedar-hemlock (>140 years), two-thirds outside the THLB; OGMA/non-spatial old-growth objectives apply. | **deferred** | No old-growth/seral constraint is applied. |
| Grizzly bear avalanche-path buffers | A 100 m reserve on each side of important avalanche paths, with selective harvesting pending further research. | **deferred** | No grizzly buffer is applied. |
| MPB dead pine salvage | About 1.5 million m3 of cumulative dead pine is potentially salvageable, 55% in pine-leading stands. | **deferred** | No dead pine salvage volume is modelled. |

### Data availability

| Layer | Status |
|---|---|
| TSA 17 2014 AAC rationale | present (17tsra14.pdf and extracted text, May 2014) |
| TSA 17 2012 data package | present (robson_valley_tsa_data_package.pdf and extracted text) |
| TSA 17 2021 FNWL adjustment | documented on the BC TSA page; no separate rationale fetched |
| TSA 17 2025 data package | available online but the TSR is in progress; not used |
| TSA 17 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | present (official 2014 THLB layer, 132,497 ha) |
| Accessible partition | missing |
| Visual quality objectives | missing |
| OGMA | missing (embedded in THLB) |
| Riparian | missing (embedded in THLB) |
| UWR / WHA | missing |
| Wildlife tree patches | missing (7% reduction embedded) |
| Caribou | missing |
| Grizzly | missing |
| Fisheries sensitive watersheds | missing |
| Community watersheds | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 17 rule / value | Status | Consequence |
|---|---|---|---|
| Stand-level retention | The base case reduced the THLB by 7% (11,133 ha); actual retention is 3% with 4% overlap, so mid-term supply is underestimated by about 4% or 29,000 m3/yr. | **deferred** | The tactical plan uses the compiled THLB and curves; the AAC already reflects the adjustment. |
| Inventory stand age | The 1998 audit and 2011 phase II sampling indicate mature stand age is overestimated by 28-32 years; correcting it adds about 9,000 m3/yr. | **deferred** | The tactical plan uses the compiled curves; the AAC already reflects the adjustment. |
| Dead potential volume | The 2006 log-grade change means dead potential (grades 3/5) is now charged to the AAC and was not in the base case. | **deferred** | No dead potential is added to the live plan. |
| Aspen overestimate | The base case includes about 11,000 m3/yr of aspen but there has been no aspen harvesting due to lack of market demand. | **deferred** | The AAC already reflects the aspen adjustment; the tactical plan does not separate aspen. |
| FNWL N3C adjustment | The 2021 AAC was reduced from 400,000 to 337,574 m3/yr for FNWL N3C; the effect on the 355,000 m3/yr accessible partition is not documented. | **deferred** | The plan uses the post-FNWL total AAC; the partition split is not modelled. |
| Uneconomic areas | 13,660 ha of THLB in currently uneconomic areas contribute 45,000 m3/yr; the 2014 determination kept them in the AAC but attributed a harvest level to the economic area. | **deferred** | The tactical plan may select blocks in uneconomic areas. |

## Not modelled

| Constraint | TSA 17 rule / value | Status | Consequence |
|---|---|---|---|
| Partial harvesting / alternative silviculture | The base case assumes clearcuts with reserves; alternative silviculture is not modelled. | **not modelled** | No partial-cutting system is modelled. |
| Climate change | Climate change is expected to affect growth and disturbance; the effect is not quantified. | **not modelled** | No climate adjustment is applied. |
| Community watershed ECA | Community watersheds are managed through FSP commitments; no explicit ECA constraint was modelled. | **not modelled** | No ECA cap is applied. |
| Deciduous market development | Aspen harvesting has not occurred due to lack of market demand; no demand scenario is modelled. | **not modelled** | No aspen market or partition is modelled. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Community forest agreements, woodlots, private land, non-productive areas and lineal features |
| Old growth management areas (northern/southern landscape units and draft South Trench OGMAs) |
| Riparian/wildlife movement corridors (6,931 ha; 30% <3 m, 200 m clearcut limit, 40% basal area) |
| Wildlife tree retention (7% of THLB; 11,133 ha) |
| Caribou UWR U-7-003 and mule deer UWR U-7-010 |
| Scenic areas and VQOs (Highways 5 and 16, Canoe Mountain, side drainages) |
| Fisheries sensitive watersheds (Goat and Milk Rivers) |
| Community watersheds and water licences |
| Grizzly bear avalanche-path buffers (100 m each side) |
| Inoperable/uneconomic areas (13,660 ha THLB; 45,000 m3/yr) |
| Low-productivity and non-productive forest |
| Aspen-leading stands (included, about 11,000 m3/yr in the base case) |
| Old-growth cedar-hemlock (about 39,000 ha >140 years; two-thirds outside the THLB) |

The official reconstructed THLB is **132,497 ha**;
AFLB is **462,280 ha**.

## Live/dead

**no_live_dead_partition** — No live/dead partition; the AAC has an accessible-area partition instead.

## Conclusion

The TSA 17 land-base netdowns are embedded in the official THLB. Applied constraints are the 337,574 m3/yr AAC, the four-mill set, native TSR ages/utilization, the multi-mill route, and the 10-year FHOPS tactical plan. The accessible-area partition, OGMA/riparian/WTR/UWR, VQO/watersheds/FSW, aspen, old-growth cedar-hemlock, grizzly buffers and MPB dead pine are deferred because the local payloads are missing. Stand-level retention, inventory age, dead potential, aspen, the FNWL adjustment and uneconomic areas are deferred aspatial constraints; partial harvesting, climate, community-watershed ECA and aspen markets are not modelled.
