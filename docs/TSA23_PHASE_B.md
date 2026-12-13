# TSA 23 — Phase B: THLB reconciliation and constrained scenarios

## The correction

The first Phase B build applied OGMA, WHA, critical fish habitat, riparian
buffers, Class A lakes, trails, and other layers as new spatial exclusions on top
of the existing THLB. That was double counting.

The THLB we use is the **2012 TSR aggregate netdown**: 839,789 ha AFLB less a
169,417 ha deduction for inoperable, low-site, non-merchantable, WHA,
recreation, roads, OGMA, and other factors. The 2026 TSR Data Package confirms
the individual factors:

| Factor | TSR area / count | THLB treatment | Phase B action |
|---|---:|---|---|
| Parks, protected areas, woodlots | 81,788 ha | LHLB netdown (Table 6) | not re-applied |
| OGMA permanent/rotating/transition | 113,465 ha permanent | LHLB netdown (Table 7) | not re-applied |
| WHA no-harvest | 19,527 ha | LHLB netdown (Table 8) | not re-applied |
| Critical habitat for fish | 3,221 ha | LHLB netdown (Table 9) | not re-applied |
| Class A lakes | 6,070 ha | LHLB netdown (Table 10) | not re-applied |
| LAO buffered trails | 13,561 ha | LHLB/THLB netdown, 85% of 100 m corridor (Table 11) | not re-applied |
| Riparian reserve/RMZ | 49,524 ha gross | THLB netdown (Tables 12–13) | not re-applied |
| Inoperable steep slope + unstable terrain | 35,819 ha | THLB netdown (Table 14) | not re-applied |
| Low sites | 142,519 ha | THLB netdown (Table 16) | not re-applied |
| Broadleaf-leading stands (AT+EP) | 75,216 ha | THLB netdown (Table 17) | not re-applied |
| CASC | no CCLUP features in bbox | no-harvest / likely netdown | flag only |
| Scenic areas/VQO | 795 polygons | disturbance limit (TSR data package Table 24) | block-stratified caps |
| Scenic corridors | 26 polygons | no harvest reduction | no action |
| Lakeshore classes B–E | 1,109 LMZ polygons | disturbance limit (CCLUP LUOR Schedule 2) | block-stratified caps |
| Moose HVMW | 1,147 polygons | cover target (LUOR objective 32) | screening cap |
| Grizzly capability | 88 polygons | cover/berry target (LUOR objectives 33–34) | screening cap |
| Wildlife tree retention | 3–12% by LU/BEC | management retention inside harvest areas | full Schedule 1 per block |
| Old-growth/seral | OGMA + old-seral | OGMA in netdown; seral target is management | non-declining og1/og2 target |
| Mature birch | 40% retention | management retention | applied 40% (0 block overlaps) |
| Grassland benchmark | 2,075 polygons | 100% post-harvest exclusion, single entry (Table 18) | single-entry transition |

The full reconciliation is
`scenarios/industrial/tsa23_two_mill_full/constraints/thlb_netdown_reconciliation.csv`.

## Constrained datasets

Five datasets now exist, each building on the previous one:

| Dataset | Adds |
|---|---|
| `compiled-two-mill-constrained-v2` | WTR 5.6% area reduction, mature birch, seral target |
| `compiled-two-mill-phase-b` | VQO, lakeshore B–E, moose, grizzly, grassland area accounts |
| `compiled-two-mill-phase-b-grass` | single-entry grassland transition to a non-forest track |
| `compiled-two-mill-phase-b-strat` | block-stratified VQO/LMZ accounts (4,739 track-strata) |
| `compiled-two-mill-phase-b-strat-wtr` | full Schedule 1 WTR lookup and area scaling |

`compiled-two-mill-phase-b-strat-wtr` is the current Phase B matrix. Each AU
track is partitioned by its blocks' dominant VQO/LMZ class and fraction bin
(`NONE`, `VQO_R_HIGH`, `LMZ_D_HIGH`, etc.). The management area account for a
track is the area-weighted average of its own blocks, not the AU average. The
schedule builder also updates the class area from the **current track** after
each harvest, so second-entry blocks are charged to the regenerated track they
actually enter.

This is block-stratified resolution, not per-scenic-polygon resolution. It
removes the AU-averaging over-constraint and makes the 1.5M NDY feasible; a
per-polygon rebuild remains a refinement.

The matrix carries the management accounts:

```text
product.Area.managed.vqo_P.CC      preservation
product.Area.managed.vqo_R.CC      retention
product.Area.managed.vqo_PR.CC     partial retention
product.Area.managed.vqo_M.CC      modification
product.Area.managed.lmz_B.CC      lakeshore B
product.Area.managed.lmz_C.CC      lakeshore C
product.Area.managed.lmz_D.CC      lakeshore D
product.Area.managed.lmz_E.CC      lakeshore E
product.Area.managed.moose_frac.CC
product.Area.managed.grizzly_frac.CC
product.Area.managed.grass_frac.CC
```

## Schedule 1 WTR lookup

The earlier lookup matched only 21 landscape units and left 115,012 blocks
(84%) at a blind 7% default. The Schedule 1 table in the CCLUP LUOR is a
two-column layout; parsing both columns gives **805 rows across 156 landscape
units**, including all 23 TSA 23 units.

The completed lookup matches:

| Match | Blocks |
|---|---:|
| Exact LU/BEC/species group | 82,092 |
| Exact LU/BEC `_na` row | 26,433 |
| Landscape-unit mean where the BEC unit is not listed | 27,876 |
| **Total** | **136,401** |
| Of which: genuine 7% target | 15,958 |

The mean WTR target is **8.25%** (range 0–12%), versus 7.23% under the old
lookup. The weighted area scale is **0.9891**, a 1.1% reduction in THLB area.
The 27,876 unit-mean blocks are a documented approximation for BEC units not
listed in Schedule 1, not a blind 7% fallback.

## Corrected VQO and lakeshore caps

The TSR data package Table 24 gives the VQO midpoints **P 0.5%, R 2.5%,
PR 7.5%, M 20%**, with 100% of productive forested area (including non-THLB)
contributing to the denominator. The CCLUP LUOR Schedule 2 gives the clearcut
lakeshore limits **B 10%, C 20%, D 30%, E 50%** every 20 years. Grassland is a
**100% post-harvest exclusion**, not a harvest cap.

The class areas and caps are:

| Class | THLB area (ha) | AFLB area (ha) | Cap THLB (ha) | Cap AFLB (ha) |
|---|---:|---:|---:|---:|
| VQO P | 341.04 | 432.74 | 1.72 | 2.16 |
| VQO R | 25,512.38 | 32,218.58 | 641.50 | 805.46 |
| VQO PR | 51,698.31 | 65,261.14 | 3,898.23 | 4,894.59 |
| VQO M | 32,477.07 | 40,815.94 | 6,501.46 | 8,163.19 |
| Lakeshore B | 26,001.75 | 33,004.53 | 2,628.60 | 3,300.45 |
| Lakeshore C | 23,587.34 | 29,945.58 | 4,769.95 | 5,989.12 |
| Lakeshore D | 50,061.39 | 63,779.95 | 15,239.01 | 19,133.99 |
| Lakeshore E | 6.98 | 8.96 | 3.57 | 4.48 |
| Moose zone | 53,769.87 | 68,668.22 | 21,875.96 | 27,467.29 |
| Grizzly moderate+ | 69,390.18 | 87,450.49 | 34,824.39 | 43,725.24 |
| Grassland benchmark | 43,074.67 | 54,532.47 | 100% post-harvest exclusion | same |

THLB class areas are after the full WTR deduction (661,564 ha total). The AFLB
class areas and the caps are unchanged because the TSR denominator is the
productive forested area, not the WTR-reduced THLB.

The AFLB caps are the primary basis because the TSR explicitly lets non-THLB
productive forest contribute to visual quality. The THLB caps are the
conservative bound. Moose 40% and grizzly 50% remain **screening proxies**: the
LUOR gives qualitative security/thermal cover and berry-production objectives,
not numeric disturbance limits.

## Results

All three scenarios use `compiled-two-mill-phase-b-strat-wtr`, with the
grassland transition active.

### Partition max-net with management targets

| Metric | Value |
|---|---:|
| Blocks harvested | 497 |
| Total harvest | **475,475.25 m³** (49.1% AAC) |
| Live harvest | **445,891.75 m³** (93.3% of 477,707 partition) |
| Dead harvest | **29,583.50 m³** |
| `BC-SAW-697` | 254,403.20 m³ |
| `BC-SAW-810` | 221,072.05 m³ |
| Revenue | 38,038,020.10 CAD |
| Cost | 33,693,102.71 CAD |
| **Net revenue** | **4,344,917.40 CAD** |
| Net per m³ | 9.14 CAD/m³ |

All AFLB caps are met:

```text
VQO P      0.00 ha  (cap 2.16)
VQO R     90.24 ha  (cap 805.46)
VQO PR   493.26 ha  (cap 4,894.59)
VQO M     24.34 ha  (cap 8,163.19)
LMZ B     59.12 ha  (cap 3,300.45)
LMZ C    142.54 ha  (cap 5,989.12)
LMZ D    132.09 ha  (cap 19,133.99)
LMZ E      0.00 ha  (cap 4.48)
Moose    210.99 ha  (cap 27,467.29)
Grizzly  319.85 ha  (cap 43,725.24)
Grass      9.45 ha  post-harvest exclusion
```

The higher Schedule 1 WTR targets reduce the max-net harvest from 487,600 to
475,475 m³ and net revenue from 4,488,381 to 4,344,917 CAD.

### Full-AAC with management targets

| Metric | Value |
|---|---:|
| Total harvest | **927,245.01 m³** (95.8% AAC) |
| Live harvest | 477,705.64 m³ (100.0% partition) |
| Dead harvest | 449,539.37 m³ |
| Mills | 454,436.62 / 472,808.39 m³ |
| Net revenue | **−7,789,708 CAD** |
| Route maintenance | 10,361,707 CAD (3.62% over the 10M cap) |

All AFLB management caps are met: VQO P 0, VQO R 123.50 ha, VQO PR 227.54 ha,
VQO M 531.91 ha, LMZ B 183.90 ha, and the other classes far below their caps.
The full AAC is still not reached because of the full WTR deduction; the result
remains strongly uneconomic.

### NDY 1.5M with block-stratified VQO/LMZ

The 1.5M/yr profile is **volume-feasible and fully compliant**:

| Metric | Value |
|---|---:|
| Horizon | 150 years, 15 periods |
| Profile | 184,120,000 m³ |
| Scheduled | 184,155,514 m³ |
| Final managed stock | **54,870,932 m³** |
| Minimum managed stock | 46,891,311 m³ |
| Grass harvested | 31,600 ha |

Maximum period use against the corrected caps:

```text
VQO P       0.00 ha  (cap 2.16)
VQO R     805.46 ha  (cap 805.46)
VQO PR  4,283.20 ha  (cap 4,894.59)
VQO M   3,041.92 ha  (cap 8,163.19)
LMZ B   2,019.91 ha  (cap 3,300.45)
LMZ C   2,331.91 ha  (cap 5,989.12)
LMZ D   4,399.18 ha  (cap 19,133.99)
```

All other caps (LMZ E, moose, grizzly) are met. The full WTR deduction lowers
the final managed stock from 57.70M to **54.87M m³** but does not make the 1.5M
profile infeasible.

## Comparison to Phase A

| Scenario | Phase A | Phase B (block-stratified, full WTR) |
|---|---:|---:|
| Max-net total harvest | 508,799 m³ | 475,475 m³ |
| Max-net live | 477,299 m³ | 445,892 m³ |
| Max-net dead | 31,500 m³ | 29,583 m³ |
| Max-net net revenue | **4,851,115 CAD** | **4,344,917 CAD** |
| Full-AAC total | 960,035 m³ (99.2%) | 927,245 m³ (95.8%) |
| Full-AAC net | −7,071,532 CAD | −7,789,708 CAD |
| NDY 1.5M final stock | 82.39M m³ | 54.87M m³ (grass exclusion) |

## Formal acceptances

Three residual issues are formally accepted for Phase B; the evidence is in
`constraints/phase_b_acceptances.json`.

1. **WTR unit-mean fallback (27,876 blocks, 20.4%).** All 23 TSA 23 landscape
   units are matched and the blind 7% fallback is removed; only 15,958 blocks
   (11.7%) have a genuine 7% target. The unit-mean rule applies where the
   block's BEC unit is not listed in Schedule 1 and needs a legal BEC-specific
   order to improve further.
2. **Moose/grizzly 40%/50% screening caps.** The LUOR gives qualitative
   security/thermal cover and berry-production objectives, not numeric caps.
   The caps are non-binding: the 1.5M NDY uses 6,236 ha of moose and 8,530 ha
   of grizzly against caps of 27,467 and 43,725 ha.
3. **Full-AAC route maintenance overage.** The full-AAC diagnostic maintains
   10.36M CAD, 3.62% above the 10M cap and within the 5% planning tolerance.
   The recommended max-net plan maintains 0.60M CAD, far below the cap.

## Block-management mapping correction

The Phase B fractions were originally joined by treating the overlay
`FEATURE_ID` as the compiled `block_id`. The source model separates them:
compiled blocks are source `BLOCK`s and the correct overlay geometry is the
source `FEATURE_ID`. The corrected table is `constraints/block_management_all.csv`, built from the
patchworks `fragments.shp` feature geometry (148,751 features), keyed by source
`BLOCK → FEATURE_ID → shapefile BLOCK`:

- **136,401** blocks have geometry;
- **105,803** unique feature geometries;
- mean WTR target **8.36%**;
- VQO R / PR / M **12,444 / 37,809 / 25,338 ha**;
- lakeshore B/C/D **8,814 / 8,310 / 16,627 ha**;
- grassland **7,634 ha**.

The earlier 124,064/12,337 split came from using the 136,401-feature VRI
overlay checkpoint instead of the full fragment shapefile. The 12,337 are mostly
young planted/openings (`F_AGE` 5–20) plus the `UNMAPPED_RESIDUAL` bucket; they
have geometry but are below minimum harvest age 60 and were never first-period
candidates. The old `block_management.csv` and the 124k-only table are
superseded. See `constraints/block_management_all_summary.json`.

## Phase C status

Phase C is documented in `TSA23_PHASE_C.md`. The per-polygon constrained plan
uses **364 blocks** and **6,181,806 m³**, with **0 scenic** and **0 lakeshore**
cap exceedances against both the full-area and THLB-scaled caps. FHOPS
completes **364/364** blocks in **3,458 days (9.47 years)** with **0 sequencing
violations**. Grassland multi-rotation removal is verified (1,929 grass blocks,
31,600 ha, exactly one entry each).

The earlier 302-block pilot (29 scenic and 17 lakeshore exceedances) is
superseded. The block-management fractions now cover **136,401 blocks** using
the patchworks `fragments.shp` geometry; the 12,337 formerly called unmatched
are young planted/openings or the residual bucket, have geometry, and are below
the minimum harvest age 60.

## What remains

1. **Unmatched block geometry.** The 12,337 blocks without an overlay feature
   (197,565 ha) carry zero class fractions and 7% WTR and are excluded from the
   per-polygon plan. They need a different geometry source or a formal
   non-spatial treatment.
2. **Strategic Phase B restatement.** The corrected block-management fractions
   have not been propagated back through the class-level max-net, full-AAC, and
   NDY scenarios; do so if those are to be restated on the corrected mapping.
3. **Phase D.** Operational implementation of the per-polygon constrained
   ten-year plan.

## Files

| Path | Purpose |
|---|---|
| `constraints/thlb_netdown_reconciliation.csv` | factor-by-factor THLB reconciliation |
| `constraints/block_management_all.csv` | corrected all-block fractions from the patchworks fragment geometry (supersedes the 124k table) |
| `constraints/wtr_schedule1_full.csv` | parsed Schedule 1 table (805 rows, 156 units) |
| `constraints/wtr_lookup_summary.json` | WTR match coverage and target distribution |
| `constraints/phase_b_acceptances.json` | formal acceptances for WTR unit-mean, moose/grizzly proxies, route maintenance |
| `constraints/management_class_areas.json` | class areas, percentages, THLB and AFLB caps |
| `constraints/management_caps_tsr_aflb.json` | primary AFLB caps |
| `ws4/build/compiled-two-mill-phase-b-strat-wtr/` | current WTR-adjusted block-stratified matrix |
| `runtime/industrial/tsa23_phase_b_management_max_net/` | max-net with full WTR and block-stratified accounts |
| `runtime/industrial/tsa23_phase_b_management_full_aac/` | full-AAC with full WTR and block-stratified accounts |
| `runtime/industrial/tsa23_phase_b_ndy_1p5m_strat_wtr/` | compliant 1.5M NDY with full WTR and grassland exclusion |
| `runtime/industrial/tsa23_phase_c/` | initial 302-block Phase C pilot and per-polygon screening (superseded) |
| `runtime/industrial/tsa23_phase_c_per_polygon/` | per-polygon constrained 364-block Phase C plan and FHOPS result |

The earlier `compiled-two-mill-phase-b-strat` and its NDY runs are retained for
audit but are superseded by the `-wtr` files above.
