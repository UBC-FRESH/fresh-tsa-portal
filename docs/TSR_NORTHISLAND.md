# TSA 48 TSR land base reconstruction

North Island TSA reconstruction from the 2024 AAC rationale, using the
official THLB polygons as the stand universe.

## Official benchmarks

- TSA gross land area (after netting ocean): **1,749,460 ha**
- Analysis forest land base: **522,557 ha**
- Current timber harvesting land base: **172,388 ha**

## Reconstructed result

- GLB input: **1,749,460 ha** (reviewed TSA-boundary GLB)
- Reconstructed AFLB: **522,557 ha**
- Reconstructed current THLB: **172,388 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 1,226,903 ha to the AFLB; 350,169 ha to the current THLB.

The TSA gross area is 1,749,460 ha after netting 677,289 ha of ocean. The
administrative FADM boundary in this instance is 2,441,931 ha including ocean.
The 2022 discussion-paper Table 5 gives AFLB 522,557 ha; one rationale sentence
shows 522,577 ha, treated as a typo.

## Official THLB polygon stand universe

The official FAIB TSA 48 THLB layer (`tsa48_thlb.gdb`, project `tsa_48_2024`,
version 65) covers the TSR analysis area with **175,262 polygons**:

- Official polygon AFLB: **522,557.454 ha**
- Official polygon THLB: **172,388.299 ha**
- Area scale to published AFLB: **0.999999132**
- THLB scale to published THLB: **0.999998265**
- Final AFLB: **522,557.0 ha**
- Final THLB: **172,388.0 ha**
- NTHLB: **350,169.0 ha**
- Distinct per-polygon THLB factors: **66,584**
- Saturated polygons: **0**

The official polygons are used directly as the spatial stand universe, so the
THLB pattern is the official layer with only a 0.0002% THLB calibration. VRI
attributes (BEC zone, species, site index, age, opening indicator) come from
the 2025 Crown vegetated VRI checkpoint by official-polygon centroid, with a
nearest-centroid fallback. **5,874 polygons** use the stratum-median site index.

This is a much cleaner fit than the previous bridge, whose AFLB was
**1,092,831.619 ha**; the published TSR AFLB is **522,557 ha**.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 175,262 polygons
- AFLB **522,557.0 ha**
- THLB **172,388.0 ha**
- NTHLB **350,169.0 ha**
- THLB share **32.99%**
- 20 AUs; 32 raw strata matched to 7 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **175,262**
- Fragments: **330,757**
- Managed area: **172,388 ha**
- NTHLB: **350,169 ha**
- Standing volume: **187,569,989.738 m³**
- 100-year harvest: **109,663,607.539 m³**
- Harvest target: **1,096,000 m³/yr**
- Max sustainable at 70% floor: **1,794,174.992 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2024 AAC rationale (`48ts_ra_2024.pdf`), land base contributing to timber harvesting.
- TSR 2022 discussion paper (`48ts_pdp_2022.pdf`), Table 5 land base classification.
- TSR 2020 data package (`48tsdp_2020.pdf`).
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa48_thlb.gdb` (`tsa_48_2024`).
- `tsr/tsa-48/metadata/tsa48_thlb_reconstructed.audit.json`
- `tsr/tsa-48/metadata/tsa48_thlb_reconstructed.benchmark.json`
- `tsa-48/provenance/vri_tsa48_crown_veg_summary.json`
- `tsa-48/provenance/model_universe_summary.json`
