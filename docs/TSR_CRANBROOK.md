# TSA 05 TSR land base reconstruction

Cranbrook TSA reconstruction from the 2017 AAC rationale base case, using the
official THLB polygons as the stand universe.

## Official benchmarks

- Total TSA area: **1,484,998 ha**
- Crown forest management land base: **782,474 ha**
- Current timber harvesting land base: **351,773 ha**
- Long-term THLB: **328,329 ha** (reference only)

## Reconstructed result

- GLB input: **1,484,998 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFMLB / AFLB: **782,474 ha**
- Reconstructed current THLB: **351,773 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 7 steps (2 applied, 5 no-op/reference)
- Aggregate deductions: 702,524 ha to the CFMLB; 430,701 ha to the current THLB.

The current THLB is 13 percent smaller than the 2005 review (416,196 ha),
mainly due to operability, terrain, and problem forest type assumptions. The
rationale notes about 0.4 percent of the THLB was incorrectly included non-Crown
area; the published base case is retained with that caveat.

## Official THLB polygon stand universe with small scaling

The official FAIB TSA 05 THLB layer (`tsa05_thlb.gdb`, project `tsa_5_2016`,
version 5) covers the TSR analysis area with **287,379 polygons**:

- Official polygon AFLB: **782,343.848 ha**
- Official polygon THLB: **351,764.628 ha**
- Area scale to published AFLB: **1.000166361**
- THLB scale to published THLB: **1.000023801**
- Final AFLB: **782,474.0 ha**
- Final THLB: **351,773.0 ha**
- NTHLB: **430,701.0 ha**
- Distinct THLB factors: **103,347**
- Saturated polygons: **0**

The official layer is very close to the published totals; both are scaled by
less than 0.02%. VRI attributes (BEC zone, species, site index, age, opening
indicator) come from the 2025 Crown vegetated attribute table by nearest
centroid (215,111 stands); **1,773 polygons** use the stratum-median site index.

This corrects the previous bridge AFLB of **958,787.49 ha**; the published TSR
AFLB is **782,474 ha**.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 287,379 polygons
- AFLB **782,474.0 ha**
- THLB **351,773.0 ha**
- NTHLB **430,701.0 ha**
- THLB share **44.96%**
- 39 AUs; 63 raw strata matched to 13 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **287,379**
- Fragments: **449,733**
- Managed area: **351,773 ha**
- NTHLB: **430,701 ha**
- Standing volume: **186,729,163.889 m³**
- 100-year harvest: **80,958,258.686 m³**
- Harvest target: **808,000 m³/yr**
- Max sustainable at 70% floor: **1,669,475.997 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2015 AAC rationale (`05tsra_2017.pdf`), land base contributing to timber harvesting.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa05_thlb.gdb` (`tsa_5_2016`).
- `tsr/tsa-05/metadata/tsa05_thlb_reconstructed.audit.json`
- `tsr/tsa-05/metadata/tsa05_thlb_reconstructed.benchmark.json`
- `tsa-05/provenance/vri_tsa05_crown_veg_attrs_summary.json`
- `tsa-05/provenance/model_universe_summary.json`
