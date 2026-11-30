# TSA 02 TSR land base reconstruction

Boundary TSA reconstruction from the TSR AAC rationale base case, using a raw
2025 VRI stand universe with a calibrated official THLB factor overlay.

## Official benchmarks

- Total TSA area: **659,000 ha**
- Crown forested land base: **406,433 ha**
- Current timber harvesting land base: **272,286 ha**

## 2026 data package correction

The February 2026 Boundary TSA Timber Supply Review Data Package reports in
Table 6:

| Item | Area |
|---|---:|
| Total TSA | 658,991 ha |
| Analysis forest land base (AFLB) | **355,034 ha** |
| Legally harvestable land base (LHLB) | 270,811 ha |
| Timber harvesting land base (THLB) | **204,560 ha** |

These are draft raster-based values. They are **not** the values used by the
current portal TSA 02 instance. The portal instance is still built from the
2014 rationale (406,433 AFLB / 272,286 THLB) and remains quarantined. The
432,677 ha AFLB figure belongs to TSA 07 Golden, not Boundary.

## Reconstructed result

- GLB input: **659,000 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFLB / AFLB: **406,433 ha**
- Reconstructed current THLB: **272,286 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 252,567 ha to the CFLB; 134,147 ha to the current THLB.

The discussion paper Table 1 reports overlapping unique deductions; the recipe
applies the published aggregate differences. The THLB is 5.5 percent smaller
than the 2001 review, mainly from modelling assumptions and old-seral/OGMA
treatment.

## Calibrated official THLB overlay on raw VRI stands

The official FAIB TSA 02 layer (`tsa02_thlb.gdb`, THLB version 54) is **partly
dissolved**:

- Two multipart features carry **249,648 ha (61% of the analysis area)** as
  binary THLB/non-THLB: one 130,742-ha fully-THLB feature with 4,144 parts and
  one 118,905-ha fully-non-THLB feature with 2,653 parts.
- The remaining **13,737 polygons** carry **155,268 ha** of fine THLB pattern.

Using the layer directly as a stand universe would put half the THLB into one
synthetic stand and produce an unrealistic yield curve. Instead, the
**70,073 raw 2025 Crown vegetated VRI polygons** whose centroids fall in the
official footprint are the stand universe, and each stand receives the official
THLB factor of the official polygon containing its centroid.

| Metric | Value |
|---|---:|
| VRI stands | 70,073 |
| Raw VRI area | 413,662.3 ha |
| Area scale | 0.982523667 |
| Final AFLB | 406,433.0 ha |
| Raw overlay THLB | 273,352.9 ha |
| THLB scale | 1.013814606 |
| Final THLB | 272,286.0 ha |
| NTHLB | 134,147.0 ha |
| Distinct THLB factors | 5 |
| Saturated stands | 44,898 (272,283.4 ha) |
| Zero-THLB stands | 25,174 |
| Official NTHLB converted to THLB | 689.242 ha (159 stands) |

The official layer carries **405,916.258 ha AFLB** and **268,317.399 ha THLB**.
The published THLB is 1.48% higher, so the THLB pattern is scaled up by 1.013815;
the uplift saturates 44,898 stands and converts 689.242 ha of official NTHLB
(159 VRI stands) to THLB. This is a **calibrated official-plus-VRI pattern**,
not a pure official overlay.

VRI ages average **102.6 years** and site index **18.6 m**; **536 stands** use
the stratum-median site index. The layer has no project/year metadata beyond
THLB version 54; the published TSR benchmark is retained for the totals.

This corrects the previous bridge AFLB of **513,573.425 ha**; the published TSR
AFLB is **406,433 ha**.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 70,073 VRI stands
- AFLB **406,433.0 ha**
- THLB **272,286.0 ha**
- NTHLB **134,147.0 ha**
- THLB share **66.99%**
- 48 AUs; 67 raw strata matched to 16 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **70,073**
- Fragments: **70,103**
- Managed area: **272,286 ha**
- NTHLB: **134,147 ha**
- Standing volume: **146,398,243.434 m³**
- 100-year harvest: **62,028,184.965 m³**
- Harvest target: **619,746 m³/yr**
- Max sustainable at 70% floor: **1,529,722.501 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR AAC rationale (`02tsra14.pdf`), land base contributing to timber harvesting.
- TSR public discussion paper (`02tspdp13.pdf`), Table 1 area exclusions.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa02_thlb.gdb` (THLB version 54).
- `tsr/tsa-02/metadata/tsa02_thlb_reconstructed.audit.json`
- `tsr/tsa-02/metadata/tsa02_thlb_reconstructed.benchmark.json`
- `tsa-02/provenance/vri_tsa02_crown_veg_attrs_summary.json`
- `tsa-02/provenance/model_universe_summary.json`
