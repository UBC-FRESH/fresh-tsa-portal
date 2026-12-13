# TSA 48 constraint register — North Island

Source: North Island TSA Data Package, July 2020.

This register ports the TSA 23/29/30/31/38/39/40/41/43/44/45 constraint-stack
method to TSA 48. It separates constraints embedded in the official THLB,
constraints applied in the 10-year tactical build, spatial constraints
deferred for missing local payloads, and aspatial constraints not modelled.

**Principle:** The official reconstructed THLB (172,388 ha) already embeds the land-base netdowns, including OGMA, riparian, UWR, WTR and deciduous-leading inclusions. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 48 rule / value | Status | Evidence |
|---|---|---|---|
| AAC | Current AAC 1,096,000 m3/yr (2024 instance); the 2020 DPKG AAC is 1,248,100 m3/yr with no partitions. | **applied** | tsa48_tactical/summary.json |
| Mill set | BC-SAW-488 (Harmac), BC-SAW-1153, BC-SAW-711, BC-SAW-1706. | **applied** | scenarios/industrial/tsa48_tactical/facilities.csv |
| Ten-year tactical plan | 20,000-block sample; FHOPS optimal. 10,960,000 m3 over 10 years at 1,096,000 m3/yr. | **applied** | tsa48_tactical/summary.json |
| Native TSR harvest ages and utilization | Use the compiled-tsr TSR curves and native treatment ages; no prior-TSA age override. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 20,000 blocks, 3,001 component bridges (368.0 km), 3,823.5 km spurs, 4 mills. | **applied** | scenarios/industrial/tsa48_tactical/route_summary.json |

## AAC

| Item | Value |
|---|---:|
| Current AAC (2024 instance) | **1,096,000 m³/yr** |
| 2020 DPKG AAC | 1,248,100 m³/yr |
| Partitions | None |

The 2020 DPKG AAC has no partitions. The 2024 instance AAC is 1,096,000 m3/yr; the tactical plan uses the current AAC.

## Deferred spatial layers

| Constraint | TSA 48 rule / value | Status | Consequence |
|---|---|---|---|
| Old growth / OGMA / seral | Legal, Section 8 and draft OGMAs removed from THLB; NSOGO aspatial targets where no draft OGMA; VILUP SMZ mature+old 25-33%. | **deferred** | The official THLB is used as-is; OGMA/seral is not re-verified spatially. |
| Visual quality objectives | Table 42 VQO assignment by planimetric view and VAC; VILUP scenic objectives. | **deferred** | No per-visual-polygon cap is applied. |
| Adjacency / green-up / patch size | Section 7.3.1 adjacency, green-up and patch-size distribution objectives. | **deferred** | No adjacency/green-up cap is applied. |
| Community watersheds / fisheries sensitive watersheds | Table 39 community watersheds; Table 40 fisheries sensitive watersheds with ECA limits. | **deferred** | No watershed/ECA constraint is applied. |
| Ungulate winter range / elk visual cover | UWR 13,456 ha gross / 314 ha THLB; Sayward elk visual cover constraints. | **deferred** | The official THLB is used as-is; UWR/elk is not re-verified spatially. |
| Wildlife tree retention | Minimum 3.5% per cutblock and 7% of annual cutblock area; VILUP SMZ targets; existing WTRAs 9,609 ha. | **deferred** | No within-block WTR haircut is applied. |
| Riparian and ESA spatial verification | Riparian 21,532 ha gross / 9,155 ha THLB; ESA reductions are part of the THLB netdown. | **deferred** | The official THLB is used as-is; the netdown is not re-verified spatially. |
| Marbled murrelet / northern goshawk WHA | Additional WHAs and draft WHAs for marbled murrelet and northern goshawk. | **deferred** | No species-specific WHA constraint is applied. |

### Data availability

| Layer | Status |
|---|---|
| TSA 48 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | present (official 68,120-row model universe) |
| Visual quality objectives | missing |
| OGMA | missing (embedded in THLB) |
| Riparian | missing (embedded in THLB) |
| UWR | missing (embedded in THLB) |
| Wildlife tree patches | missing |
| Community watershed | missing |
| FSW | missing |
| WHA | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 48 rule / value | Status | Consequence |
|---|---|---|---|
| Non-recoverable losses (NRL) | Table 44: 2,921 m3/yr average annual unsalvaged loss. | **deferred** | The 10-year harvest partition does not model growing stock, so NRL is not deducted. |
| Dead potential volume | Dead potential is not in the VDYP7 yield tables and is reported separately for the AAC decision. | **deferred** | No dead-potential recovery target or grade adjustment is applied. |
| Deciduous demand | Deciduous-leading stands are in the THLB (6,735 ha, 96% red alder); demand is limited but present. | **deferred** | The tactical plan uses one sawlog product and does not separate deciduous volume. |

## Not modelled

| Constraint | TSA 48 rule / value | Status | Consequence |
|---|---|---|---|
| District harvest-flow reporting | The DPKG will report harvest flow by district; no district partition is specified. | **not modelled** | No Strathcona/Kingcome district split is enforced. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Tenures not managed within the TSA AAC (TFLs, community forests, woodlots, First Nations woodland licences) |
| Protected areas |
| Non-forest types |
| Environmentally sensitive areas (ESA) |
| Areas considered inoperable |
| Sites with low timber-growing potential |
| Problem forest types (non-deciduous) |
| Deciduous-leading stands (6,735 ha, 96% red alder) |
| Roads, trails and landings |
| Riparian reserves and management areas (21,532 ha gross / 9,155 ha THLB) |
| Ungulate winter range (13,456 ha gross / 314 ha THLB) |
| Old growth management areas: legal 18,608 ha; Section 8 non-legal 7,771 ha; licensee draft 21,449 ha |
| Wildlife tree retention areas (existing mapped) |

The official reconstructed THLB is **172,388 ha**;
AFLB is **522,557 ha**.

## Live/dead

**no_dead_partition** — The 2020 DPKG has no live/dead AAC partition; dead potential is reported separately.

## Conclusion

The TSA 48 land-base netdowns are embedded in the official THLB. Applied constraints are the current AAC, the four-mill set, native TSR ages, the multi-mill route, and the 10-year FHOPS tactical plan. OGMA/seral, VQO, adjacency, community/FSW watersheds, UWR/elk, WTR, riparian/ESA and WHA layers are deferred because the local payloads are missing. NRL, dead potential and deciduous demand are deferred aspatial constraints.
