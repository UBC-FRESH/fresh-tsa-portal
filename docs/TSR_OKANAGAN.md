# TSA 22 TSR land base reconstruction

Okanagan TSA reconstruction from the 2022 AAC rationale, with a stand-level
official spatial THLB overlay on 2025 raw-VRI stands.

## Official benchmarks

- Total TSA area: **2,449,135 ha**
- Crown managed forest land base: **1,505,437 ha**
- Current timber harvesting land base: **760,781 ha**

## Reconstructed result

- GLB input: **2,449,135 ha** (reviewed TSA-boundary GLB)
- Reconstructed CMFLB / AFLB: **1,505,437 ha**
- Reconstructed current THLB: **760,781 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 943,698 ha to the CMFLB; 744,656 ha to the current THLB.

The THLB represents about 31 percent of the total area and about 51 percent of
the CMFLB. The rationale notes small base-case THLB biases (roads, ESAs,
retention) but retains the published base case of 760,781 ha.

## Stand-level spatial THLB overlay

The 2025 provincial VRI was clipped to the TSA 22 boundary and filtered to
Crown vegetated stands (`FOR_MGMT_LAND_BASE_IND=Y`, `BCLCS_LEVEL_1=V`):

- Crown vegetated VRI footprint: **2,032,958.691 ha**
- Scaled to the TSR AFLB: **1,505,437.0 ha** (factor **0.740515**)
- Stands: **260,830**
- Missing site index filled with stratum median: **4,001 stands / 23,872.6 ha**

The official FAIB TSA 22 THLB layer (`tsa22_thlb.gdb`, project `tsa_22_2023`,
version 60) sums to **760,781.500 ha**, a 0.500 ha match to the published
760,781 ha. Its polygons were intersected with the VRI stands:

- Official layer THLB: **760,781.500 ha**
- Official layer AFLB: **1,505,437.2 ha**
- Stand overlay raw THLB: **752,783.853 ha**
- Capped THLB: **691,395.008 ha**
- Cap reduction: **61,388.845 ha**
- Residual redistributed to stands with room: **69,385.992 ha**
- Final THLB: **760,781.00 ha**
- Distinct per-stand THLB factors: **56,600**
- Saturated stands at `THLB_FACT=1.0`: **75,763**

The result is **official-plus-calibrated**: the official THLB total is
authoritative, but 75,763 saturated stands are capped and 69,385.992 ha is
redistributed because the fine official pattern does not fit the scaled VRI
stand footprint stand-for-stand.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 260,830 stands
- AFLB **1,505,437.0 ha**
- THLB **760,781.0 ha**
- NTHLB **744,656.0 ha**
- THLB share **50.54%**
- 69 AUs; 136 raw strata matched to 23 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **260,830**
- Fragments: **433,856**
- Managed area: **760,781 ha**
- NTHLB: **744,656 ha**
- Standing volume: **475,737,946.964 m³**
- 100-year harvest: **246,365,912.212 m³**
- Harvest target: **2,462,800 m³/yr**
- Max sustainable at 70% floor: **4,710,007.299 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2022 AAC rationale (`22tsra_2022.pdf`), land base contributing to timber harvesting.
- TSR 2021 discussion paper (`22ts_tsrdp_2021_Jan.pdf`), land-base classification.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa22_thlb.gdb` (`tsa_22_2023`).
- `tsr/tsa-22/metadata/tsa22_thlb_reconstructed.audit.json`
- `tsr/tsa-22/metadata/tsa22_thlb_reconstructed.benchmark.json`
- `tsa-22/provenance/vri_tsa22_crown_veg_summary.json`
- `tsa-22/provenance/tsa22_thlb_official_overlay_summary.json`
- `tsa-22/provenance/model_universe_summary.json`
