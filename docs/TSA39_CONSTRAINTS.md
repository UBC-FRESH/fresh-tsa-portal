# TSA 39 constraint register — Sunshine Coast

Source: Sunshine Coast TSA Data Package, July 2010.

This register ports the TSA 23/29/30/31/38 constraint-stack method to TSA 39.
It separates constraints embedded in the official THLB, constraints applied
in the 10-year tactical build, spatial constraints deferred for missing local
payloads, and aspatial constraints not modelled.

**Principle:** The official reconstructed THLB (222,894 ha) already embeds the land-base netdowns, including OGMA, riparian and wildlife tree patch reductions. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 39 rule / value | Status | Evidence |
|---|---|---|---|
| AAC and live partition | AAC 1,050,000 m3/yr; 10-year total 10,500,000 m3. No live/dead partition in the 2010 DPKG. | **applied** | tsa39_tactical/summary.json |
| Deciduous partition | Proportional to the 2010 DPKG partition: 98,000/1,197,949 of AAC = 85,900 m3/yr deciduous; conifer remainder 964,100 m3/yr. | **applied_proxy** | tsa39_tactical/summary.json |
| Mill set (option A) | BC-SAW-488 (Harmac) plus BC-SAW-1467, BC-SAW-1710, BC-SAW-308, BC-SAW-935, BC-SAW-1728. | **applied** | scenarios/industrial/tsa39_tactical/facilities.csv |
| Ten-year tactical plan | 3,633-block pool; FHOPS optimal. Conifer 9,641,000 m3 and deciduous 859,000 m3 over 10 years. | **applied** | tsa39_tactical/summary.json |
| Native TSR harvest ages and utilization | Use the compiled-tsr TSR curves and native treatment ages; no TSA 23/29/30/31/38 age override. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 3,633 blocks, 792 component bridges (389.3 km), 2,654 km spurs, 6 real mills plus the deciduous partition. | **applied** | scenarios/industrial/tsa39_tactical/route_summary.json |

## Deciduous partition

| Item | Value |
|---|---:|
| 2010 DPKG partition | 98,000 m³ |
| 2010 DPKG AAC | 1,197,949 m³ |
| Current AAC | 1,050,000 m³ |
| Current deciduous target | **85,900 m³/yr** |
| Conifer remainder | **964,100 m³/yr** |

Method: Proportional to the 2010 DPKG partition (98,000/1,197,949) applied to the current 1,050,000 m3 AAC.

## Deferred spatial layers

| Constraint | TSA 39 rule / value | Status | Consequence |
|---|---|---|---|
| Visual quality objectives | Table 25: Preservation 1%, Retention 3%, Partial retention 15%/10%/6% by VAC, Modification 20%; 5 m green-up. | **deferred** | No per-visual-polygon cap is applied. |
| Patch size / cutblock adjacency | Maximum 35% below 3 m green-up by landscape unit; maximum opening 40 ha; blocks average 10-15 ha. | **deferred** | No 35% adjacency or 40 ha opening constraint is applied. |
| Community watersheds | 25 community watersheds; maximum 5% below 5 m green-up (1% per year). | **deferred** | No community watershed constraint is applied. |
| Community interface | Maximum 25% below 5 m green-up on the THLB. | **deferred** | No community interface constraint is applied. |
| Old-seral / OGMA | OGMAs approved for 8 of 25 landscape units; Table 26 old-seral retention for the six LUs without OGMAs (Bishop, Brem, Deserted, Narrows, Salmon Inlet, Toba). | **deferred** | The official THLB is used as-is; OGMA/old-seral is not re-verified spatially. |
| Wildlife tree retention | 7% default WTP allowance; BEC-specific weighted reductions 6.67-7.9%, reduced by 75% to 1.67-1.98% THLB area reduction. | **deferred** | The official THLB is used as-is; the residual WTP area reduction is not re-verified. |
| Riparian and ESA spatial verification | 3% stream riparian reserve; Tables 13-14 buffer widths; ESA reductions are part of the THLB netdown. | **deferred** | The official THLB is used as-is; the netdown is not re-verified spatially. |
| Wildlife habitat areas | Grizzly, marbled murrelet, Vananda Creek stickleback WHAs, and ungulate winter range; no harvest or salvage in specified areas. | **deferred** | No WHA/UWR constraint is applied. |
| Helicopter operability verification | Heli-logging is employed; Table 21 gives historical performance but no fixed partition. | **deferred** | No helicopter volume target or spatial verification is applied. |

### Data availability

| Layer | Status |
|---|---|
| TSA 39 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | present (official calibrated model universe) |
| Visual quality objectives | missing |
| OGMA | missing |
| Riparian | missing |
| Community watershed | missing |
| Community interface | missing |
| Wildlife habitat | missing |
| Ungulate winter range | missing |
| Wildlife tree patches | missing |
| Helicopter operability | missing (embedded in THLB) |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 39 rule / value | Status | Consequence |
|---|---|---|---|
| Non-recoverable losses (NRL) | Table 22: 12,650 m3/yr average annual unsalvaged loss. | **deferred** | The 10-year harvest partition does not model growing stock, so NRL is not deducted. |
| Partial cutting / variable retention | Alternative silvicultural systems including partial cutting and retention are used, especially near communities. | **deferred** | No retention volume adjustment is applied. |

## Not modelled

| Constraint | TSA 39 rule / value | Status | Consequence |
|---|---|---|---|
| Harvest profile priorities | Sensitivity tests include cedar ≥30%, fir ≥40%, and hemlock/balsam/spruce ≤25% of harvest; the base case does not impose them. | **not modelled** | The tactical plan is volume- and cost-driven, not species-profile constrained. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Land not administered by the Forest Service for timber supply |
| Non-forest types |
| Environmentally sensitive areas (ESA) |
| Areas considered inoperable (including helicopter operability mapping) |
| Sites with low timber-growing potential |
| Unmerchantable forest types |
| Roads, trails and landings |
| Cultural heritage resources |
| Riparian reserve and management zones (Tables 13-14) |
| Wildlife habitat areas and ungulate winter range |
| Old growth management areas (approved, draft and proposed) |
| Wildlife tree patches (existing mapped areas) |

The official reconstructed THLB is **222,894 ha**;
AFLB is **425,863 ha**.

## Live/dead

**no_dead_partition** — The 2010 DPKG has no live/dead AAC partition. The deciduous partition is modelled separately.

## Conclusion

The TSA 39 land-base netdowns are embedded in the official THLB. Applied constraints are the AAC/live assumption, the 85,900 m3/yr deciduous partition proxy, option A mills, native TSR ages, the multi-mill route, and the 10-year FHOPS tactical plan. Visual, patch-size/adjacency, community watershed/interface, old-seral/OGMA, WTR, riparian/ESA, wildlife habitat/UWR and helicopter operability layers are deferred because the local payloads are missing. NRL and partial-cutting retention are deferred aspatial constraints.
