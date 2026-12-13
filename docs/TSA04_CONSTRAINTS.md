# TSA 04 constraint register — Cassiar

Source: Cassiar TSA Data Package, September 2013.

**Principle:** The official reconstructed THLB (207,581 ha) already embeds the land-base netdowns, including OGMA, riparian, WHA/UWR, WTR and deciduous exclusions. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 04 rule / value | Status | Evidence |
|---|---|---|---|
| AAC | Current AAC 119,791 m3/yr (2020; Iskut supply block). The 2002 TSA AAC was 305,000 m3/yr with Iskut 120,000, Dease-Liard 150,000 and Atlin 32,000. | **applied_iskut_block** | tsa04_tactical/summary.json |
| Mill set | BC-SAW-1437 (Kitwanga) and BC-SAW-987 (Terrace). | **applied** | scenarios/industrial/tsa04_tactical/facilities.csv |
| Ten-year tactical plan | 2,394-block pool; FHOPS optimal. 1,197,910 m3 over 10 years at 119,791 m3/yr. | **applied** | tsa04_tactical/summary.json |
| Native TSR harvest ages and utilization | Use the compiled-btc TSR curves and native treatment ages; no prior-TSA age override. | **applied** | compiled-btc/treatments.parquet |
| Multi-mill route | 2,394 blocks, 115 component bridges (57.1 km), 7,575.2 km spurs, 2 mills. | **applied** | scenarios/industrial/tsa04_tactical/route_summary.json |

## AAC partitions

| Item | Value |
|---|---:|
| Current AAC | **119,791 m³/yr** |
| 2002 TSA AAC | 305,000 m³/yr |
| Iskut | 120,000 m³/yr |
| Dease-Liard | 150,000 m³/yr |
| Atlin | 32,000 m³/yr |

The current 119,791 m3/yr AAC is modelled as the Iskut supply-block allocation. Dease-Liard and Atlin are not modelled.

## Deferred spatial layers

| Constraint | TSA 04 rule / value | Status | Consequence |
|---|---|---|---|
| Geographic supply-block partitions | 2002 AAC partitioned into Iskut 120,000, Dease-Liard 150,000 and Atlin 32,000 m3/yr; the Dease-Liard block was not apportioned. | **deferred** | The tactical plan covers the current 119,791 m3/yr Iskut-block AAC; the Dease-Liard and Atlin blocks are not modelled. |
| Pulp-quality stand partition / priority | Pulpwood stands in the Iskut blocks are included in the THLB; pulp is a secondary harvest priority, higher in Iskut-A than Iskut-B. | **deferred** | The tactical plan uses one sawlog product and does not enforce a pulp partition or priority. |
| Visual quality objectives | Table 33: Preservation 0; Retention 1.1/3.0/5.0%; Partial retention 5.1/10/15%; Modification 15.1/20/25.1% by VAC. | **deferred** | No per-VSU visual cap is applied. |
| Old seral and seral-stage distribution | Table 31 old-seral retention for all LUs except Dease-Liard; Table 32 seral targets for Dease-Liard. | **deferred** | No seral constraint is applied. |
| Patch size distribution | Maximum 33% of THLB below 3 m by landscape unit and NDT, outside habitat/SMZ/VQO areas. | **deferred** | No patch-size/adjacency cap is applied. |
| Sensitive watersheds / critical grizzly habitat | Dease-Liard sensitive watersheds maximum 5% age <27 years; critical grizzly habitat minimum 30% >250 years and maximum 25% <3 m. | **deferred** | No watershed or grizzly constraint is applied. |
| Riparian, WTR and OGMA verification | Riparian, wildlife tree patch and OGMA reductions are part of the THLB netdown. | **deferred** | The official THLB is used as-is; the netdown is not re-verified spatially. |

### Data availability

| Layer | Status |
|---|---|
| TSA 04 data package | present (04tsdp13.pdf and extracted text) |
| TSA 04 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | present (official 106,033-block model universe) |
| Visual quality objectives | missing |
| OGMA | missing (embedded in THLB) |
| Riparian | missing (embedded in THLB) |
| UWR / WHA | missing (embedded in THLB) |
| Wildlife tree patches | missing |
| Stand quality | missing |
| Supply blocks | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 04 rule / value | Status | Consequence |
|---|---|---|---|
| Non-recoverable losses (NRL) | Table 28: average annual wildfire loss 41,546 m3/yr. | **deferred** | The 10-year harvest partition does not model growing stock, so NRL is not deducted. |
| Dead potential volume | Dead potential is not in the VDYP yield tables and is reported separately for the AAC decision. | **deferred** | No dead-potential recovery target or grade adjustment is applied. |
| Deciduous-leading stands | Deciduous-leading stands are excluded from the THLB. | **deferred** | The tactical plan uses one sawlog product and does not separate deciduous volume. |

## Not modelled

| Constraint | TSA 04 rule / value | Status | Consequence |
|---|---|---|---|
| Sawlog/pulp harvest priority | Pulp stands are a secondary harvest priority in Iskut-A and lower priority in Iskut-B; sawlog remains primary. | **not modelled** | No sawlog/pulp priority sequence is enforced. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Tenures not managed within the TSA AAC |
| Protected areas and conservancies |
| Non-forest types |
| Environmentally sensitive areas (ESA) |
| Areas considered inoperable |
| Sites with low timber-growing potential |
| Problem forest types |
| Deciduous-leading stands |
| Roads, trails and landings |
| Riparian reserve and management zones |
| Wildlife habitat areas and ungulate winter range |
| Old growth management areas |
| Wildlife tree patches |

The official reconstructed THLB is **207,581 ha**;
AFLB is **2,504,089 ha**.

## Live/dead

**no_dead_partition** — The 2013 DPKG has no live/dead AAC partition; dead potential is separate.

## Conclusion

The TSA 04 land-base netdowns are embedded in the official THLB. Applied constraints are the Iskut-block AAC, the two-mill set, native TSR ages, the multi-mill route, and the 10-year FHOPS tactical plan. Supply-block partitions, pulp priority, VQO, seral, patch size, watersheds, grizzly, riparian/WTR/OGMA are deferred because the local payloads or membership are missing. NRL, dead potential and deciduous are deferred aspatial constraints.
