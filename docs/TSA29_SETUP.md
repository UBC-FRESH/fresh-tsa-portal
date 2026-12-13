# TSA 29 (Williams Lake) — analogous setup

## Objective

Apply the TSA 23 approach to TSA 29: AAC/live/dead partitions, two mills,
WTR and VQO/LMZ constraints, WS4 scenarios, and FHOPS tactical–operational
planning. This note records the setup and the first results; it is not a TSA 29
AAC determination.

## TSA 29 assumptions

| Item | Value |
|---|---:|
| AAC | 2,937,509 m³/yr |
| Live partition | 1,500,000 m³/yr |
| Dead salvage remainder | 1,437,509 m³/yr |
| Non-pine expectation | 880,000 m³/yr maximum |
| AFLB | 3,098,168 ha |
| THLB | 1,660,053 ha |
| TSR base-case first period | 2,699 blocks / 34,006,461 m³ live |
| Live partition per 10-year period | 15,000,000 m³ |

Two mills used for the screening:

- `BC-SAW-131` — West Fraser Mills, Williams Lake;
- `BC-SAW-1009` — Tolko Industries, Williams Lake.

## Data

- TSR data package: `data/tsr_reference/tsa-29/29ts_dpkg_2024.txt`.
- Patchworks full build:
  `full-builds/tsa-29/output/patchworks_btc/forestmodel.xml` and
  `fragments/fragments_faib_thlb.parquet` / `fragments.shp`.
- Compiled WS4 matrix:
  `tsa-instances-consistent/tsa-29/ws4/build/compiled-tsr` (672,635 blocks).
- Base-case schedule:
  `tsa-instances-consistent/tsa-29/ws4/runs/base_case_tsr/schedule.csv`.
- Route bundle:
  `scenarios/industrial/tsa-29/road_network` and `facilities.csv`.

## What was built

1. **First-period live dataset**
   `tsa-instances-consistent/tsa-29/ws4/build/compiled-two-mill-live`:
   2,699 first-period blocks from the TSR base case. Dataset validation: 0
   problems.

2. **Two-mill route scenario**
   `scenarios/industrial/tsa29_two_mill_route`:
   - 2,699 block linkages;
   - 619,252 segments, 388,529 vertices;
   - 2,011 component bridges (489.0 km total, max 3.35 km);
   - 2,003.5 km of access spurs;
   - destinations filtered to `BC-SAW-131` and `BC-SAW-1009`.

3. **Partition targets**
   - total live maximum 1,500,000 m³;
   - each mill 700,000–800,000 m³ live;
   - route build max 100M CAD, maintain max 20M CAD;
   - economic net minimum 0.

## Results

### Base-case partition check

The TSR base-case first period harvests **34,006,461 m³ live**:

- **2.27×** the 15,000,000 m³ live partition for a 10-year period;
- **1.16×** the 29,375,090 m³ AAC for the period.

The base case is therefore **not live-partition compliant**. This is the same
kind of finding as TSA 23: the TSR base case is a volume-paced benchmark, not
the AAC partition scenario.

### Two-mill optimization attempt

The first optimization attempt did not converge to the partition:

| KPI | Result |
|---|---:|
| Live harvest | 33,387,418 m³ |
| `BC-SAW-131` | 32,623,302 m³ |
| `BC-SAW-1009` | 764,116 m³ |
| Route maintenance | 32,939,386 CAD |
| Economic net | −135,980,595 CAD |
| Status | time limit; target not met |

This is not evidence that the partition is infeasible. The optimizer stayed
near the 34M live base-case seed; it did not have a partition-sized initial
schedule or a live/dead matrix.

## Diagnosis

1. **No dead product.** `compiled-tsr` has only live volume. The AAC’s
   1,437,509 m³/yr dead salvage partition cannot be modeled. A TSA 29
   live/dead matrix is required first.
2. **Initial schedule.** The 34M base-case seed was the main reason the first
   live-partition attempt stayed high. With the 1.5M live seed, the WS4 live
   partition converges to 1.496M live (near-feasible).
3. **Route graph fragmentation.** 2,011 bridges and 489 km of bridges are a
   data-quality flag. The TSA 29 route graph may not be a complete TSA-wide
   network; verify the graph before tuning weights.
4. **Block universes differ.** TSA 29 has 672,635 `compiled-tsr` fragments,
   527,992 official model-universe blocks, 508,849 shapefile features, and
   329,403 VRI checkpoint features. Resolve the `BLOCK → FEATURE_ID → VRI`
   mapping before per-polygon VQO/LMZ constraints.

## Next steps for TSA 29

1. Build the TSA 29 live/dead matrix from the VRI dead volume on the correct
   block/feature key.
2. Build a 1.5M live seed schedule and a 1.5M live + 1.44M dead target
   scenario.
3. Verify the TSA 29 road graph against the full block set; rebuild spurs and
   bridges if the graph is incomplete.
4. Add TSA 29 VQO/lakeshore/WTR/grass constraints using the same
   block/fragment geometry method as TSA 23.
5. Run the WS4 partition scenarios and the FHOPS tactical-operational MILP.

## Evidence

- `runtime/industrial/tsa29_setup/verification.json`
- `runtime/industrial/tsa29_setup/base_case_period1_account_values.csv`
- `runtime/industrial/tsa29_setup/route_build_summary.json`
- `runtime/industrial/tsa29_setup/optimizer_attempt_account_values.csv`
- `scenarios/industrial/tsa29_two_mill_live/assumptions.json`
- `scenarios/industrial/tsa29_two_mill_route/summary.json`

## Update: live/dead matrix, 1.5M seed, FHOPS tactical pilot

### Live/dead matrix

`tsa-instances-consistent/tsa-29/ws4/build/compiled-tsr-live-dead`:

- 672,635 blocks, 893 tracks, 758 treatments;
- 11 dead classes;
- dead volume **5,756,917 m³** on the matched managed natural baseline;
- VRI total dead volume **29,720,866 m³** across 329,403 features;
- only **78,587** of 672,635 fragments match a VRI feature by `FEATURE_ID`.

The 5.76M m³ is a lower bound. Most of the VRI dead volume is not mapped to
the compiled-tsr block universe, so the 1.44M m³/yr dead partition
(14.37M m³ per 10-year period) cannot be modeled from this matrix.

### 1.5M live seed

`scenarios/industrial/tsa29_two_mill_live/seed_1p5m_live_detail.csv`:

- 17 blocks;
- **1,566,160 m³ live**;
- 22,753 m³ dead.

The seed is a one-year live-partition slice, not a ten-year plan.

### FHOPS tactical live pilot

`tsa-instances-consistent/tsa-29/ws4/build/tsa29_tactical_live`:

| KPI | Value |
|---|---:|
| Planning level | tactical_operational |
| Termination | **optimal** |
| Blocks | 17 |
| Live | **1,500,000 m³** |
| Dead | 22,752 m³ |
| Harvested area | 4,289.5 ha |
| Objective | 39,637,056 CAD |
| Solve time | 0.034 s |

The two-mill live partition (750,000 m³ to each of `mill_131` and
`mill_1009`) is feasible at the tactical level. The dead demand is limited to
the 22,752 m³ actually present in the seed.

### WS4 live partition with the 1.5M seed

Using the 1.5M live seed and the two-mill route, the WS4 optimizer converged to
a near-feasible live partition:

| KPI | Value |
|---|---:|
| Blocks | 19 |
| Live harvest | **1,496,254 m³** |
| `BC-SAW-131` | 694,203 m³ |
| `BC-SAW-1009` | 802,051 m³ |
| Route build | 2.47M CAD |
| Route maintain | 2.15M CAD |
| Economic net | −11.37M CAD |

The misses are block-granularity effects (total 0.25% below 1.5M; mill 131
0.83% below 700k; mill 1009 0.26% above 800k). This supersedes the earlier
34M-seed attempt. The dead partition is still not included.

### Dead partition blocker

The 14.37M m³ dead target cannot be met with the compiled-tsr matrix:

- available dead: 5.76M m³;
- target dead: 14.37M m³ per 10-year period;
- VRI total: 29.72M m³, but only 5.76M is mapped to compiled-tsr.

This is a **block/feature mapping blocker**, not a harvest-feasibility result.
The official model universe has a better but still incomplete match; the
complete VRI dead-volume mapping must be rebuilt before the AAC partition can
be modeled.

### Road graph

The two-mill route build has 2,011 component bridges and 489 km of bridges.
That is a data-quality flag; the TSA 29 road graph should be verified against
the full TSA network before route optimization.

### Updated status

| Component | Status |
|---|---|
| TSA 29 first-period dataset | works (2,699 blocks, validation 0) |
| Live/dead matrix | built, dead mapping incomplete |
| 1.5M live seed | built |
| FHOPS tactical live pilot | **optimal** |
| Two-mill WS4 live partition | **near-feasible** with 1.5M seed (1.496M live; 19 blocks) |
| Dead partition | **blocked by VRI mapping** |
| Road graph | fragmented; verify/rebuild |

## Update: full live+dead partition tactical plan

The FHOPS tactical–operational model was run on the managed dead blocks plus
the official live seed:

| KPI | Value |
|---|---:|
| Planning units | 3,256 |
| Live production | **1,500,000 m³** |
| Dead production | **1,437,509 m³** |
| Objective | **79,250,252 CAD** |
| Termination | **optimal** |
| Solve time | 2.67 s |
| Facilities | `mill_131` / `mill_1009` |

Each mill receives 750,000 m³ live and 718,754.5 m³ dead. This is the full
annual AAC partition, met exactly by the tactical model.

### Managed dead caveat

The managed dead blocks (tracks with `IFM(managed)` and a CC treatment) contain
**6.97M m³** of dead volume across 3,247 blocks. The remaining **6.24M m³** of
dead volume is on unmanaged/no-CC tracks and cannot contribute to the AAC.

The **one-year** dead partition (1.4375M m³) is feasible. The **10-year**
partition (14.375M m³) is not covered by the current managed standing dead
volume; it needs the TSR dead-volume projection/shelf-life model.

### Updated status

| Component | Status |
|---|---|
| TSA 29 first-period dataset | works |
| Live/dead matrix | built |
| 1.5M live seed | built |
| FHOPS tactical live pilot | optimal |
| FHOPS tactical full live+dead partition | **optimal, exact 1.5M live + 1.4375M dead** |
| WS4 live partition | near-feasible |
| WS4 net-revenue dead partition | not met; dead salvage is uneconomic/target weights |
| 10-year dead partition | constrained by 6.97M managed standing dead |
| Road graph | fragmented; needs rebuild |

## Update: 10-year dead shelf-life model and plan

The TSA 29 Data Package (September 2024, Table 38) gives the dead-volume
shelf-life factors for MPB-impacted stands:

| BEC zone | Merchantable at 15 years post-MPB (2020) | Merchantable at 25 years post-MPB (2030) |
|---|---:|---:|
| SBPS, SBS, MS, IDF | 50% | 0% |
| ICH, ESSF | 25% | 0% |

The reduced volume is available only during the first 10 years of the
projection. By 2030 no merchantable MPB-killed volume remains.

### Shelf-life result

Applying the Table 38 factors to the official spatial dead mapping, scaled to
the THLB portion of each block:

| Item | Value |
|---|---:|
| VRI dead volume (official universe) | **25.80M m³** |
| Dead volume on THLB | **13.12M m³** |
| Shelf-adjusted dead on THLB | **6.20M m³** |
| Shelf-adjusted fraction of VRI dead | **24.0%** |
| 10-year dead target (1.4375M × 10) | **14.375M m³** |
| Target met by shelf-adjusted supply | **43.1%** |
| Shortfall | **8.18M m³** |

By BEC zone, the shelf-adjusted THLB dead is concentrated in SBPS (2.91M m³),
MS (1.59M m³), IDF (0.79M m³), SBS (0.59M m³), ESSF (0.26M m³), and ICH
(0.08M m³).

### Live co-production limit

Dead-rich blocks also carry merchantable live volume. Harvesting dead without
exceeding the 1.5M m³/yr live partition therefore limits how much dead can be
recovered. Sorting blocks by shelf-adjusted dead per unit of THLB live and
accumulating to the 15M m³ 10-year live cap gives:

| Item | Value |
|---|---:|
| Maximum shelf-adjusted dead within the live cap | **2.979M m³** |
| Annual rate over 10 years | **297,900 m³/yr** |
| Fraction of the 14.375M m³ target | **20.7%** |
| Blocks in the live-constrained pool | 19,113 |
| Live co-produced by that pool | 15.00M m³ |

The one-year 1.4375M m³ partition is a **high-ratio salvage pulse**: it
selects the best dead/live blocks and is not a sustainable 10-year rate.

### 10-year FHOPS tactical plan

The 10-year tactical-operational MILP uses the live-constrained shelf-life
pool (19,106 units, 20,006 options, 60,652 transport arcs):

| KPI | Value |
|---|---:|
| Live production | **15,000,000 m³** (1.5M/yr) |
| Dead production | **2,975,000 m³** (297,500/yr) |
| `mill_131` | 750,000 live + 148,750 dead per year |
| `mill_1009` | 750,000 live + 148,750 dead per year |
| Objective | **399,244,216 CAD** |
| Termination | **optimal** |
| Solve time | 20.7 s |
| Build time | 500.5 s |
| Active blocks | 19,104 |
| Harvested area | 80,801 ha |
| Mean / median block | 4.04 ha / 0.75 ha |

This meets the live partition exactly and recovers **99.9%** of the
live-constrained shelf-life maximum. It is **20.7%** of the stated 10-year
dead target. The plan is a feasibility screen, not a spatial harvest schedule.

### Road graph decision

The partition route build has **2,011 component bridges / 468.8 km** and
**5,666 km** of access spurs. The source TSA 29 road network has 39 bridges and
1,584 spurs; the component bridges are straight-line connectors added to make
every candidate block reach a mill. They are costed as potential road at
5,000 CAD/km, not surveyed bridges.

Decision: **accept with caveat** for tactical screening. Rebuild the road graph
with proper noding/snapping before operational use. The route costs are
indicative; they do not change the live/dead partition conclusions.

### Final status

| Component | Status |
|---|---|
| TSA 29 first-period dataset | works |
| Live/dead matrix | built |
| 1.5M live seed | built |
| FHOPS tactical live pilot | optimal |
| FHOPS one-year live+dead partition | **optimal, exact 1.5M live + 1.4375M dead (pulse)** |
| FHOPS 10-year live+dead partition | **optimal, 1.5M live + 297,500 dead per year** |
| Dead shelf-life model | **built from DPKG Table 38** |
| 10-year dead target | **not supported; 20.7% recoverable under live cap** |
| Non-pine 880,000 m³/yr maximum | **met post hoc**: 633,649 m³/yr average, 708,880 m³/yr maximum |
| WS4 live partition | near-feasible, 1.496M live |
| WS4 net-revenue dead partition | not met; model does not enforce dead demand |
| WS4 10-year live+dead rerun | **formally skipped**; WS4 dead feature is static and cannot represent the DPKG shelf-life decline; FHOPS is authoritative |
| Constraint stack | **18 embedded / 6 applied / 9 spatial + 2 aspatial deferred / 5 not modelled per DPKG**; see `docs/TSA29_CONSTRAINTS.md` |
| Deferred spatial layers | WTR, VQO, lakeshore B–E, seral, moose, grizzly, grassland, FSW/ECA, Dasiqox; local CCLUP/BCGW payloads are git-annex pointers with missing targets |
| Road graph | accepted with caveat; component bridges are indicative |

## Constraint stack status

The TSA 23 constraint stack has been ported to TSA 29 in
`docs/TSA29_CONSTRAINTS.md` and
`runtime/industrial/tsa29_setup/constraint_register.json`.

| Group | Count | Status |
|---|---:|---|
| THLB netdown layers (OGMA, WHA, riparian, WTR, roads, inoperable, low site, etc.) | 18 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 6 | AAC/live/dead, native TSR ages, two mills, dead shelf life, non-pine check, 10-year FHOPS |
| Deferred spatial layers | 9 | WTR, VQO, lakeshore B–E, seral, moose, grizzly, grassland, FSW, Dasiqox |
| Deferred aspatial constraints | 2 | NRL 115,372 m³/yr, species/grade split |
| Not modelled per DPKG | 5 | adjacency/cutblock size, connectivity, species composition, old-seral, old-growth deferral |

The deferred layers are not applied because the local CCLUP/BCGW payloads are
git-annex pointers whose target objects are missing:

```text
VQO ZIP                 annex_pointer_target_missing
Grassland ZIP           annex_pointer_target_missing
Moose ZIP               annex_pointer_target_missing
RMP_PLAN_LEGAL GPKG     annex_pointer_target_missing
Visual landscape GPKG   annex_pointer_target_missing
WCP ungulate GPKG       annex_pointer_target_missing
OGMA legal GPKG         annex_pointer_target_missing
```

Fetching them is a manual DataLad/BCGW step. Until then, the 10-year plan is a
**volume/partition feasibility screen**, not a spatial plan that satisfies the
deferred constraints.

### 10-year WS4 partition decision

The 10-year WS4 live+dead partition was **formally skipped**. WS4 represents
dead volume as a static `feature.DeadVolume`; its dead product curve has no
calendar-time shelf-life dimension. A 10-year WS4 run would allow dead harvest
in years 6–10, violating DPKG Table 38 (zero merchantable dead by 2030). The
FHOPS tactical model applies per-period live/dead demand and the
shelf-life-adjusted pool, so it is the authoritative 10-year result.

The one-year WS4 live partition remains near-feasible (1.496M live, 19 blocks)
and is retained as a screening result.

## Ending inventory: stock NDY over the final five periods

The legacy 90% final managed-stock floor is retired for TSA 29. The ending
inventory is expressed as a **non-declining-yield (NDY) flow target on
`feature.Yield.managed.Total` over periods 16-20** (the final five periods),
which is the same form the WS4 reference uses for growing stock and which
mitigates deterministic end-of-horizon drawdown without an arbitrary floor.

- Targets: `ws4/targets/base_case_ndy_stock.yaml`
- Run: `ws4/runs/base_case_ndy_stock` (state-sa, 268,152 iterations, seeded from
  the published base-case schedule)
- Objective 1.0076, exact-match verified
- `flow.ndy` rows: 5 / 5 met
- Managed stock p16..p20 changes: +248 / +428 / +946 / +70 / +2 m3
- Initial managed stock 170,471,940 m3, final 187,133,449 m3 (final / initial 1.0977)
- Harvest p16..p20: 24.0M / 26.1M / 27.7M / 27.8M / 27.5M m3 per period

The stock-NDY constraint holds the closing level below the published
29.9M m3/period profile, as expected for a stock (not harvest) non-decline
constraint.
