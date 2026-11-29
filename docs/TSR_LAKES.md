# TSA 14 TSR land base reconstruction

Lakes TSA reconstruction from the 2019 AAC rationale aggregate land base,
using the official THLB polygons with AFLB scaling.

## Official benchmarks

- Total land area: **1,577,450 ha**
- Crown managed forest land base: **552,983 ha**
- Current timber harvesting land base: **363,194 ha**

## Reconstructed result

- GLB input: **1,577,450 ha** (reviewed TSA-boundary GLB)
- Reconstructed CMFLB / AFLB: **552,983 ha**
- Reconstructed current THLB: **363,194 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 1,024,467 ha to the CMFLB; 189,789 ha to the current THLB.

The base case excludes two First Nations woodland licences (10,088 ha;
7,965 ha THLB). The rationale accounts for that as a two percent short-term
underestimation separately; the published THLB of 363,194 ha is applied here.

## Official THLB polygon stand universe with AFLB scaling

The official FAIB TSA 14 THLB layer (`tsa14_thlb.gdb`, project `tsa_14_2019`,
version 52) covers the TSR analysis area with **193,919 polygons**:

- Official polygon AFLB: **563,681.0 ha**
- Official polygon THLB: **363,190.7 ha**
- Area scale to published AFLB: **0.98102118**
- THLB scale to published THLB: **1.000009087**
- Final AFLB: **552,983.0 ha**
- Final THLB: **363,194.0 ha**
- NTHLB: **189,789.0 ha**
- Distinct THLB factors: **734**
- Saturated polygons: **0**

The official layer's AFLB is 10,698 ha above the published TSR AFLB, so polygon
areas are scaled down while THLB is held exact. The result is
**official-plus-calibrated**, not a pure official overlay. VRI attributes come
from the 2025 Crown vegetated attribute table by nearest centroid (291,924
stands); **2,348 polygons** use the stratum-median site index.

This corrects the previous bridge AFLB of **828,630.845 ha**; the published TSR
AFLB is **552,983 ha**.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 193,919 polygons
- AFLB **552,983.0 ha**
- THLB **363,194.0 ha**
- NTHLB **189,789.0 ha**
- THLB share **65.68%**
- 21 AUs; 25 raw strata matched to 7 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **193,919**
- Fragments: **373,450**
- Managed area: **363,194 ha**
- NTHLB: **189,789 ha**
- Standing volume: **172,018,072.091 m³**
- 100-year harvest: **97,767,428.509 m³**
- Harvest target: **970,000 m³/yr**
- Max sustainable at 70% floor: **1,515,823.136 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2018 AAC rationale (`14tsra_2019.pdf`), land base contributing to timber harvesting.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa14_thlb.gdb` (`tsa_14_2019`).
- `tsr/tsa-14/metadata/tsa14_thlb_reconstructed.audit.json`
- `tsr/tsa-14/metadata/tsa14_thlb_reconstructed.benchmark.json`
- `tsa-14/provenance/vri_tsa14_crown_veg_attrs_summary.json`
- `tsa-14/provenance/model_universe_summary.json`
