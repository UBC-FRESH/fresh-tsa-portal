# TSA 38 constraint register — Arrowsmith

Source: Arrowsmith TSA Data Package, September 2015.

This register ports the TSA 23/29/30/31 constraint-stack method to TSA 38.
It separates constraints embedded in the official THLB, constraints applied
in the 10-year tactical build, spatial constraints deferred for missing local
payloads, and aspatial constraints not modelled.

**Principle:** The official reconstructed THLB (54,444 ha) already embeds the land-base netdowns, including the 3.5% within-cutblock WTR reduction. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 38 rule / value | Status | Evidence |
|---|---|---|---|
| AAC and live partition | AAC 272,911 m3/yr; 10-year total 2,729,110 m3. No live/dead partition in the 2015 DPKG. | **applied** | tsa38_tactical/summary.json |
| Deciduous NRFL partition | 6,300 m3/yr red-alder partition (2.31% of AAC); conifer remainder 266,611 m3/yr. | **applied** | tsa38_tactical/summary.json |
| Mill set (option A local) | BC-SAW-1276, BC-SAW-1708, BC-SAW-1064 (conifer) plus BC-PAP-938 (deciduous/pulp). | **applied** | scenarios/industrial/tsa38_tactical/facilities.csv |
| Ten-year tactical plan | 13,948-block pool; FHOPS optimal. Conifer 2,666,110 m3 and deciduous 63,000 m3 over 10 years. | **applied** | tsa38_tactical/summary.json |
| Native TSR harvest ages and utilization | Use the compiled-tsr TSR curves and native treatment ages; no TSA 23/29/30/31 age override. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 13,948 blocks, 1,298 component bridges (276.6 km), 4,296 km spurs, 4 mills. | **applied** | scenarios/industrial/tsa38_tactical/route_summary.json |

## Deciduous partition

| Item | Value |
|---|---:|
| Red-alder NRFL | **6,300 m³/yr** |
| Share of AAC | 2.31% |
| Conifer remainder | 266,611 m³/yr |

## Deferred spatial layers

| Constraint | TSA 38 rule / value | Status | Consequence |
|---|---|---|---|
| Visual quality objectives | Table 29 outside Clayoquot: Preservation 0.5%, Retention 3%/5%, Partial retention 10%/15%, Modification 20%/25%; 5 m green-up. Table 30 inside Clayoquot: PR 40%/30%, R 20%; 6-8 m green-up. | **deferred** | No per-visual-polygon cap is applied. |
| Cutblock adjacency / green-up | No more than 25% of THLB stands below green-up; cutblock size distribution. | **deferred** | No 25% adjacency constraint is applied. |
| Community interface areas | Identified areas near urban areas where modified harvesting practices apply; rate-of-harvest constraints. | **deferred** | No community interface rate constraint is applied. |
| Community watersheds | Community watershed designations and modified harvesting practices. | **deferred** | No community watershed constraint is applied. |
| Spotted owl / marbled murrelet | Wildlife habitat areas and retention management for spotted owl and marbled murrelet. | **deferred** | No spotted owl or marbled murrelet constraint is applied. |
| Ungulate winter range | Wildlife habitat areas and ungulate winter range retention. | **deferred** | No UWR constraint is applied. |
| Old-seral / OGMA | 40% old-seral target; legal, transitional and draft OGMAs used in the base case. | **deferred** | The official THLB is used as-is; OGMA/old-seral is not re-verified spatially. |
| Wildlife tree retention | Minimum 7% of total area in WTRAs; 3.5% within cutblocks; no WTR required within 250 m of non-contributing land base. | **deferred** | No within-block WTR haircut is applied; the 3.5% THLB reduction is embedded in the official THLB. |
| Riparian and ESA spatial verification | Tables 15-16 riparian reserve/management-zone buffers; ESA reductions are part of the THLB netdown. | **deferred** | The official THLB is used as-is; the netdown is not re-verified spatially. |
| Clayoquot reserve network / east-west distribution / Gulf Islands | Clayoquot Sound reserve network objectives; east/west harvest distribution; little or no harvest on many Gulf Islands. | **deferred** | No Clayoquot/east-west/Gulf Islands rate constraint is applied. |

### Data availability

| Layer | Status |
|---|---|
| TSA 38 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | present (official 114,940-cell model universe) |
| Visual quality objectives | missing |
| OGMA | missing |
| Riparian | missing |
| Community watershed | missing |
| Community interface | missing |
| Spotted owl / marbled murrelet | missing |
| Ungulate winter range | missing |
| Wildlife tree patches | missing |
| Clayoquot network | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 38 rule / value | Status | Consequence |
|---|---|---|---|
| Non-recoverable losses (NRL) | Table 24: 8,038 m3/yr average annual unsalvaged loss within the THLB. | **deferred** | The 10-year harvest partition does not model growing stock, so NRL is not deducted. |
| Variable retention volume adjustment | 18% average retention across the TSA; 40% in Clayoquot Sound; -18%/-40% regeneration-cohort volume adjustment. | **deferred** | No retention volume adjustment is applied to the tactical plan. |
| Root disease yield adjustment | OAF 2 increased to 12.5% for Douglas-fir <65 years in 2015 and 10% for future Douglas-fir in the east zone. | **deferred** | The compiled-tsr curves may embed the adjustment; it is not independently verified in the tactical plan. |

## Not modelled

| Constraint | TSA 38 rule / value | Status | Consequence |
|---|---|---|---|
| East/west harvest reporting | Report activities by Barkley (west) and Cowichan/Nanaimo (east) timber supply blocks. | **not modelled** | The tactical plan does not enforce an east/west split. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Land not administered by the Forest Service for timber supply |
| Non-forest types |
| Environmentally sensitive areas (ESA) |
| Areas considered inoperable (economic operability assessment, 2014) |
| Sites with low timber-growing potential |
| Unmerchantable forest types (conifer <300 m3/ha at 150 years; red alder <200 m3/ha or >70 years) |
| Roads, trails and landings |
| Cultural heritage resources |
| Riparian reserve and management zones (Tables 15-16) |
| Wildlife habitat areas and ungulate winter range |
| Old growth management areas (legal, transitional and draft) |
| Wildlife tree retention areas (mapped existing) |

The official reconstructed THLB is **54,444 ha**;
AFLB is **114,940 ha**.

## Live/dead

**no_dead_partition** — The 2015 DPKG has no live/dead AAC partition. The deciduous NRFL 6,300 m3/yr is modelled as a partition.

## Conclusion

The TSA 38 land-base netdowns are embedded in the official THLB. Applied constraints are the AAC/live assumption, the 6,300 m3/yr deciduous NRFL partition, option A local mills, native TSR ages, the multi-mill route, and the 10-year FHOPS tactical plan. Visual, adjacency, community interface/watershed, wildlife, UWR, old-seral/OGMA, WTR, riparian/ESA and Clayoquot/east-west/Gulf Islands layers are deferred because the local payloads are missing. NRL, variable retention and root-disease adjustments are deferred aspatial constraints.
