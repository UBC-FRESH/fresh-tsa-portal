# TSA 44 constraint register — Pacific

Source: Pacific TSA Analysis Report / Data Package, August 2016 (2017 TSR).

This register ports the TSA 23/29/30/31/38/39/40/41/43 constraint-stack method
to TSA 44. It separates constraints embedded in the official THLB, constraints
applied in the 10-year tactical build, spatial constraints deferred for
missing local payloads, and aspatial constraints not modelled.

**Principle:** The official reconstructed THLB (102,187 ha) already embeds the land-base netdowns, including UWR, marbled murrelet, grizzly, OGMA, riparian, WTR and deciduous-leading exclusions. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 44 rule / value | Status | Evidence |
|---|---|---|---|
| AAC and helicopter partition | AAC 845,286 m3/yr; helicopter partition 58,450 m3/yr; conventional remainder 786,836 m3/yr. 10-year total 8,452,860 m3. | **applied_proxy** | tsa44_tactical/summary.json |
| Mill set (option A) | BC-SAW-488 (Harmac), BC-SAW-1467, BC-SAW-905. | **applied** | scenarios/industrial/tsa44_tactical/facilities.csv |
| Ten-year tactical plan | 13,064-block pool; FHOPS optimal. Conventional 7,868,360 m3 and helicopter 584,500 m3 over 10 years. | **applied** | tsa44_tactical/summary.json |
| Native TSR harvest ages and utilization | Use the compiled-tsr TSR curves and native treatment ages; no prior-TSA age override. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 13,064 blocks, 323 component bridges (1,750.7 km), 4,619.7 km spurs, 3 real mills plus the helicopter partition. | **applied** | scenarios/industrial/tsa44_tactical/route_summary.json |

## AAC partitions

| Item | Value |
|---|---:|
| Total AAC | **845,286 m³/yr** |
| Helicopter partition | **58,450 m³/yr** |
| Conventional remainder | **786,836 m³/yr** |
| Clayoquot short-term | 15,920 m³/yr (deferred) |
| Clayoquot long-term | 14,300 m³/yr (deferred) |
| EBM area | 11,544 ha (deferred) |

The helicopter partition is applied as a 58,450 m3/yr proxy. Clayoquot and EBM are deferred; their volume is carried in the conventional total.

## Deferred spatial layers

| Constraint | TSA 44 rule / value | Status | Consequence |
|---|---|---|---|
| Clayoquot Sound partition | 1,769 ha THLB in Block 27; short-term 15,920 m3/yr, long-term 14,300 m3/yr. | **deferred** | Clayoquot volume is carried in the conventional total; the spatial partition is not separately enforced. |
| Ecosystem Based Management partition | 11,544 ha THLB in EBM areas, modelled separately; likely managed under a partition. | **deferred** | EBM volume is carried in the conventional total; the spatial partition is not separately enforced. |
| Visual quality objectives | Table 33: R 1.1/3.0/5.0%, PR 5.1/10/15%, M 15.1/20/25%, MM 25.1/32.5/40% by VAC; Clayoquot SCO PR 40%/30%, R 20%, 6-8 m green-up. | **deferred** | No per-visual-polygon cap is applied. |
| Landscape green-up / adjacency | No more than 25% of THLB below 3 m green-up in each landscape unit; 1.3 m in EFZ. | **deferred** | No 25% adjacency cap is applied. |
| Fisheries sensitive watersheds / community watersheds | FSW ECA limits; community watersheds 910.012 and 930.021 have designated annual harvest limits. | **deferred** | No ECA or community watershed constraint is applied. |
| Ungulate winter range / marbled murrelet / grizzly | UWR 18,777 ha gross, marbled murrelet 2,380 ha, grizzly EBM 592 ha; no-harvest or retention management. | **deferred** | The official THLB is used as-is; species habitat is not re-verified spatially. |
| Old growth / seral | OGMA 30,832 ha gross; mature+old seral targets in SMZs and old-seral targets for undeveloped watersheds. | **deferred** | The official THLB is used as-is; seral/OGMA is not re-verified spatially. |
| Wildlife tree retention | WTR areas 9,003 ha gross / 13,126 ha CFLB; retention targets and a 10% future-yield reduction in high-retention areas. | **deferred** | No within-block WTR haircut is applied. |
| Riparian and ESA spatial verification | Riparian management areas 5,616 ha gross / 28,313 ha CFLB; ESA reductions are part of the THLB netdown. | **deferred** | The official THLB is used as-is; the netdown is not re-verified spatially. |
| Helicopter operability verification | Helicopter harvest areas 9,367 ha THLB; short-term 58,450 m3/yr; marginally economic. | **deferred** | The helicopter partition is a volume/area proxy, not a spatial helicopter land base. |

### Data availability

| Layer | Status |
|---|---|
| TSA 44 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | present (official 46,933-row model universe) |
| Visual quality objectives | missing |
| OGMA | missing (embedded in THLB) |
| Riparian | missing (embedded in THLB) |
| UWR | missing (embedded in THLB) |
| Marbled murrelet | missing (embedded in THLB) |
| Grizzly | missing (embedded in THLB) |
| Wildlife tree patches | missing |
| Clayoquot partition | missing |
| EBM partition | missing |
| Helicopter operability | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 44 rule / value | Status | Consequence |
|---|---|---|---|
| Non-recoverable losses (NRL) | Table 7: 18,057 m3/yr average annual unsalvaged loss. | **deferred** | The 10-year harvest partition does not model growing stock, so NRL is not deducted. |
| High-retention yield reduction | Future stand yield reduced by 10% where retention is higher than 7%. | **deferred** | No retention yield reduction is applied. |

## Not modelled

| Constraint | TSA 44 rule / value | Status | Consequence |
|---|---|---|---|
| Cultural cedar supply | First Nations cultural cedar demand is tracked separately; no volume target is specified. | **not modelled** | No cultural cedar constraint is applied. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Land not administered by the Forest Service for timber supply |
| Non-forest types |
| Environmentally sensitive areas (ESA) |
| Areas considered inoperable |
| Sites with low timber-growing potential |
| Unmerchantable forest types |
| Deciduous-leading stands (non-merchantable) |
| Roads, trails and landings |
| Cultural heritage and cultural cedar areas |
| Riparian management areas (5,616 ha gross / 28,313 ha CFLB) |
| Ungulate winter range (18,777 ha gross / 25,395 ha CFLB) |
| Marbled murrelet reserves (2,380 / 5,253 ha) |
| Class 1 grizzly bear habitat / EBM (592 / 725 ha) |
| Old growth management areas (30,832 / 43,881 ha) |
| Preservation VQO areas (296 / 728 ha) |
| Wildlife tree retention areas (9,003 / 13,126 ha) |

The official reconstructed THLB is **102,187 ha**;
AFLB is **393,559 ha**.

## Live/dead

**no_dead_partition** — The 2016 analysis has no live/dead AAC partition; NRL is 18,057 m3/yr.

## Conclusion

The TSA 44 land-base netdowns are embedded in the official THLB. Applied constraints are the AAC/helicopter partition, option A mills, native TSR ages, the multi-mill route, and the 10-year FHOPS tactical plan. The Clayoquot and EBM partitions, visual, adjacency, hydrology, UWR/murrelet/grizzly, old growth/seral, WTR, riparian/ESA and helicopter operability layers are deferred because the local payloads are missing. NRL and the high-retention yield reduction are deferred aspatial constraints.
