# TSA 23 — Phase C: per-polygon constrained ten-year plan

## Scope

Phase C turns the Phase B first-period allocation into a ten-year WS4/FHOPS
tactical–operational plan. This version adds the two missing spatial pieces:

1. rebuild the Phase B block-management fractions using the source
   `BLOCK → FEATURE_ID` mapping;
2. select the ten-year block set under per-scenic-polygon and per-lakeshore
   disturbance caps, then rerun FHOPS.

## Block-management rebuild

The original Phase B table joined the overlay `FEATURE_ID` directly to the
compiled `block_id`. The source model separates `BLOCK` and `FEATURE_ID`:
compiled blocks are source `BLOCK`s, and the correct overlay geometry is the
source `FEATURE_ID` (for example, block 1444 maps to feature 2189, not 1444).

The corrected table is `constraints/block_management_all.csv`, built from the
patchworks `fragments.shp` feature geometry (148,751 features), keyed by source
`BLOCK → FEATURE_ID → shapefile BLOCK`:

| Item | Value |
|---|---:|
| Compiled blocks | **136,401** |
| Unique feature geometries | 105,803 |
| Blocks with geometry | **136,401** |
| Productive area | 720,984 ha |
| Mean WTR target | 8.36% |
| VQO R / PR / M | 12,444 / 37,809 / 25,338 ha |
| Lakeshore B / C / D | 8,814 / 8,310 / 16,627 ha |
| Grassland | 7,634 ha |

The earlier 124,064/12,337 split was an artifact of using the 136,401-feature
VRI overlay checkpoint instead of the full fragment shapefile. The old
`block_management.csv` and the 124k-only table are superseded.

## Per-polygon constrained WS4 schedule

Eligible pool: **74,929** blocks with age ≥60 and volume >0
(332,571 ha, 81.4M m³). A greedy selection adds blocks in descending
volume-per-scenic-cost order while keeping every scenic and lakeshore polygon
under its 10-year cumulative cap.

| Metric | Value |
|---|---:|
| Selected blocks | **364** |
| Selected volume | **6,181,806 m³** |
| Selected area | 18,236 ha |
| Polygons used | 43 (27 scenic, 16 lakeshore) |
| Over full-area caps | **0** |
| Over THLB-scaled caps | **0** |
| Maximum full-area cap use | 28.8% |
| Maximum THLB cap use | 54.7% |

The selected volume is 0.16% above the Phase B period-1 volume of 6,172,173 m³,
a deliberate small overshoot from block granularity.

Annual allocation:

| Year | Blocks | Volume (m³) |
|---:|---:|---:|
| 1 | 35 | 619,726 |
| 2 | 36 | 620,934 |
| 3 | 36 | 619,722 |
| 4 | 36 | 611,427 |
| 5 | 36 | 611,425 |
| 6 | 37 | 619,703 |
| 7 | 37 | 619,737 |
| 8 | 37 | 619,704 |
| 9 | 37 | 619,710 |
| 10 | 37 | 619,718 |
| **Total** | **364** | **6,181,806** |

## FHOPS tactical-operational plan (primary)

The requested tactical–operational mode is the aggregate TOPM-inspired MILP:

```bash
fhops plan tactical-operational scenario.yaml \
  --harvest-mode whole_block --demand-basis target
```

It selects block/period harvest areas, product flows to the two sawmills and
the pulp facility, and fleet capacity. It does **not** assign machines by day.

| KPI | Value |
|---|---:|
| Termination | **optimal** |
| Objective | **138,698,622 CAD** (min discounted delivered cost) |
| Blocks / area | **364 / 18,235.99 ha** |
| Volume | **6,181,805.98 m³** |
| Sawlog | **4,327,264.18 m³** (2,163,632.09 to each sawmill) |
| Pulp | **1,854,541.79 m³** |
| Periods | 10 annual |
| Model size | 2,608 variables, 4,134 constraints |
| Solve time | 0.23 s |

The model selects exactly the 364-block per-polygon plan and meets the annual
mill demands in every period.

Evidence: `fhops_tactical/scenario.yaml`,
`fhops_tactical/out/result.json`, `harvest.csv`, `production.csv`,
`flows.csv`, `fhops_tactical/summary.json`.

## Daily operational feasibility check (secondary)

The earlier `solve-heur` run is the daily scheduling layer, not the
tactical–operational plan. It is retained as a machine/day capacity and
sequencing check:

| KPI | Value |
|---|---:|
| Total production | **6,181,805.97 m³** |
| Completed blocks | **364 / 364** |
| Remaining work | **0 m³** |
| Makespan | **3,458 days (9.47 years)** |
| Sequencing violations | **0** |
| Scheduled utilisation | 1.00 |

Evidence: `fhops/evaluate.txt`, `fhops/summary.json`.

## Conclusion

Phase C is complete at per-polygon constrained resolution:

- **364 blocks**, **6,181,806 m³** over ten years at 611,000–621,000 m³/yr;
- **0** scenic and **0** lakeshore polygon cap exceedances, against both the
  full-area and THLB-scaled caps;
- the tactical–operational MILP is **optimal**: 6,181,806 m³, 138.7M CAD
  delivered cost, 4,327,264 m³ sawlog to the two sawmills and 1,854,542 m³
  pulp;
- the daily operational check completes **364/364** blocks in **3,458 days
  (9.47 years)** with **0** sequencing violations;
- the Phase B block-management fractions are rebuilt with the source
  `BLOCK → FEATURE_ID` mapping.

The earlier 302-block pilot (29 scenic and 17 lakeshore exceedances) is
superseded by this plan.

## Verification

- `ws4_tenyear_schedule.csv` — 364-block annual schedule.
- `per_polygon_caps.csv` — polygon-level harvest vs caps.
- `per_polygon_verification.json` — 0 over full-area caps, 0 over THLB caps.
- `annual_summary.json` — annual volumes and landings.
- `fhops/evaluate.txt`, `fhops/summary.json` — FHOPS operational KPIs.
- `constraints/block_management_all.csv` — corrected all-block fractions.
- `constraints/block_management_all_summary.json` — geometry/WTR audit.

The original 302-block Phase C pilot had 29 scenic and 17 lakeshore
exceedances. The 364-block per-polygon constrained plan has **zero** full-area
and **zero** THLB-scaled exceedances.

## The 12,337 blocks: corrected explanation

All compiled blocks have geometry. The 136,401-feature overlay checkpoint is a
**VRI natural-forest subset**, not the full fragment geometry. The patchworks
`fragments.shp` has 148,751 feature geometries, and all 136,401 compiled blocks
map to one of them through source `FEATURE_ID`.

The 12,337 blocks whose source `FEATURE_ID` is >136,401 are mostly:
- young planted/openings (`F_AGE` 5–20, `ORIGIN=planted`, `SILV_STATE=cc_pl`);
- the `UNMAPPED_RESIDUAL` bucket.

They are below the minimum harvest age of 60 and therefore were never
first-period harvest candidates. Their geometry is present; they are not
missing VRI polygons and they are not a block/fragment failure. The first-period
eligible pool remains 74,929 blocks, and the 364-block per-polygon plan is
unchanged.

