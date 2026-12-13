# TSA 03 constraint register — Bulkley

Source: Bulkley TSA Data Package, June 2011.

**Principle:** The official reconstructed THLB (283,510 ha) already embeds the land-base netdowns, including OGMA, riparian, UWR/WHA, WTR and deciduous/black spruce exclusions. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 03 rule / value | Status | Evidence |
|---|---|---|---|
| AAC | AAC 833,268 m3/yr effective 2025-06-18 after the FNWL N2M adjustment. The 2014 determination was 852,000 m3/yr (TSA AAC 882,000 less 30,000 community forest). The TSA AAC has sawlog 520,000 and marginal sawlog/pulp 362,000 partitions. | **applied_aggregate** | tsa03_tactical/summary.json |
| Mill set | BC-SAW-352 (Smithers), BC-SAW-680 (Houston), BC-SAW-384 (Burns Lake). | **applied** | scenarios/industrial/tsa03_tactical/facilities.csv |
| Ten-year tactical plan | 10,000-block sample; FHOPS optimal. 8,332,680 m3 over 10 years at 833,268 m3/yr. | **applied** | tsa03_tactical/summary.json |
| Native TSR harvest ages and utilization | Use the compiled-35au-gw TSR curves and native treatment ages; no prior-TSA age override. | **applied** | compiled-35au-gw/treatments.parquet |
| Multi-mill route | 10,000 blocks, 392 component bridges (140.4 km), 5,962.2 km spurs, 3 mills. | **applied** | scenarios/industrial/tsa03_tactical/route_summary.json |

## AAC partitions

| Item | Value |
|---|---:|
| Current AAC | **833,268 m³/yr** |
| 2014 determination | 852,000 m³/yr |
| FNWL N2M adjustment | -18,732 m³/yr |
| Effective date | 2025-06-18 |
| TSA AAC | 882,000 m³/yr |
| Sawlog partition | 520,000 m³/yr |
| Marginal sawlog / pulp | 362,000 m³/yr |
| Community forest | 30,000 m³/yr |
| Minimum M/P share | 41% |

The 2014 determination was 852,000 m3/yr (TSA AAC 882,000 less the 30,000 m3/yr community forest). The current AAC is 833,268 m3/yr effective 2025-06-18 after the First Nation Woodlands Licence (FNWL) N2M adjustment of -18,732 m3/yr. The 41% M/P partition is documented but not enforced.

## Deferred spatial layers

| Constraint | TSA 03 rule / value | Status | Consequence |
|---|---|---|---|
| Marginal sawlog / pulp (M/P) partition | At least 41% of annual harvest must target marginal sawlog or pulp quality stands; the TSA AAC partitions are sawlog 520,000 and M/P 362,000 m3/yr. | **deferred** | The tactical plan meets the aggregate AAC but does not enforce the 41% M/P partition. |
| Visual quality objectives | Table 34 VQO assignments with preservation removed from THLB; retention, partial retention and modification forest cover constraints. | **deferred** | No per-visual-polygon cap is applied. |
| Seral stage and patch size | Table 33 seral-stage targets by landscape unit and BEC subzone; patch-size distribution objectives. | **deferred** | No seral/patch-size constraint is applied. |
| Riparian and WTR | Table 17 riparian reserve/management-zone reductions; Table 18 wildlife tree retention by LU/BEC. | **deferred** | The official THLB is used as-is; riparian/WTR is not re-verified spatially. |
| Community watersheds / fisheries sensitive watersheds | Community watershed and FSW forest cover/ECA constraints. | **deferred** | No watershed/ECA constraint is applied. |
| Grizzly / caribou / moose / goat / mule deer | Bulkley LRMP high-value habitat and forest cover objectives; Telkwa Caribou Herd Recovery Area; grizzly moderate-value habitat. | **deferred** | The official THLB is used as-is; wildlife habitat is not re-verified spatially. |
| Old growth management areas | OGMAs established under the Bulkley LRMP; old-seral targets. | **deferred** | The official THLB is used as-is; OGMA is not re-verified spatially. |

### Data availability

| Layer | Status |
|---|---|
| TSA 03 data package | present (03ts11dp.pdf and extracted text) |
| TSA 03 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | present (official 45,627-row model universe) |
| Visual quality objectives | missing |
| OGMA | missing (embedded in THLB) |
| Riparian | missing (embedded in THLB) |
| UWR / WHA | missing (embedded in THLB) |
| Wildlife tree patches | missing |
| Stand quality | missing |
| Community watershed | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 03 rule / value | Status | Consequence |
|---|---|---|---|
| Non-recoverable losses (NRL) | Table 25: 8,100 m3/yr average annual unsalvaged loss. | **deferred** | The 10-year harvest partition does not model growing stock, so NRL is not deducted. |
| Dead potential / MPB shelf life | Dead potential is not in the yield tables; dead pine is assumed to persist as standing inventory for 15 years. | **deferred** | No dead-potential recovery target or shelf-life constraint is applied. |
| Deciduous-leading stands | Deciduous-leading stands are excluded from the THLB and are not targeted for harvest. | **deferred** | The tactical plan uses one sawlog product and does not separate deciduous volume. |

## Not modelled

| Constraint | TSA 03 rule / value | Status | Consequence |
|---|---|---|---|
| Community forest AAC | The Wetzink'wa Community Forest has a separate AAC; the 2014 TSA AAC of 852,000 m3/yr is the 882,000 m3/yr TSA AAC minus the 30,000 m3/yr community forest. The current AAC is 833,268 m3/yr after the FNWL N2M adjustment. | **not modelled** | The community forest is outside the tactical model. |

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
| Deciduous-leading and black spruce-leading stands |
| Roads, trails and landings |
| Riparian reserve and management zones (Table 17) |
| Ungulate winter range and wildlife habitat areas |
| Old growth management areas |
| Wildlife tree patches (Table 18) |

The official reconstructed THLB is **283,510 ha**;
AFLB is **500,034 ha**.

## Live/dead

**no_dead_partition** — The 2011 DPKG has no live/dead AAC partition; dead potential/MPB shelf life is separate.

## Conclusion

The TSA 03 land-base netdowns are embedded in the official THLB. Applied constraints are the aggregate AAC, the three-mill set, native TSR ages, the multi-mill route, and the 10-year FHOPS tactical plan. The M/P partition, VQO, seral/patch size, riparian/WTR, watersheds, wildlife habitat and OGMA layers are deferred because the local payloads or stand-quality attribute are missing. NRL, dead potential/MPB shelf life and deciduous are deferred aspatial constraints. The current AAC is the FNWL N2M-adjusted 833,268 m3/yr, not the 2014 determination of 852,000 m3/yr.
