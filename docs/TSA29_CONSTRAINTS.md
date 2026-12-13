# TSA 29 constraint register

Source: Williams Lake TSA Timber Supply Review Data Package, September 2024.

This register ports the TSA 23 constraint stack to TSA 29. It separates what
is already embedded in the official THLB, what is applied in the TSA 29 build,
what is deferred because the local spatial payload is not fetched, and what
the data package explicitly says does not need modelling.

**Principle:** Do not reapply constraints already embedded in the official THLB. The Table 3 netdowns are sequential and are already reflected in the 1,660,053 ha long-term THLB.

## Applied

| Constraint | TSA 29 rule / value | Status | Evidence |
|---|---|---|---|
| AAC and live/dead partition | AAC 2,937,509 m3/yr; live 1,500,000 m3/yr; dead 1,437,509 m3/yr. Applied: live 1.5M/yr met; dead 1.4375M met in the one-year pulse, 297,500/yr in the sustainable 10-year plan. | **applied_with_dead_limit** | runtime/industrial/tsa29_setup/verification.json |
| Native TSR minimum harvest ages | Keep TSA 29 native TSR treatment ages; no TSA 23 CC min-age 60 override | **applied** | compiled-official-partition treatments |
| Dead-volume shelf life | DPKG Table 38: SBPS/SBS/MS/IDF 50%, ICH/ESSF 25%, zero by 2030 | **applied** | runtime/industrial/tsa29_setup/dead_shelflife.json |
| Two-mill partition | BC-SAW-131 / BC-SAW-1009; 750,000 live + 148,750 dead per mill per year in the 10-year plan | **applied** | tsa29_tactical_10yr/out/production.csv |
| Non-pine partition | 880,000 m3/yr maximum. Post-hoc species check of the 10-year plan: non-pine 633,649 m3/yr average, 708,880 m3/yr maximum, below the cap in all 10 years. | **verified_post_hoc** | runtime/industrial/tsa29_setup/non_pine_check.json |
| THLB netdown | AFLB 3,098,168 ha; THLB 1,682,843 ha; long-term THLB 1,660,053 ha | **embedded** | TSA 29 DPKG Table 3; do not reapply the embedded layers |

## Deferred spatial layers

| Constraint | TSA 29 rule / value | Status | Consequence |
|---|---|---|---|
| Wildlife tree retention (WTR) within harvest area | Schedule 1 by landscape unit and BEC; typically 6-10%, range 4-17%; 80% of the target reserved inside the harvested area; retained for the full rotation. | **deferred** | The 10-year plan does not apply the within-block retention haircut. Volume and area are therefore upper bounds before WTR retention. |
| Scenic areas / visual quality objectives | Table 35 midpoints: Preservation 0.5%, Retention 3.0%, Partial Retention 10.0%, Modification 20.0% denudation below green-up. | **deferred** | No per-polygon VQO cap is applied to the 10-year plan. |
| Lakeshore management zones | Class A no harvest (embedded in THLB); B 10% clearcut / 20% partial; C 20% / 40%; D 30% / 60%; E 50% / 100% per 20 years (Table 36). | **deferred** | Only Class A is reflected, through the THLB. B-E disturbance limits are not applied. |
| Mature + old seral targets | Table 32 M+O targets by NDT/BEC and BEO; reserve M+O deficits from harvest and recruit mid-seral stands. Old-seral targets are met through spatial OGMAs. | **deferred** | No LU/BEC seral-deficit reservation is applied. Old-seral targets are already met through OGMA and are not remodelled, per DPKG. |
| Moose habitat (thermal/security cover) | SBPS/IDF/MS: >=30% thermal, >=60% security; SBS: >=33% / >=66%; ICH/ESSF: >=60% / >=80%; HVMW plus 200 m management zone; MMU 100 m. | **deferred** | No moose cover constraint is applied to the 10-year plan. |
| Grizzly bear security cover / berry production | CCLUP grizzly capability; retain security cover and berry production in capable units. No numeric cap in the DPKG. | **deferred** | No grizzly constraint is applied. |
| Grassland benchmark restoration | 25,365 ha; retain large conifers and broadleaf; no reforestation after harvest; exclude from THLB/AFLB after first harvest. | **deferred** | Only 3 BG-zone blocks (8.8 ha THLB) were selected in the 10-year plan; a spatial grassland exclusion would not materially change the partition. |
| Fisheries sensitive watersheds (ECA) | Table 37 maximum ECA limits by basin/sub-basin, mostly 20-40%. | **deferred** | No ECA constraint is applied. |
| Dasiqox harvest rate | No more than 5% of the plan area harvested every 10 years. | **deferred** | No Dasiqox rate constraint is applied. |

### Why deferred

The local copies of the CCLUP/BCGW layers are git-annex pointers whose target
objects are not present:

| Layer | Local status |
|---|---|
| VQO ZIP | `annex_pointer_target_missing` |
| Grassland ZIP | `annex_pointer_target_missing` |
| Moose ZIP | `annex_pointer_target_missing` |
| RMP_PLAN_LEGAL GPKG | `annex_pointer_target_missing` |
| Visual landscape GPKG | `annex_pointer_target_missing` |
| WCP ungulate GPKG | `annex_pointer_target_missing` |
| OGMA legal GPKG | `annex_pointer_target_missing` |

Fetching the payloads is a manual DataLad/BCGW step. Until then, the spatial
constraints are documented but not applied. This is a **deferral**, not a claim
that the 10-year plan satisfies them.

## Deferred aspatial constraints

| Constraint | TSA 29 rule / value | Status | Consequence |
|---|---|---|---|
| Non-recoverable losses (NRL) | Average annual NRL 115,372 m3/yr deducted from growing stock each year in the TSR base case (DPKG Table 39). | **deferred** | The 10-year harvest partition does not model growing stock, so NRL is not deducted. Include it in a full NDY/strategic run. |
| Species / grade product split | The official WS4 matrix carries species products (PLI, SX, FD, etc.); the TSA 29 live partition does not state a grade split. | **deferred** | The FHOPS scenario aggregates all live volume into one sawlog product. Sawlog/pulp and species-grade feasibility is not tested. |

## Not modelled per the data package

| Constraint | TSA 29 rule / value | Status |
|---|---|---|
| Adjacency and cutblock size | FPPR 60 ha net area and green-up adjacency are replaced by landscape-level biodiversity and patch assessment in current FSPs; no modelling consideration required. | **not modelled per DPKG** |
| Landscape connectivity and cutblock distribution | CCLUP objectives direct spatial design, not the amount of harvest; no modelling consideration required. | **not modelled per DPKG** |
| Species composition | CCLUP objectives direct spatial design and are accounted for through WTR; no additional modelling consideration required. | **not modelled per DPKG** |
| Old-seral targets | Met through spatial OGMAs; FSP holders exempted under FPPR 12(5); no modelling consideration required. | **not modelled per DPKG** |
| Old growth deferral areas | Provincial deferral is ongoing; no consideration applied in the base case. | **not modelled per DPKG** |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown | Area removed (ha) |
|---|---:|
| Parks, protected areas, area-based tenures | 306,327 |
| Old growth management areas (OGMA) | 210,719 |
| Wildlife habitat areas (WHA) | 154,056 |
| Critical habitat for fish | 11,521 |
| Lakeshore management (Class A no-harvest) | 327 |
| Community areas of special concern (CASC) | 62,460 |
| Proven Aboriginal Rights areas | 68,401 |
| Areas considered inoperable | 33,533 |
| Sites with low growing-timber potential | 321,044 |
| Non-merchantable timber profiles | 49,052 |
| Recreation features | 9,598 |
| Growth and yield permanent sample plots | 3,577 |
| Riparian areas | 54,833 |
| Buffered trails | 8,039 |
| Wildlife tree retention areas (existing mapped) | 94,417 |
| Cultural heritage and archaeological resources | 34,205 |
| Roads and landings | 32,526 |
| Future roads | 22,754 |

The netdowns are sequential (area net of overlaps with prior items), so the
individual areas are not additive. The long-term THLB is **1,660,053 ha**.

## 10-year WS4 partition decision

**Status:** not_run — formally skipped; FHOPS tactical-operational is the authoritative 10-year model.

The WS4 dataset represents dead volume as a static feature (feature.DeadVolume) and the dead product curve has no calendar-time shelf-life dimension. A 10-year WS4 run would allow dead harvest in years 6-10, which violates DPKG Table 38 (zero merchantable dead by 2030). The FHOPS tactical model applies per-period live/dead demand and the shelf-life-adjusted dead pool, so it is the correct 10-year tool.

Evidence: compiled-official-partition/features.parquet: static feature.DeadVolume, compiled-official-partition/products.parquet: dead product curve, no period dimension, tsa29_tactical_10yr/summary.json: FHOPS 10-year optimal plan.

## Conclusion

The constrainable TSA 23 stack is either embedded in the TSA 29 THLB (Table 3 netdowns), applied (AAC/live/dead partition, native TSR ages, two-mill targets, dead shelf life, post-hoc non-pine check, 10-year FHOPS tactical plan), or deferred (9 spatial layers with missing local payloads; NRL and species/grade split). The 10-year WS4 partition is formally skipped because the WS4 dead feature is static.
