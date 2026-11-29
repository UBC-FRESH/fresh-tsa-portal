# TSA 39 TSR land base reconstruction

Sunshine Coast TSA reconstruction from the 2012 AAC rationale long-term land
base, using raw 2025 VRI stands with the fine 2024 official THLB layer and a
calibrated NTHLB residual.

## Official benchmarks

- Total TSA area: **1,560,926 ha**
- Productive Crown forest land base: **425,863 ha**
- Long-term timber harvesting land base: **222,894 ha**

## Reconstructed result

- GLB input: **1,560,926 ha** (reviewed TSA-boundary GLB)
- Reconstructed productive Crown forest / AFLB: **425,863 ha**
- Reconstructed long-term THLB: **222,894 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 1,135,063 ha to the productive Crown forest land base; 202,969 ha to the long-term THLB.

The TSR analysis area is 1,560,926 ha. The administrative FADM boundary in this
instance is larger because the layer includes multiple boundary versions.

## Fine 2024 official layer with only 72% of the long-term THLB

The official FAIB TSA 39 layer (`tsa39_thlb.gdb`, project `tsa_39_2024`,
version 63) is fine-grained:

- **27,561 polygons**, one part each
- **440,791.9 ha AFLB**
- **160,033.1 ha THLB**
- 3.5% above the published AFLB
- Only **71.8%** of the 222,894-ha long-term THLB

The model uses **66,129 raw 2025 Crown vegetated VRI stands** (**672,953.8 ha**):

| Metric | Value |
|---|---:|
| Raw VRI stands | 66,129 |
| Raw VRI footprint | 672,953.8 ha |
| VRI stands inside official footprint | 36,179 |
| VRI area inside official footprint | 377,778.9 ha |
| VRI THLB inside official footprint | 145,183.5 ha |
| Outside area kept | **48,084.1 ha** |
| Outside area trimmed | **247,096.6 ha** |
| Outside scale | **1.000120637** |
| THLB residual | **77,710.5 ha** |
| NTHLB candidate pool | 271,946.4 ha |
| Residual fraction of pool | **0.285756752** |
| Converted NTHLB stands | 7,993 |
| Final AFLB | **425,863.0 ha** |
| Final THLB | **222,894.0 ha** |
| NTHLB | **202,969.0 ha** |
| Distinct THLB factors | 30 |
| Saturated stands | 19,010 |
| NTHLB-only stands | 18,149 |
| Maximum THLB factor | 1.0 |

Inside the official footprint the official factor is used directly. The
48,084.1-ha outside remainder is selected from the highest-productivity outside
stands; 247,096.6 ha of lowest-productivity outside stands are trimmed and the
remainder scaled by **1.000121** to the 425,863-ha AFLB. The **77,710.5-ha THLB
residual** is assigned at full factor to **7,993 highest-productivity NTHLB
stands** (28.6% of the 271,946.4-ha pool).

This is a **heavily calibrated official-plus-VRI pattern**, not a pure official
overlay. It corrects the previous bridge AFLB from **640,429.86 ha** to
**425,863 ha**. The official 2024 layer is fine-grained but covers only 71.8% of
the published long-term THLB; the missing THLB is calibrated, not observed.

141 stands use the stratum-median site index. The FAIB THLB dataset is **Access
Only** and may be up to 15 years old; review the licence before redistribution.

## Rebuilt model universe

- 41,466 VRI stands
- AFLB **425,863.0 ha**
- THLB **222,894.0 ha**
- NTHLB **202,969.0 ha**
- THLB share **52.34%**
- 30 AUs; 56 raw strata matched to 10 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **41,466**
- Fragments: **45,773**
- Managed area: **222,894 ha**
- NTHLB: **202,969 ha**
- Standing volume: **210,052,546.485 m³**
- 100-year harvest: **105,145,287.59 m³**
- Harvest target: **1,050,000 m³/yr**
- Max sustainable at 70% floor: **2,218,773.135 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

The sampled block map uses area-proportional squares centred on the VRI stand
centroids.

## Sources

- TSR 2012 AAC rationale (`39tsra12.pdf`), land base contributing to timber harvesting.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa39_thlb.gdb`
  (`tsa_39_2024`, version 63).
- `tsr/tsa-39/metadata/tsa39_thlb_reconstructed.audit.json`
- `tsr/tsa-39/metadata/tsa39_thlb_reconstructed.benchmark.json`
- `tsa-39/provenance/vri_tsa39_crown_veg_attrs_summary.json`
- `tsa-39/provenance/model_universe_summary.json`
