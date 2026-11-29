# TSA 07 TSR land base reconstruction

Golden TSA reconstruction from the 2010 AAC rationale, using the official
binary THLB polygons as the stand universe.

## Official benchmarks

- Golden analysis area: **1,184,611 ha**
- Productive Crown forest land: **432,677 ha**
- Current timber harvesting land base: **141,530 ha**

The administrative TSA boundary is 1,310,865 ha including 417,171 ha of
adjacent park area; the analysis area of 1,184,611 ha matches the land-base
accounting and is used here.

## Reconstructed result

- GLB input: **1,184,611 ha** (reviewed TSA-boundary GLB)
- Reconstructed productive Crown forest / AFLB: **432,677 ha**
- Reconstructed current THLB: **141,530 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 751,934 ha to the productive Crown forest land base; 291,147 ha to the current THLB.

The 2010 determination remains the latest completed TSR; the 2021 AAC was a
postponement. The rationale notes a 1,129 ha woodlot-related THLB
underestimation after the analysis; the published base case of 141,530 ha is
used with that caveat.

## Official binary THLB polygon stand universe

The official FAIB TSA 07 THLB layer (`tsa07_thlb.gdb`, project `tsa_7_2009`,
version 29) covers the TSR analysis area with **14,425 polygons**:

- Official polygon AFLB: **432,676.649 ha**
- Official polygon THLB: **141,529.186 ha**
- Area scale: **1.000000812**
- Full-THLB polygon scale: **1.000005752**
- Zero-THLB polygon scale: **0.999998411**
- Final AFLB: **432,677.0 ha**
- Final THLB: **141,530.0 ha**
- NTHLB: **291,147.0 ha**
- THLB factors: **0 / 1** (binary official layer)
- Saturated polygons: **0**

The official layer is binary THLB, so full-THLB and zero-THLB polygons are
scaled separately to hit both published totals exactly. VRI attributes (BEC
zone, species, site index, age, opening indicator) come from the 2025 Crown
vegetated VRI checkpoint by official-polygon centroid, with a nearest-centroid
fallback. **5,708 polygons** use the stratum-median site index.

This corrects the previous bridge AFLB of **548,800.032 ha**; the published TSR
AFLB is **432,677 ha**.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 14,425 polygons
- AFLB **432,677.0 ha**
- THLB **141,530.0 ha**
- NTHLB **291,147.0 ha**
- THLB share **32.71%**
- 26 AUs; 48 raw strata matched to 9 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **14,425**
- Fragments: **14,425**
- Managed area: **141,530 ha**
- NTHLB: **291,147 ha**
- Standing volume: **100,152,692.798 m³**
- 100-year harvest: **49,691,439.652 m³**
- Harvest target: **485,000 m³/yr**
- Max sustainable at 70% floor: **730,852.983 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2009 AAC rationale (`07ts10ra.pdf`), land base contributing to timber harvesting.
- TSR 2009 analysis report, current THLB 141,530 ha.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa07_thlb.gdb` (`tsa_7_2009`).
- `tsr/tsa-07/metadata/tsa07_thlb_reconstructed.audit.json`
- `tsr/tsa-07/metadata/tsa07_thlb_reconstructed.benchmark.json`
- `tsa-07/provenance/vri_tsa07_crown_veg_summary.json`
- `tsa-07/provenance/model_universe_summary.json`
