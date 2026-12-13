# TSA 31 constraint register — Soo

Source: Soo TSA Data Package, September 2008.

This register ports the TSA 23/29/30 constraint-stack method to TSA 31. It
separates constraints embedded in the official THLB, constraints applied in
the 10-year tactical build, spatial constraints deferred for missing local
payloads, and aspatial constraints not modelled.

**Principle:** The official reconstructed THLB (93,144 ha) already embeds the land-base netdowns. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation. The helicopter partition is a documented volume proxy because the operability code 'H' layer is not local.

## Applied

| Constraint | TSA 31 rule / value | Status | Evidence |
|---|---|---|---|
| AAC and 100% live assumption | AAC 368,276 m3/yr; 100% live. The 2008 DPKG has no live/dead AAC partition. | **applied** | tsa31_tactical/summary.json |
| Mill set (option A local coastal) | BC-SAW-718, BC-PAP-589, BC-PLY-24, BC-SAW-992. | **applied** | scenarios/industrial/tsa31_tactical/facilities.csv |
| Ten-year tactical plan | 368,276 m3/yr for 10 years = 3,682,760 m3; 3,491-block pool; FHOPS optimal. Destination totals exact; annual live 353,157-383,395 m3 (95.9-104.1% of AAC). | **applied** | tsa31_tactical/summary.json |
| Helicopter partition proxy | 17.9% of AAC = 65,900 m3/yr, enforced with a separate sawlog_heli product and HELI_PARTITION facility. Proxy pool: 789 BA/HW/HM-leading blocks, 4.336M m3 (17.91% of the scheduled live volume). | **applied_proxy** | scenarios/industrial/tsa31_tactical/route_summary.json |
| Native TSR harvest ages and utilization | Use the compiled-tsr TSR curves and native treatment ages; no TSA 23/29/30 age override. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 3,491 blocks, 363 component bridges (44.5 km), 1,171.7 km spurs, 4 real mills. | **applied** | scenarios/industrial/tsa31_tactical/route_summary.json |

## Helicopter partition proxy

| Item | Value |
|---|---:|
| DPKG share | 17.9% |
| Current AAC | 368,276 m³/yr |
| Target | 65,900 m³/yr |
| Proxy blocks | 789 |
| Proxy live volume | 4,336,011.7 m³ |
| Proxy share | 17.91% |

Method: 17.9% of the scheduled live volume, selected with seed 42 from BA/HW/HM/B/BL/DR/ACT/EP/MB/PLC/PL/PW-leading blocks. Enforced with a sawlog_heli product and a HELI_PARTITION facility.

The proxy is a volume partition, not a spatial helicopter land base. The
operability code 'H' layer is not local.

## Deferred spatial layers

| Constraint | TSA 31 rule / value | Status | Consequence |
|---|---|---|---|
| Visual quality objectives | Table 18: R 3%, PRL 15%, PRM 10%, PRH 6%, M 20% maximum disturbance; 5 m green-up in visual polygons; VSC/VAC classes. | **deferred** | No per-visual-polygon cap is applied. |
| IRM adjacency and opening size | Table 18: cutblock size distribution, 3 m green-up; maximum opening 40 ha; average blocks 10-15 ha. | **deferred** | No 40 ha opening or 3 m adjacency constraint is applied. |
| Community watersheds | 23 community watersheds; modified harvesting practices permitted; stream buffers assumed fish-bearing. | **deferred** | No community watershed constraint is applied. |
| Spotted owl SRMZ / matrix | SOMP: 67% LTOH suitable habitat in each LTAC; LTOH no-harvest; FMA max 33% harvest; matrix 50-year phase-out. | **deferred** | No LTOH/FMA/matrix constraint is applied. |
| Marbled murrelet WHA | Draft 2008 WHAs; retention management (no harvest). | **deferred** | No marbled murrelet constraint is applied. |
| Ungulate winter range | UWR #U-2-002; mountain goat winter range no harvest; deer/moose retention and rotation zones. | **deferred** | No UWR constraint is applied. |
| Old growth management areas | Approved and draft OGMAs for 12 of 20 landscape units; use in the base case. | **deferred** | The official THLB is used as-is; OGMA is not re-verified spatially. |
| Wildlife tree retention | 1.6% volume retention in non-spotted-owl areas; higher in spotted owl areas; WTPs from FSP yearly. | **deferred** | No within-block WTR haircut is applied. |
| Riparian and ESA spatial verification | Tables 5-6 riparian reserve/management-zone buffer widths; ESA reductions are part of the THLB netdown. | **deferred** | The official THLB is used as-is; the netdown is not re-verified spatially. |
| Helicopter operability verification | Heli-logging operability code 'H' plus additional area identified through previous harvesting. | **deferred** | The 17.9% helicopter partition is a volume proxy, not a spatial helicopter land base. |

### Data availability

| Layer | Status |
|---|---|
| TSA 31 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | present (FAIB TSA 31 THLB overlay) |
| Visual quality classes | missing |
| OGMA | missing |
| Riparian | missing |
| Community watershed | missing |
| Spotted owl | missing |
| Marbled murrelet | missing |
| Ungulate winter range | missing |
| Wildlife tree patches | missing |
| Helicopter operability | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 31 rule / value | Status | Consequence |
|---|---|---|---|
| Non-recoverable losses (NRL) | Table 16: 34,000 m3/yr average annual unsalvaged loss (fire 30,000 + insects 4,000). | **deferred** | The 10-year harvest partition does not model growing stock, so NRL is not deducted. |
| Deciduous volume exclusion | Section 6.1.2: all deciduous species are excluded from stand volume. | **deferred** | The compiled-tsr dataset carries deciduous species curves (ACT, BL, DR); the tactical plan does not separately subtract deciduous volume. |
| Variable retention / volume retention | Coastal variable retention is practiced; the DPKG's WTR estimate is 1.6% of volume outside spotted owl areas. | **deferred** | No variable-retention volume reduction is applied. |
| Pulp / chip grade split | The local mill set includes a paper mill (BC-PAP-589); the DPKG does not give a sawlog/pulp ratio. | **deferred** | The FHOPS scenario uses one sawlog product for the real mills; it does not test sawlog/pulp grade feasibility. |

## Not modelled

| Constraint | TSA 31 rule / value | Status | Consequence |
|---|---|---|---|
| Spotted owl matrix harvest priority | Matrix activity centres follow a 50-year phase-out; outer rings are phased out first. | **not modelled** | No spatial phase-out priority is applied. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Land not administered by the Forest Service for timber supply |
| Non-forest types |
| Environmentally sensitive areas (ESA) |
| Areas considered inoperable |
| Sites with low timber-growing potential |
| Unmerchantable forest types (including deciduous-leading stands) |
| Roads, trails and landings |
| Cultural heritage resources |
| Riparian reserve and management zones (Tables 5-6) |
| Wildlife habitat areas and ungulate winter range (retention zones) |
| Spotted owl long-term habitat (LTOH) no-harvest zone |
| Sites with adequate productivity but low projected volume |
| Old growth management areas (approved and draft) |
| Wildlife tree patches (mapped existing) |

The official reconstructed THLB is **93,144 ha**;
AFLB is **266,517 ha**.

## Live/dead

**100_percent_live** — The 2008 DPKG has no live/dead AAC partition. Deciduous exclusion is deferred.

## Conclusion

The TSA 31 land-base netdowns are embedded in the official THLB. Applied constraints are the AAC/100% live assumption, option A local mills, native TSR ages, the 17.9% helicopter partition proxy, the multi-mill route, and the 10-year FHOPS tactical plan. Visual, IRM, watershed, spotted owl, marbled murrelet, UWR, OGMA, WTR, riparian/ESA and helicopter-operability layers are deferred because the local payloads are missing. NRL, deciduous exclusion, variable retention and the pulp/grade split are deferred aspatial constraints.
