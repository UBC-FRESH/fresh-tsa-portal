# TSA 41 TSR land base reconstruction

Dawson Creek TSA reconstruction from the 2014 AAC rationale aggregate land
base, using the official THLB polygons as the stand universe.

## Official benchmarks

- Total TSA area: **2,989,932 ha**
- Crown forest land base: **1,598,263 ha**
- Current timber harvesting land base: **758,335 ha**
- Long-term THLB: **634,715 ha**

## Reconstructed result

- GLB input: **2,989,932 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFLB / AFLB: **1,598,263 ha**
- Reconstructed current THLB: **758,335 ha**
- Delta: **0 ha (0.00%)**
- Long-term THLB reference: **634,715 ha**
- Execution mode: `reconstructed`; 7 steps (2 applied, 5 no-op/reference)
- Aggregate deductions: 1,391,669 ha to the CFLB; 839,928 ha to the current THLB.

The 123,620 ha future ALR/land-use reduction to the 634,715 ha long-term THLB
is retained as a reference target, not applied to the current model.

## Official THLB polygon stand universe

The official FAIB TSA 41 THLB layer (`tsa41_thlb.gdb`, project `tsa_41_2013`,
version 7) covers the TSR analysis area with **30,674 polygons**:

- Official polygon AFLB: **1,598,262.327 ha**
- Official polygon THLB: **758,335.168 ha**
- Area scale to published AFLB: **1.000000421**
- THLB scale to published THLB: **0.999999778**
- Final AFLB: **1,598,263.0 ha**
- Final THLB: **758,335.0 ha**
- NTHLB: **839,928.0 ha**
- Distinct per-polygon THLB factors: **14,873**
- Saturated polygons: **0**

The official polygons are used directly as the spatial stand universe, so the
THLB pattern is the official layer with a negligible totals calibration. VRI
attributes (BEC zone, species, site index, age, opening indicator) come from
the 2025 Crown vegetated VRI checkpoint by official-polygon centroid, with a
nearest-centroid fallback. **3,881 polygons** use the stratum-median site index.

This is a much cleaner fit than the previous bridge, whose AFLB was
**1,953,944.795 ha**; the published TSR AFLB is **1,598,263 ha**.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 30,674 polygons
- AFLB **1,598,263.0 ha**
- THLB **758,335.0 ha**
- NTHLB **839,928.0 ha**
- THLB share **47.45%**
- 40 AUs; 41 raw strata matched to 14 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **30,674**
- Fragments: **57,146**
- Managed area: **758,335 ha**
- NTHLB: **839,928 ha**
- Standing volume: **390,980,043.372 m³**
- 100-year harvest: **180,246,220.084 m³**
- Harvest target: **1,791,846 m³/yr**
- Max sustainable at 70% floor: **3,043,309.997 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2011 AAC rationale (`41tsra14.pdf`), land base contributing to timber harvesting.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa41_thlb.gdb` (`tsa_41_2013`).
- `tsr/tsa-41/metadata/tsa41_thlb_reconstructed.audit.json`
- `tsr/tsa-41/metadata/tsa41_thlb_reconstructed.benchmark.json`
- `tsa-41/provenance/vri_tsa41_crown_veg_summary.json`
- `tsa-41/provenance/model_universe_summary.json`
