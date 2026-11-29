# TSA 01 TSR land base reconstruction

Arrow TSA reconstruction from the 2017 AAC rationale base case, using a
calibrated official THLB polygon universe.

## Official benchmarks

- Total TSA area: **1,285,631 ha**
- Crown forest management land base: **501,246 ha**
- Current timber harvesting land base: **186,466 ha**
- 2016 discussion-paper THLB: 156,509 ha (pre-decision)

## Reconstructed result

- GLB input: **1,285,631 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFMLB / AFLB: **501,246 ha**
- Reconstructed current THLB: **186,466 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 784,385 ha to the CFMLB; 314,780 ha to the current THLB.

The 2016 discussion paper showed pre-decision values of 499,018 ha CFMLB and
156,509 ha THLB. The final 2017 rationale values are used. The base case applies
a five percent netdown reduction to the THLB compared with the discussion-paper
analysis.

## Calibrated official THLB polygon stand universe

The official FAIB TSA 01 THLB layer (`tsa01_thlb.gdb`, project `tsa_1_2016`,
version 51) covers the TSR analysis area with **51,396 polygons**:

- Official polygon AFLB: **499,020.579 ha**
- Official polygon THLB: **156,509.52 ha**
- Area scale to published AFLB: **1.004459578**
- THLB scale to published THLB: **1.191403565**
- Final AFLB: **501,246.0 ha**
- Final THLB: **186,466.0 ha**
- NTHLB: **314,780.0 ha**
- Distinct THLB factors: **5,040**
- Saturated polygons at `THLB_FACT=1.0`: **18,272**

The official THLB is 16.1% below the published target, so the THLB pattern is
scaled up by 19.1%; in addition, 18,272 polygons saturate and the residual is
allocated to polygons with room. This is a **heavily calibrated
official-plus-VRI pattern**, not a pure official overlay.

VRI attributes (BEC zone, species, site index, age, opening indicator) come
from the 2025 Crown vegetated attribute table by nearest centroid (188,080
stands); **521 polygons** use the stratum-median site index.

This corrects the previous bridge AFLB of **862,372.291 ha**; the published TSR
AFLB is **501,246 ha**.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 51,396 polygons
- AFLB **501,246.0 ha**
- THLB **186,466.0 ha**
- NTHLB **314,780.0 ha**
- THLB share **37.20%**
- 15 AUs; 48 raw strata matched to 5 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **51,396**
- Fragments: **84,520**
- Managed area: **186,466 ha**
- NTHLB: **314,780 ha**
- Standing volume: **133,944,001.518 m³**
- 100-year harvest: **50,054,184.312 m³**
- Harvest target: **500,000 m³/yr**
- Max sustainable at 70% floor: **1,063,506.802 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2016 AAC rationale (`arrow_tsa_rationale_2017.pdf`), land base contributing to timber harvesting.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa01_thlb.gdb` (`tsa_1_2016`).
- `tsr/tsa-01/metadata/tsa01_thlb_reconstructed.audit.json`
- `tsr/tsa-01/metadata/tsa01_thlb_reconstructed.benchmark.json`
- `tsa-01/provenance/vri_tsa01_crown_veg_attrs_summary.json`
- `tsa-01/provenance/model_universe_summary.json`
