# TSA 05 constraint register — Cranbrook

Source: Cranbrook TSA Data Package, May 2016.

**Principle:** The official reconstructed THLB (351,765 ha) already embeds the land-base netdowns, including OGMA, riparian, WHA/UWR, WTR and deciduous exclusions. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 05 rule / value | Status | Evidence |
|---|---|---|---|
| AAC | Current AAC 808,000 m3/yr (2017; 33,000 marginal-stand partition). The 2002 TSA AAC was 898,210 m3/yr with Cranbrook 33,000, sawlog 775,000 and residual 0. | **applied** | tsa04_tactical/summary.json |
| Mill set | BC-SAW-132 (Elko), BC-SAW-1288 (Wynndel), BC-SAW-456 (Cranbrook). | **applied** | scenarios/industrial/tsa04_tactical/facilities.csv |
| Ten-year tactical plan | 10,000-block sample; FHOPS optimal. 8,080,000 m3 over 10 years at 808,000 m3/yr. | **applied** | tsa04_tactical/summary.json |
| Native TSR harvest ages and utilization | Use the compiled-btc TSR curves and native treatment ages; no prior-TSA age override. | **applied** | compiled-btc/treatments.parquet |
| Multi-mill route | 10,000 blocks, 696 component bridges (125.6 km), 3,882.8 km spurs, 3 mills. | **applied** | scenarios/industrial/tsa04_tactical/route_summary.json |

## AAC partitions

| Item | Value |
|---|---:|
| Current AAC | **808,000 m³/yr** |
| 2009 TSA AAC | 898,210 m³/yr |
| Marginal-stand partition | 33,000 m³/yr |
| Sawlog remainder | 775,000 m³/yr |


The current 808,000 m3/yr AAC is modelled in aggregate. The 33,000 m3/yr marginal-stand partition is documented but not enforced.

## Deferred spatial layers

| Constraint | TSA 05 rule / value | Status | Consequence |
|---|---|---|---|
| Marginal-stand (PFT) partition | The current AAC maintains a 33,000 m3/yr partition from marginal stands; PFT stands are a priority for harvest opportunity. | **deferred** | The tactical plan meets the aggregate AAC but does not enforce the 33,000 m3/yr marginal-stand partition. |
| Visual quality objectives | Table 33: Preservation 0; Retention 1.1/3.0/5.0%; Partial retention 5.1/10/15%; Modification 15.1/20/25.1% by VAC. | **deferred** | No per-VSU visual cap is applied. |
| Old seral and seral-stage distribution | Table 31 old-seral retention for all LUs except sawlog; Table 32 seral targets for sawlog. | **deferred** | No seral constraint is applied. |
| Patch size distribution | Maximum 33% of THLB below 3 m by landscape unit and NDT, outside habitat/SMZ/VQO areas. | **deferred** | No patch-size/adjacency cap is applied. |
| Sensitive watersheds / critical grizzly habitat | sawlog sensitive watersheds maximum 5% age <27 years; critical grizzly habitat minimum 30% >250 years and maximum 25% <3 m. | **deferred** | No watershed or grizzly constraint is applied. |
| Riparian, WTR and OGMA verification | Riparian, wildlife tree patch and OGMA reductions are part of the THLB netdown. | **deferred** | The official THLB is used as-is; the netdown is not re-verified spatially. |

### Data availability

| Layer | Status |
|---|---|
| TSA 05 data package | present (04tsdp13.pdf and extracted text) |
| TSA 05 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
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

| Constraint | TSA 05 rule / value | Status | Consequence |
|---|---|---|---|
| Non-recoverable losses (NRL) | Table 25: 32,745 m3/yr average annual unsalvaged loss. | **deferred** | The 10-year harvest partition does not model growing stock, so NRL is not deducted. |
| Dead potential volume | Dead potential is not in the VDYP yield tables and is reported separately for the AAC decision. | **deferred** | No dead-potential recovery target or grade adjustment is applied. |
| Deciduous-leading stands | Deciduous-leading stands are excluded from the THLB. | **deferred** | The tactical plan uses one sawlog product and does not separate deciduous volume. |

## Not modelled

| Constraint | TSA 05 rule / value | Status | Consequence |
|---|---|---|---|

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

The official reconstructed THLB is **351,765 ha**;
AFLB is **782,344 ha**.

## Live/dead

**no_dead_partition** — The 2013 DPKG has no live/dead AAC partition; dead potential is separate.

## Conclusion

The TSA 05 land-base netdowns are embedded in the official THLB. Applied constraints are the AAC, the three-mill set, native TSR ages, the multi-mill route, and the 10-year FHOPS tactical plan. The marginal-stand partition, VQO, seral, patch size, watersheds/grizzly, riparian/WTR/OGMA are deferred because the local payloads or stand-quality attribute are missing. NRL, dead potential and deciduous are deferred aspatial constraints.
