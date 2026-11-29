# TSA 20 TSR land base reconstruction

Morice TSA reconstruction from the 2015 AAC rationale aggregate land base,
using the official THLB polygons with AFLB scaling.

## Official benchmarks

- Total TSA area: **1,501,711 ha**
- Crown forest land base: **932,612 ha**
- Current timber harvesting land base: **648,956 ha**

## Reconstructed result

- GLB input: **1,501,711 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFLB / AFLB: **932,612 ha**
- Reconstructed current THLB: **648,956 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 569,099 ha to the CFLB; 283,656 ha to the current THLB.

The rationale rounds the CFLB to about 932,000 ha; the discussion-paper Table 1
value 932,612 ha is used. The rationale notes small THLB estimation issues
(810 ha riparian; wildlife tree retention) but retains the published base case
of 648,956 ha.

## Official THLB polygon stand universe with AFLB scaling

The official FAIB TSA 20 THLB layer (`tsa20_thlb.gdb`, TSR2014, version 27)
covers the TSR analysis area with **73,025 polygons**:

- Official polygon AFLB: **945,565.083 ha**
- Official polygon THLB: **649,043.653 ha**
- Area scale to published AFLB: **0.986301225**
- THLB scale to published THLB: **0.999864951**
- Final AFLB: **932,612.0 ha**
- Final THLB: **648,956.0 ha**
- NTHLB: **283,656.0 ha**
- Distinct THLB factors: **31,398**
- Saturated polygons: **0**

The official layer's AFLB is 12,953 ha above the published TSR AFLB, so polygon
areas are scaled down while THLB is held exact. The result is
**official-plus-calibrated**, not a pure official overlay. VRI attributes come
from the 2025 Crown vegetated attribute table by nearest centroid (261,727
stands); **589 polygons** use the stratum-median site index.

This corrects the previous bridge AFLB of **826,286.304 ha**; the published TSR
AFLB is **932,612 ha**.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 73,025 polygons
- AFLB **932,612.0 ha**
- THLB **648,956.0 ha**
- NTHLB **283,656.0 ha**
- THLB share **69.58%**
- 18 AUs; 41 raw strata matched to 6 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **73,025**
- Fragments: **141,682**
- Managed area: **648,956 ha**
- NTHLB: **283,656 ha**
- Standing volume: **303,224,839.659 m³**
- 100-year harvest: **139,690,872.217 m³**
- Harvest target: **1,395,081 m³/yr**
- Max sustainable at 70% floor: **3,267,462.478 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2013 AAC rationale (`20ts15ra.pdf`), land base contributing to timber harvesting.
- TSR 2013 discussion paper (`20tspdp14.pdf`), Table 1 land base classification.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa20_thlb.gdb` (TSR2014, version 27).
- `tsr/tsa-20/metadata/tsa20_thlb_reconstructed.audit.json`
- `tsr/tsa-20/metadata/tsa20_thlb_reconstructed.benchmark.json`
- `tsa-20/provenance/vri_tsa20_crown_veg_attrs_summary.json`
- `tsa-20/provenance/model_universe_summary.json`
