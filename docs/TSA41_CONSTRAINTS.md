# TSA 41 constraint register — Dawson Creek

Source: Dawson Creek TSA Data Package, September 2011.

This register ports the TSA 23/29/30/31/38/39/40 constraint-stack method to
TSA 41. It separates constraints embedded in the official THLB, constraints
applied in the 10-year tactical build, spatial constraints deferred for
missing local payloads, and aspatial constraints not modelled.

**Principle:** The official reconstructed THLB (758,335 ha) already embeds the land-base netdowns, including UWR, OGMA, riparian and WTP reductions. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 41 rule / value | Status | Evidence |
|---|---|---|---|
| AAC and partitions | AAC 1,791,846 m3/yr; small-diameter pine 100,000 m3/yr; deciduous 825,200 m3/yr; conifer remainder 866,646 m3/yr. 10-year total 17,918,460 m3. | **applied_proxy** | tsa41_tactical/summary.json |
| Mill set (option A) | BC-SAW-383, BC-SAW-609, BC-SAW-1171 (conifer) plus BC-OSB-382 (deciduous). | **applied** | scenarios/industrial/tsa41_tactical/facilities.csv |
| Ten-year tactical plan | 7,011-block pool; FHOPS optimal. Conifer 8,666,460 m3, deciduous 8,252,000 m3, small pine 1,000,000 m3. | **applied** | tsa41_tactical/summary.json |
| Native TSR harvest ages and utilization | Use the compiled-tsr TSR curves and native treatment ages; no prior-TSA age override. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 7,011 blocks, 2,003 component bridges (733.8 km), 4,419 km spurs, 4 real mills plus the small-pine partition. | **applied** | scenarios/industrial/tsa41_tactical/route_summary.json |

## Partitions

| Item | Value |
|---|---:|
| Small-diameter pine | **100,000 m³/yr** |
| Deciduous | **825,200 m³/yr** |
| Conifer remainder | **866,646 m³/yr** |
| Total AAC | **1,791,846 m³/yr** |

Small pine is the DPKG partition. Deciduous is a proxy: 46.05% of the scheduled live volume applied to the AAC; conifer is the remainder.

## Deferred spatial layers

| Constraint | TSA 41 rule / value | Status | Consequence |
|---|---|---|---|
| Visual quality objectives | Table 17: Preservation 1%, Retention 5%, Partial retention 10%, Modification 20%, Maximum modification 33%; 4.9 m green-up. | **deferred** | No per-visual-polygon cap is applied. |
| Integrated resource management adjacency | Table 17: 33% maximum disturbance, 3 m green-up, THLB by landscape unit. | **deferred** | No IRM 33% adjacency cap is applied. |
| Ungulate winter range | U-9-001: 20% mature/old conifer with >=40% canopy in the polygon. U-9-002: 100% retention except Category A. | **deferred** | The official THLB is used as-is; UWR is not re-verified spatially. |
| Grizzly bear early seral retention | Early seral forest cover requirements for priority grizzly habitat, based on the Biodiversity Guidebook intermediate BEO for NDT 1 and 2. | **deferred** | No grizzly early-seral constraint is applied. |
| Old forest retention / OGMA | Spatial OGMA no-harvest; Table 18 old-forest retention 17-84% by NDU and patch-size distribution. | **deferred** | The official THLB is used as-is; old-forest retention is not re-verified spatially. |
| Wildlife tree patches | Table 19: total WTP 6-7% by landscape unit; 3-3.5% applied in the base case. | **deferred** | The official THLB is used as-is; the 50% WTP reduction is not re-verified. |
| Riparian and ESA spatial verification | Table 7 riparian buffers for streams, wetlands and lakes; ESA reductions are part of the THLB netdown. | **deferred** | The official THLB is used as-is; the netdown is not re-verified spatially. |
| Identified wildlife habitat | Bull trout, trumpeter swan, northern goshawk, fisher, grizzly, mountain goat and caribou habitat objectives. | **deferred** | No species-specific habitat constraint is applied. |

### Data availability

| Layer | Status |
|---|---|
| TSA 41 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | present (official 141,572-row model universe) |
| Visual quality objectives | missing |
| OGMA | missing |
| Riparian | missing |
| UWR | missing (embedded in THLB) |
| Grizzly | missing |
| Wildlife tree patches | missing |
| Wildlife habitat | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 41 rule / value | Status | Consequence |
|---|---|---|---|
| Non-recoverable losses (NRL) | Table 15 annual unsalvaged losses by stand type (conifer, small pine, deciduous, mixed wood); MPB pine mortality is spatially reflected in the model. | **deferred** | The 10-year harvest partition does not model growing stock, so NRL is not deducted. |
| Pine harvest profile | For the next two decades, at least 70% of the conifer licensee harvest should be pine volume. | **deferred** | The tactical plan does not enforce a 70% pine share; the small-pine partition is the only pine-specific constraint applied. |
| Mixed-wood / variable retention | Mixed-wood stands contribute to conifer or deciduous depending on composition; shelterwood and variable retention are used in some stands. | **deferred** | The plan uses leading-species partitions and does not apply a retention volume adjustment. |

## Not modelled

| Constraint | TSA 41 rule / value | Status | Consequence |
|---|---|---|---|
| MPB dead-potential grade recovery | Dead potential grades are tracked separately for the AAC determination; the model harvests the deciduous and conifer profiles. | **not modelled** | No dead-potential grade recovery target is applied. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Land not administered by the Forest Service for timber supply |
| Non-forest types |
| Environmentally sensitive areas (ESA) |
| Areas considered inoperable / geographically isolated |
| Sites with low timber-growing potential |
| Unmerchantable forest types and non-commercial deciduous species |
| Roads, trails and landings |
| Cultural heritage resources |
| Riparian reserve and management zones (Table 7) |
| Ungulate winter range (U-9-001 and U-9-002) |
| Wildlife habitat areas |
| Spatial old growth management areas |
| Wildlife tree patches (mapped existing) |

The official reconstructed THLB is **758,335 ha**;
AFLB is **1,598,262 ha**.

## Live/dead

**no_dead_partition** — The 2011 DPKG has no live/dead AAC partition; MPB dead-potential grades are tracked separately.

## Conclusion

The TSA 41 land-base netdowns are embedded in the official THLB. Applied constraints are the AAC partitions (small pine, deciduous proxy, conifer), option A mills, native TSR ages, the multi-mill route, and the 10-year FHOPS tactical plan. Visual, IRM adjacency, UWR, grizzly, old forest/OGMA, WTP, riparian/ESA and identified wildlife habitat layers are deferred because the local payloads are missing. NRL, the 70% pine profile, and mixed-wood retention are deferred aspatial constraints.
