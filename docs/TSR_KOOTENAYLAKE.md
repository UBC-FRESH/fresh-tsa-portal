# TSA 13 TSR land base reconstruction

Kootenay Lake TSA reconstruction from the 2024 AAC rationale, using the
official THLB polygons as the stand universe.

## Official benchmarks

- Total TSA area: **1,240,878 ha**
- Analysis forest land base: **675,024 ha**
- Current timber harvesting land base: **168,501 ha**

## Reconstructed result

- GLB input: **1,240,878 ha** (reviewed TSA-boundary GLB)
- Reconstructed AFLB: **675,024 ha**
- Reconstructed current THLB: **168,501 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 565,854 ha to the AFLB; 506,523 ha to the current THLB.

At-risk old-growth deferral areas cover 6,404 ha of THLB; the published base case
is retained. A KESS management scenario using a 37 percent smaller THLB is a
sensitivity, not the base case.

## Official THLB polygon stand universe

The official FAIB TSA 13 THLB layer (`tsa13_thlb.gdb`, project `tsa_13_2024`,
version 64) covers the TSR analysis area with **126,976 polygons**:

- Official polygon AFLB: **675,023.978 ha**
- Official polygon THLB: **168,500.701 ha**
- Area scale: **1.000000033**
- THLB scale: **1.000001775**
- Residual allocated to avoid clipping: **0.062 ha**
- Final AFLB: **675,024.0 ha**
- Final THLB: **168,501.0 ha**
- NTHLB: **506,523.0 ha**
- Distinct THLB factors: **8,395**
- Saturated polygons: **0**

The official polygons are used directly as the spatial stand universe, so the
THLB pattern is the official layer with a negligible totals calibration. VRI
attributes (BEC zone, species, site index, age, opening indicator) come from
the 2025 Crown vegetated VRI checkpoint by official-polygon centroid, with a
nearest-centroid fallback. **5,249 polygons** use the stratum-median site index.

This corrects the previous bridge AFLB of **767,851.777 ha**; the published TSR
AFLB is **675,024 ha**.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 126,976 polygons
- AFLB **675,024.0 ha**
- THLB **168,501.0 ha**
- NTHLB **506,523.0 ha**
- THLB share **24.96%**
- 29 AUs; 43 raw strata matched to 10 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **126,976**
- Fragments: **253,933**
- Managed area: **168,501 ha**
- NTHLB: **506,523 ha**
- Standing volume: **122,030,278.409 m³**
- 100-year harvest: **55,117,979.955 m³**
- Harvest target: **550,000 m³/yr**
- Max sustainable at 70% floor: **883,741.303 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2024 AAC rationale (`13ts_ra_2024.pdf`), land base contributing to timber harvesting.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa13_thlb.gdb` (`tsa_13_2024`).
- `tsr/tsa-13/metadata/tsa13_thlb_reconstructed.audit.json`
- `tsr/tsa-13/metadata/tsa13_thlb_reconstructed.benchmark.json`
- `tsa-13/provenance/vri_tsa13_crown_veg_summary.json`
- `tsa-13/provenance/model_universe_summary.json`
