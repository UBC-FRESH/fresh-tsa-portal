# TSA 30 constraint register — Fraser

Source: Fraser TSA Data Package, May 2003.

This register ports the TSA 23/29 constraint-stack method to TSA 30. It
separates constraints embedded in the official THLB, constraints applied in
the 10-year tactical build, spatial constraints deferred for missing local
payloads, and aspatial constraints not modelled.

**Principle:** The official reconstructed THLB (250,405 ha) already embeds the land-base netdowns. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 30 rule / value | Status | Evidence |
|---|---|---|---|
| AAC and 100% live assumption | AAC 1,220,808 m3/yr; 100% live. The May 2003 DPKG has no live/dead partition. | **applied** | tsa30_tactical/summary.json |
| Mill set (option A) | BC-SAW-23, BC-SAW-695, BC-SAW-1703, BC-SAW-363, BC-SAW-488. | **applied** | scenarios/industrial/tsa30_tactical/facilities.csv |
| Ten-year tactical live plan | 1,220,808 m3/yr for 10 years = 12,208,080 m3; 8,000-block sample; FHOPS optimal. | **applied** | tsa30_tactical/summary.json |
| Native TSR harvest ages and utilization | Use the compiled-btc TSR curves and native treatment ages; no TSA 23/29 age override. | **applied** | compiled-btc/treatments.parquet |
| Multi-mill route | 8,000 blocks, 772 component bridges (237.3 km), 5,840 km spurs, 5 mills. | **applied** | scenarios/industrial/tsa30_tactical/route_summary.json |

## Deferred spatial layers

| Constraint | TSA 30 rule / value | Status | Consequence |
|---|---|---|---|
| Visual quality objectives (rVQC) | Table 20: R 3%, PRL 15%, PRM 10%, PRH 6%, M 20% maximum disturbance; 5 m green-up in visual polygons. | **deferred** | No per-visual-polygon cap is applied to the 10-year plan. |
| IRM adjacency surrogate | Table 20: 25% maximum disturbance, 3 m green-up, THLB within an LU outside visual areas. | **deferred** | No IRM 25% adjacency cap is applied. |
| Community watersheds | Table 20: 5% maximum disturbance, 5-year green-up. | **deferred** | No community watershed cap is applied. |
| Spotted owl long-term habitat | Table 20: LTOH + replacement area tracked over 100 years in each activity centre; matrix harvest priority in Table 15. | **deferred** | No LTOH constraint or matrix harvest priority is applied. |
| Deer and goat winter range | Table 20: retain the existing percentage of deer/goat winter range in an LU; 100-year retention age. | **deferred** | No winter-range retention constraint is applied. |
| Old-seral forest cover | Table 21: old-growth requirement by NDT and biodiversity emphasis option (L/I/H); old seral >250 years in NDT 1,2,4 and >140 years in NDT 3. | **deferred** | No old-seral retention constraint is applied. |
| Wildlife tree retention by LU/BEC | Table 22: WTR 3-18% by landscape unit and BEC subzone; reduce by 3% where OGMAs are in place; 200 m non-THLB buffer can meet the requirement; WTR <2 ha does not count. | **deferred** | No within-block WTR retention haircut is applied. Volume and area are upper bounds before WTR. |
| Riparian and ESA spatial verification | Tables 5 and 10-12: ESA and riparian reserve/management-zone reductions are part of the THLB netdown. | **deferred** | The official THLB is used as-is; the netdown is not re-verified spatially. |

### Data availability

| Layer | Status |
|---|---|
| TSA 30 TSR instance | present (model universe, AFLB/LHLB checkpoints, single-LU GPKG) |
| Spatial THLB | present (tsa30_thlb.gdb, single THLB layer) |
| VQO | missing |
| OGMA | missing |
| Riparian | missing |
| Community watershed | missing |
| Spotted owl LTOH | missing |
| Ungulate winter range | missing |
| LU/BEC seral | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 30 rule / value | Status | Consequence |
|---|---|---|---|
| Non-recoverable losses (NRL) | Table 16: 18,425 m3/yr average annual unsalvaged loss (fire 15,925 + wind 2,500). | **deferred** | The 10-year harvest partition does not model growing stock, so NRL is not deducted. Include it in a full NDY/strategic run. |
| Variable retention / volume retention | Section 6.1.5: variable retention is practiced, but the DPKG says retention percentages were not available and would be gathered later. | **deferred** | No variable-retention volume reduction is applied. |

## Not modelled

| Constraint | TSA 30 rule / value | Status | Consequence |
|---|---|---|---|
| Second-growth harvest priority | Table 15: minimum 20% of the first 20 years from stands under 105 years; spotted owl matrix harvest priority. | **not modelled** | The tactical sample is volume-stratified, not age-priority weighted. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Land not administered by the Forest Service for timber supply |
| Non-forest types (alpine, wetland, lakes, rock, shrub) |
| Environmentally sensitive areas (ESA S1/A1 etc.; Table 5) |
| Areas considered inoperable (Table 6) |
| Sites with low timber-growing potential (Table 7) |
| Unmerchantable / problem forest types (Table 8) |
| Roads, trails and landings |
| Cultural heritage resources (Table 9) |
| Riparian reserve and management zones (Tables 10-12) |
| Wildlife habitat areas considered unavailable |
| Long-term spotted owl habitat (LTOH) |
| Sites with adequate productivity but low projected volume |
| Old growth management areas |
| Wildlife tree retention areas (mapped existing) |

The official reconstructed THLB is **250,405 ha**;
AFLB is **816,847 ha**.

## Live/dead

**100_percent_live** — The May 2003 DPKG has no live/dead partition.

## Conclusion

The TSA 30 land-base netdowns are embedded in the official THLB. Applied constraints are the AAC/100% live assumption, option A mills, native TSR ages, the 8,000-block multi-mill route, and the 10-year FHOPS tactical plan. Visual, IRM, community watershed, spotted owl, winter range, old-seral, WTR and riparian layers are deferred because the local payloads are missing. NRL and variable retention are deferred aspatial constraints.
