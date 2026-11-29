# TSA 15 TSR land base reconstruction

Lillooet TSA reconstruction from the 2023 AAC rationale, with a stand-level
official spatial THLB overlay on 2025 raw-VRI stands.

## Official benchmarks

- Total TSA area: **1,125,019 ha**
- Analysis forest land base: **513,859 ha**
- Current timber harvesting land base: **163,040 ha**
- Long-term THLB: **155,246 ha** (reference only)

## Reconstructed result

- GLB input: **1,125,019 ha** (reviewed TSA-boundary GLB)
- Reconstructed AFLB: **513,859 ha**
- Reconstructed current THLB: **163,040 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 7 steps (2 applied, 5 no-op/reference)
- Aggregate deductions: 611,160 ha to the AFLB; 350,819 ha to the current THLB.

The current THLB is 31 percent smaller than the previous Lillooet TSR, mainly
from OGMA and culturally significant area exclusions, new protected areas, and
updated information. The rationale notes the THLB may be underestimated by
1,205 ha (0.7 percent) from road/landing assumptions; the published base case is
retained.

## Stand-level spatial THLB overlay

The 2025 provincial VRI was clipped to the TSA 15 boundary and filtered to
Crown vegetated stands (`FOR_MGMT_LAND_BASE_IND=Y`, `BCLCS_LEVEL_1=V`):

- Crown vegetated VRI footprint: **765,966.602 ha**
- Scaled to the TSR AFLB: **513,859.0 ha** (factor **0.670863**)
- Stands: **118,852**
- Missing site index filled with stratum median: **202 stands / 1,761.6 ha**

The official FAIB TSA 15 THLB layer (`tsa15_thlb.gdb`, project `tsa_15_2023`,
version 62) sums to **163,039.918 ha**, a 0.082 ha match to the published
163,040 ha. Its polygons were intersected with the VRI stands:

- Official layer THLB: **163,039.918 ha**
- Stand overlay raw THLB: **159,572.152 ha**
- Capped THLB: **144,742.739 ha**
- Cap reduction: **14,829.413 ha**
- Residual redistributed to stands with room: **18,297.261 ha**
- Final THLB: **163,040.00 ha**
- Distinct per-stand THLB factors: **32,803**
- Saturated stands at `THLB_FACT=1.0`: **21,702**

The result is **official-plus-calibrated**: the official THLB total is
authoritative, but 21,702 saturated stands are capped and 18,297.261 ha is
redistributed because the fine official pattern does not fit the scaled VRI
stand footprint stand-for-stand. The official layer does not carry an AFLB
total for TSA 15 (`aflb_ha` is null); the AFLB comes from the TSR benchmark.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 118,852 stands
- AFLB **513,859.0 ha**
- THLB **163,040.0 ha**
- NTHLB **350,819.0 ha**
- THLB share **31.73%**
- 27 AUs; 90 raw strata matched to 9 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **118,852**
- Fragments: **213,862**
- Managed area: **163,040 ha**
- NTHLB: **350,819 ha**
- Standing volume: **116,774,774.624 m³**
- 100-year harvest: **37,540,201.293 m³**
- Harvest target: **375,000 m³/yr**
- Max sustainable at 70% floor: **787,259.8 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2023 AAC rationale (`15ts_ra_2023_final3.pdf`), land base contributing to timber harvesting.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa15_thlb.gdb` (`tsa_15_2023`).
- `tsr/tsa-15/metadata/tsa15_thlb_reconstructed.audit.json`
- `tsr/tsa-15/metadata/tsa15_thlb_reconstructed.benchmark.json`
- `tsa-15/provenance/vri_tsa15_crown_veg_summary.json`
- `tsa-15/provenance/tsa15_thlb_official_overlay_summary.json`
- `tsa-15/provenance/model_universe_summary.json`
