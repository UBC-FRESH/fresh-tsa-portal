# TSA 01 constraint register — Arrow

Source: Arrow TSA Data Package, April 2016; Arrow TSA AAC Rationale, November 2017.

This register ports the TSA 23/29/30/31/38/39/40/41/43/44/45/48 constraint-stack
method to TSA 01. It separates constraints embedded in the official THLB,
constraints applied in the 10-year tactical build, spatial constraints
deferred for missing local payloads, and aspatial constraints not modelled.

**Principle:** The official reconstructed THLB (186,466 ha) already embeds the land-base netdowns, including OGMA, riparian, UWR/caribou, grizzly WHA, WTP and deciduous-leading exclusions. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 01 rule / value | Status | Evidence |
|---|---|---|---|
| AAC | AAC 500,000 m3/yr (November 2017 determination); no partitions. | **applied** | tsa01_tactical/summary.json |
| Mill set | BC-SAW-1383, BC-SAW-920, BC-PAP-957. | **applied** | scenarios/industrial/tsa01_tactical/facilities.csv |
| Ten-year tactical plan | 10,416-block pool; FHOPS optimal. 5,000,000 m3 over 10 years at 500,000 m3/yr. | **applied** | tsa01_tactical/summary.json |
| Native TSR harvest ages and utilization | Use the compiled-btc TSR curves and native treatment ages; no prior-TSA age override. | **applied** | compiled-btc/treatments.parquet |
| Multi-mill route | 10,416 blocks, 482 component bridges (156.9 km), 3,579.1 km spurs, 3 mills. | **applied** | scenarios/industrial/tsa01_tactical/route_summary.json |

## AAC

| Item | Value |
|---|---:|
| AAC | **500,000 m³/yr** |
| Partitions | None |

No partitions. A steep-slope partition was considered but not established.

## Deferred spatial layers

| Constraint | TSA 01 rule / value | Status | Consequence |
|---|---|---|---|
| Cutblock adjacency / patch size | Maximum 33% of THLB below 2.5 m by landscape unit; 40 ha maximum block size. | **deferred** | No 33% adjacency cap is applied. |
| Community / domestic watersheds | Maximum 30% of CFLB below 6 m in each community/domestic watershed. | **deferred** | No watershed/ECA constraint is applied. |
| Visual quality objectives | Table 23: Retention 2/3/4%, Partial retention 6.7/10/13.3%, Modification 16.7/20/23.3% by VAC; VEG by slope (Table 24). | **deferred** | No per-visual-polygon cap is applied. |
| Old / mature seral and connectivity | Table 25 old- and mature-seral requirements by LU/BEC/NDT/BEO; ecosystem connectivity corridor targets. | **deferred** | The official THLB is used as-is; seral/connectivity is not re-verified spatially. |
| Ungulate winter range / mountain caribou / grizzly | UWR forest cover objectives (Table 22); mountain caribou no-harvest areas; grizzly WHA no harvest. | **deferred** | The official THLB is used as-is; wildlife habitat is not re-verified spatially. |
| Wildlife tree patches | Default 3.5% per block and 7% annual; modelled as a 5% area reduction. | **deferred** | The official THLB is used as-is; the 5% WTP reduction is not re-verified. |
| Riparian and ESA spatial verification | Table 16 riparian reserve/management-zone buffers; ESA reductions are part of the THLB netdown. | **deferred** | The official THLB is used as-is; the netdown is not re-verified spatially. |

### Data availability

| Layer | Status |
|---|---|
| TSA 01 data package | present (01tsdp16.pdf and extracted text) |
| TSA 01 AAC rationale | present (arrow_tsa_rationale_2017.pdf and extracted text) |
| TSA 01 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | present (official 51,396-row model universe) |
| Visual quality objectives | missing |
| OGMA | missing (embedded in THLB) |
| Riparian | missing (embedded in THLB) |
| UWR | missing (embedded in THLB) |
| Wildlife tree patches | missing |
| Community watershed | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 01 rule / value | Status | Consequence |
|---|---|---|---|
| Non-recoverable losses (NRL) | Table 18: 35,449 m3/yr average annual unsalvaged loss. | **deferred** | The 10-year harvest partition does not model growing stock, so NRL is not deducted. |
| Dead potential volume | Dead potential grades are reported separately and are not in the yield tables. | **deferred** | No dead-potential recovery target or grade adjustment is applied. |
| Mixed deciduous | Deciduous species in mixed stands are not typically utilized; deciduous-leading stands over 40 years are netted out. | **deferred** | The tactical plan uses one sawlog product and does not separate deciduous volume. |

## Not modelled

| Constraint | TSA 01 rule / value | Status | Consequence |
|---|---|---|---|
| Steep-slope partition | The 2017 rationale considered but did not establish a steep-slope partition. | **not modelled** | No steep-slope partition is applied. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Tenures not managed within the TSA AAC |
| Protected areas (including Valhalla Provincial Park) |
| Non-forest types |
| Environmentally sensitive areas (ESA) |
| Areas considered inoperable |
| Sites with low timber-growing potential |
| Problem forest types |
| Deciduous-leading stands over 40 years of age |
| Roads, trails and landings |
| Riparian reserve and management zones (Table 16) |
| Ungulate winter range and mountain caribou no-harvest areas |
| Grizzly bear wildlife habitat areas |
| Old growth management areas (non-legal provincial layer) |
| Wildlife tree patches (5% area reduction) |

The official reconstructed THLB is **186,466 ha**;
AFLB is **501,246 ha**.

## Live/dead

**no_dead_partition** — The 2017 AAC has no live/dead partition; dead potential is reported separately.

## Conclusion

The TSA 01 land-base netdowns are embedded in the official THLB. Applied constraints are the AAC, the three-mill set, native TSR ages, the multi-mill route, and the 10-year FHOPS tactical plan. Adjacency, community watersheds, VQO, old/mature seral, UWR/caribou/grizzly, WTP and riparian/ESA layers are deferred because the local payloads are missing. NRL, dead potential, mixed deciduous and the steep-slope partition are deferred or not modelled.
