# TSA 07 constraint register — Golden

Source: Golden TSA Data Package, November 2008; Golden TSA AAC Rationale, June 2010.

**Principle:** The official reconstructed THLB (141,530 ha) already embeds the land-base netdowns, including OGMA/MOGMA, caribou, riparian, WTR, UWR and deciduous exclusions. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 07 rule / value | Status | Evidence |
|---|---|---|---|
| AAC | AAC 485,000 m3/yr (June 2010 determination); no partitions. | **applied** | tsa07_tactical/summary.json |
| Mill set | BC-PLY-1690 (Golden), BC-SAW-1704 (Revelstoke), BC-SAW-163 (Golden). | **applied** | scenarios/industrial/tsa07_tactical/facilities.csv |
| Ten-year tactical plan | 13,973-block pool; FHOPS optimal. 4,850,000 m3 over 10 years at 485,000 m3/yr. | **applied** | tsa07_tactical/summary.json |
| Native TSR harvest ages and utilization | Use the compiled-reconstructed TSR curves and native treatment ages; no prior-TSA age override. | **applied** | compiled-reconstructed/treatments.parquet |
| Multi-mill route | 13,973 blocks, 229 component bridges (51.8 km), 10,598.5 km spurs, 3 mills. | **applied** | scenarios/industrial/tsa07_tactical/route_summary.json |

## AAC

| Item | Value |
|---|---:|
| AAC | **485,000 m³/yr** |
| Partitions | None |

No partitions. The MPB salvage uplift (up to 20%) is not a partition.

## Deferred spatial layers

| Constraint | TSA 07 rule / value | Status | Consequence |
|---|---|---|---|
| Visual quality objectives | Table 49 maximum planimetric disturbance by VQO; Table 50 visually effective green-up by slope; Table 51 area-weighted VEG by LU/VQO. | **deferred** | No per-visual-polygon cap is applied. |
| Green-up, adjacency and patch size | Table 48 green-up requirements by management zone; KBLUP adjacency and patch-size objectives. | **deferred** | No green-up/adjacency cap is applied. |
| Old seral and mature-plus-old seral | OGMA and MOGMA no-harvest areas; old-seral and mature-plus-old targets by LU/BEC. | **deferred** | The official THLB is used as-is; seral targets are not re-verified spatially. |
| Caribou HLPO/SARCO habitat | Caribou HLPO and SARCO areas are no-harvest; 23,529 ha gross / 8,348 ha THLB. | **deferred** | The official THLB is used as-is; caribou habitat is not re-verified spatially. |
| Riparian and WTR | Riparian reserve/management-zone buffers; wildlife tree retention areas 1,543 ha. | **deferred** | The official THLB is used as-is; riparian/WTR is not re-verified spatially. |
| Ungulate winter range | Table 52 ungulate winter range requirements. | **deferred** | No UWR forest-cover constraint is applied. |

### Data availability

| Layer | Status |
|---|---|
| TSA 07 data package | present (Golden_TSR4_Data_Pack_Nov22_2008.pdf and extracted text) |
| TSA 07 AAC rationale | present (07ts10ra.pdf and extracted text) |
| TSA 07 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | present (official 67,528-block model universe) |
| Visual quality objectives | missing |
| OGMA | missing (embedded in THLB) |
| Riparian | missing (embedded in THLB) |
| UWR | missing |
| Wildlife tree patches | missing |
| Caribou | missing (embedded in THLB) |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 07 rule / value | Status | Consequence |
|---|---|---|---|
| Non-recoverable losses (NRL) | Table 45: 7,627 m3/yr average annual unsalvaged loss. | **deferred** | The 10-year harvest partition does not model growing stock, so NRL is not deducted. |
| Dead potential volume | Dead potential is not in the VDYP yield tables and is reported separately. | **deferred** | No dead-potential recovery target or grade adjustment is applied. |
| Deciduous-leading stands | Deciduous-leading stands are excluded from the THLB; deciduous volume is netted out of conifer-leading stands. | **deferred** | The tactical plan uses one sawlog product and does not separate deciduous volume. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Tenures not managed within the TSA AAC |
| Protected areas |
| Non-forest types |
| Environmentally sensitive areas (ESA) |
| Areas considered inoperable |
| Sites with low timber-growing potential |
| Problem forest types |
| Deciduous-leading stands and deciduous volume |
| Roads, trails and landings |
| Riparian reserve and management zones (5,194 ha THLB) |
| Caribou HLPO/SARCO no-harvest areas (23,529 ha gross / 8,348 ha THLB) |
| Old growth and mature-plus-old management areas (9,910 ha) |
| Wildlife tree retention areas (1,543 ha) |
| Ungulate winter range |

The official reconstructed THLB is **141,530 ha**;
AFLB is **432,677 ha**.

## Live/dead

**no_dead_partition** — The 2010 AAC has no live/dead partition; dead potential is separate.

## Conclusion

The TSA 07 land-base netdowns are embedded in the official THLB. Applied constraints are the AAC, the three-mill set, native TSR ages, the multi-mill route, and the 10-year FHOPS tactical plan. VQO, green-up/adjacency, old/mature seral, caribou, riparian/WTR and UWR layers are deferred because the local payloads are missing. NRL, dead potential and deciduous are deferred aspatial constraints.
