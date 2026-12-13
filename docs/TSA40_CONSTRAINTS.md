# TSA 40 constraint register — Fort St. John

Source: Fort St. John TSA Data Package, May 2015.

This register ports the TSA 23/29/30/31/38/39 constraint-stack method to
TSA 40. It separates constraints embedded in the official THLB, constraints
applied in the 10-year tactical build, spatial constraints deferred for
missing local payloads, and aspatial constraints not modelled.

**Principle:** The official reconstructed THLB (1,020,817 ha) already embeds the land-base netdowns, including caribou/UWR, riparian, OGMA and WTP reductions. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 40 rule / value | Status | Evidence |
|---|---|---|---|
| AAC and conifer/deciduous partitions | AAC 2,115,000 m3/yr; conifer 1,200,000 m3/yr; deciduous 915,000 m3/yr. 10-year total 21,150,000 m3. | **applied** | tsa40_tactical/summary.json |
| Mill set (option A) | BC-SAW-1171, BC-OSB-382, BC-SAW-383, BC-SAW-609. | **applied** | scenarios/industrial/tsa40_tactical/facilities.csv |
| Ten-year tactical plan | 15,421-block pool; FHOPS optimal. Conifer 12,000,000 m3 and deciduous 9,150,000 m3 over 10 years. | **applied** | tsa40_tactical/summary.json |
| Native TSR harvest ages and utilization | Use the compiled-tsr TSR curves and native treatment ages; no TSA 23/29/30/31/38/39 age override. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 15,421 blocks, 5,460 component bridges (2,879.3 km), 12,491 km spurs, 4 real mills plus the deciduous partition. | **applied** | scenarios/industrial/tsa40_tactical/route_summary.json |

## Partitions

| Item | Value |
|---|---:|
| Conifer | **1,200,000 m³/yr** |
| Deciduous | **915,000 m³/yr** |
| Total AAC | **2,115,000 m³/yr** |

Both partitions are applied in the 10-year tactical plan.

## Deferred spatial layers

| Constraint | TSA 40 rule / value | Status | Consequence |
|---|---|---|---|
| Visual quality objectives | Table 18: Preservation 0, Retention 0.75%, Partial retention 4.3%, Modification 12.55%, Maximum modification 24.01%; 5 m green-up. | **deferred** | No per-visual-polygon cap is applied. |
| Landscape-level biodiversity seral and early patch targets | Table 20: early patch size targets by NDU; late seral retention 16-41% by NDU; late seral age 140 years (100 for Boreal Plains deciduous). | **deferred** | No seral or early-patch target is applied. |
| Wildlife tree patch retention | Table 21: WTP retention 3-8% by landscape unit, applied as an incremental netdown where other retention is insufficient. | **deferred** | The official THLB is used as-is; the incremental WTP netdown is not verified. |
| Riparian and ESA spatial verification | Tables 13-14 RRZ/RMZ buffer widths for streams, wetlands and lakes; ESA reductions are part of the THLB netdown. | **deferred** | The official THLB is used as-is; the netdown is not re-verified spatially. |
| Caribou / UWR / WHA verification | U-9-004 northern caribou and Stone's sheep; U-9-010 boreal caribou winter range 5,014 ha; U-9-009 Type A 225,984 ha and Type B 322,038 ha; no harvest in Type A and U-9-010. | **deferred** | The official THLB is used as-is; caribou/UWR/WHA is not re-verified spatially. |
| Old growth management areas | OGMAs used in the base case; spatial old-growth retention. | **deferred** | The official THLB is used as-is; OGMA is not re-verified spatially. |
| Grizzly, bull trout and mountain goat habitat | Wildlife habitat areas and GAR orders for grizzly, bull trout and mountain goat. | **deferred** | No species-specific habitat constraint is applied. |

### Data availability

| Layer | Status |
|---|---|
| TSA 40 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | present (official 395,801-row model universe) |
| Visual quality objectives | missing |
| OGMA | missing |
| Riparian | missing |
| NDU / seral | missing |
| Wildlife tree patches | missing |
| Caribou / UWR | missing (embedded in THLB) |
| Wildlife habitat | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 40 rule / value | Status | Consequence |
|---|---|---|---|
| Non-recoverable losses (NRL) | Table 15: 39,217 m3/yr average annual unsalvaged loss within the THLB. | **deferred** | The 10-year harvest partition does not model growing stock, so NRL is not deducted. |
| Incidental deciduous in conifer stands | Section 7.1.3: incidental deciduous volume in conifer-leading stands contributes to the conifer partition and is not modelled separately. | **deferred** | The tactical plan uses leading-species partitions; incidental deciduous is not separately tracked. |
| Variable retention / partial cutting | Partial cutting and retention are used where specified; the DPKG does not give a single TSA-wide retention percentage. | **deferred** | No retention volume adjustment is applied. |

## Not modelled

| Constraint | TSA 40 rule / value | Status | Consequence |
|---|---|---|---|
| Cutblock adjacency | Section 4.1/7.5: there are no adjacency requirements in the Fort St. John SFMP; natural disturbance unit seral and early-patch targets replace adjacency. | **not modelled** | No adjacency constraint is applied; the seral/early-patch targets are deferred separately. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Land not administered by the Forest Service for timber supply |
| Non-forest types |
| Environmentally sensitive areas (ESA) |
| Areas considered inoperable |
| Sites with low timber-growing potential |
| Unmerchantable forest types |
| Roads, trails and landings |
| Cultural heritage resources |
| Riparian reserve and management zones (Tables 13-14) |
| Ungulate winter range and caribou habitat (U-9-004, U-9-009, U-9-010) |
| Wildlife habitat areas |
| Old growth management areas |
| Wildlife tree patches (existing mapped areas) |

The official reconstructed THLB is **1,020,817 ha**;
AFLB is **2,757,161 ha**.

## Live/dead

**no_dead_partition** — The 2015 DPKG has no live/dead AAC partition; dead trees are assumed commercial while standing.

## Conclusion

The TSA 40 land-base netdowns are embedded in the official THLB. Applied constraints are the AAC conifer/deciduous partitions, option A mills, native TSR ages, the multi-mill route, and the 10-year FHOPS tactical plan. Visual, seral/early-patch, WTP, riparian/ESA, caribou/UWR/WHA, OGMA and wildlife habitat layers are deferred because the local payloads are missing. NRL, incidental deciduous and variable retention are deferred aspatial constraints.
