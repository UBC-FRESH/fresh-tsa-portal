# TSA 02 constraint register — Boundary

Source: Boundary TSA Data Package, June 2011; Boundary TSA AAC Rationale, 2014.

This register ports the TSA 23/29/30/31/38/39/40/41/43/44/45/48 constraint-stack
method to TSA 02. It separates constraints embedded in the official THLB,
constraints applied in the 10-year tactical build, spatial constraints
deferred for missing local payloads, and aspatial constraints not modelled.

**Principle:** The official reconstructed THLB (272,286 ha) already embeds the land-base netdowns, including OGMA, riparian, UWR, grizzly WHA, WTP and deciduous-leading exclusions. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 02 rule / value | Status | Evidence |
|---|---|---|---|
| AAC | AAC 619,746 m3/yr (2018 determination); no partitions. | **applied** | tsa02_tactical/summary.json |
| Mill set | BC-SAW-1383, BC-SAW-1287, BC-PAP-679. | **applied** | scenarios/industrial/tsa02_tactical/facilities.csv |
| Ten-year tactical plan | 18,056-block pool; FHOPS optimal. 6,197,460 m3 over 10 years at 619,746 m3/yr. | **applied** | tsa02_tactical/summary.json |
| Native TSR harvest ages and utilization | Use the compiled-btc TSR curves and native treatment ages; no prior-TSA age override. | **applied** | compiled-btc/treatments.parquet |
| Multi-mill route | 18,056 blocks, 626 component bridges (114.8 km), 10,719.8 km spurs, 3 mills. | **applied** | scenarios/industrial/tsa02_tactical/route_summary.json |

## AAC

| Item | Value |
|---|---:|
| AAC | **619,746 m³/yr** |
| Partitions | None |

No partitions.

## Deferred spatial layers

| Constraint | TSA 02 rule / value | Status | Consequence |
|---|---|---|---|
| Cutblock adjacency / patch size | Maximum 33% of THLB below 2.5 m by landscape unit; 40 ha maximum block size. | **deferred** | No 33% adjacency cap is applied. |
| Community / domestic watersheds | Maximum 30% of CFLB below 5 m in each community watershed. | **deferred** | No watershed/ECA constraint is applied. |
| Visual quality objectives | Table 18: Retention 0.1/0.7/1.5%, Partial retention 1.6/4.3/7.0%, Modification 7.1/12.5/18.0% by VAC; VEG by slope (Table 19). | **deferred** | No per-visual-polygon cap is applied. |
| Old / mature seral and connectivity | Table 20 old- and mature-seral requirements by LU/BEC/NDT/BEO. | **deferred** | The official THLB is used as-is; seral/connectivity is not re-verified spatially. |
| Ungulate winter range / grizzly | UWR 8-001, 8-007, 8-008, 8-009, 8-010 constraints (Table 17); grizzly GWM not modelled. | **deferred** | The official THLB is used as-is; wildlife habitat is not re-verified spatially. |
| Wildlife tree patches | Default 7% retention; modelled as a 5.5% yield-table reduction. | **deferred** | The official THLB is used as-is; the 5% WTP reduction is not re-verified. |
| Riparian and ESA spatial verification | Table 11 riparian reserve/management-zone buffers; ESA reductions are part of the THLB netdown. | **deferred** | The official THLB is used as-is; the netdown is not re-verified spatially. |

### Data availability

| Layer | Status |
|---|---|
| TSA 02 data package | present (02ts11dp.pdf and extracted text) |
| TSA 02 AAC rationale | present (Boundary AAC rationale 2014 (not local)) |
| TSA 02 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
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

| Constraint | TSA 02 rule / value | Status | Consequence |
|---|---|---|---|
| Non-recoverable losses (NRL) | Table 14: 29,572 m3/yr average annual unsalvaged loss. | **deferred** | The 10-year harvest partition does not model growing stock, so NRL is not deducted. |
| Dead potential volume | Dead potential grades are reported separately and are not in the yield tables. | **deferred** | No dead-potential recovery target or grade adjustment is applied. |
| Mixed deciduous | Deciduous species in mixed stands are not typically utilized; deciduous-leading stands over 40 years are netted out. | **deferred** | The tactical plan uses one sawlog product and does not separate deciduous volume. |

## Not modelled

| Constraint | TSA 02 rule / value | Status | Consequence |
|---|---|---|---|
| Grizzly bear GWM | General Wildlife Measures for grizzly bear were established, but the DPKG says grizzly bear was not modelled. | **not modelled** | No grizzly bear constraint is applied. |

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
| Deciduous-leading stands over 40 years of age |
| Roads, trails and landings |
| Riparian reserve and management zones (Table 11) |
| Ungulate winter range (mule deer, moose, mountain goat, bighorn sheep) |
| Grizzly bear wildlife habitat areas |
| Old growth management areas (non-legal provincial layer) |
| Wildlife tree patches (5.5% yield-table reduction) |

The official reconstructed THLB is **272,286 ha**;
AFLB is **406,433 ha**.

## Live/dead

**no_dead_partition** — The 2014 AAC has no live/dead partition; dead potential is reported separately.

## Conclusion

The TSA 02 land-base netdowns are embedded in the official THLB. Applied constraints are the AAC, the three-mill set, native TSR ages, the multi-mill route, and the 10-year FHOPS tactical plan. Adjacency, community watersheds, VQO, old/mature seral, UWR/grizzly, WTP and riparian/ESA layers are deferred because the local payloads are missing. NRL, dead potential, mixed deciduous and the steep-slope partition are deferred or not modelled.
