# TSA 29 TSR land base reconstruction

Williams Lake TSA reconstruction from the 2024 Data Package Table 3, using the
official 2015 THLB polygons with nearest-centroid VRI attributes.

## Official benchmarks

- Total TSA area: **4,933,635 ha**
- Analysis forest land base: **3,098,168 ha**
- Timber harvesting land base subtotal: **1,682,843 ha**
- Long-term THLB: **1,660,053 ha**

## Reconstructed result

- GLB input: **4,933,635 ha**
- Reconstructed AFLB: **3,098,168 ha**
- Reconstructed long-term THLB: **1,660,053 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 24 steps (20 applied, 4 no-op/reference)
- Aggregate deductions: 1,835,467 ha to the AFLB; 1,438,115 ha to the long-term THLB.

The previous VRI bridge carried a **100,497.8 ha** coverage residual and a
**+73.745 ha** geometry overrun. The official-polygon rebuild removes both.

## Calibrated 2015 official THLB polygons with VRI attributes

The official FAIB TSA 29 layer (`tsa29_thlb.gdb`, project `tsa_29_2015`,
version 6) is stand-level:

- **527,992 single polygons**
- **3,237,879.7 ha AFLB**
- **1,829,873.8 ha THLB**
- 4.5% above the 2024 Data Package AFLB
- 10.2% above the long-term THLB target

| Metric | Value |
|---|---:|
| Official polygons | 527,992 |
| Official AFLB | 3,237,879.736 ha |
| Official THLB | 1,829,873.807 ha |
| Area scale | 0.956850857 |
| THLB scale | 0.907195345 |
| Final AFLB | **3,098,168.0 ha** |
| Final THLB | **1,660,053.0 ha** |
| NTHLB | **1,438,115.0 ha** |
| Distinct THLB factors | 149,560 |
| Saturated polygons | 0 |
| NTHLB-only polygons | 259,452 |
| Maximum THLB factor | 0.9481 |

No polygons saturate. VRI attributes come from the existing **329,403-stand**
TSA 29 checkpoint by nearest centroid; **37,411 polygons** use the stratum-median
site index.

This is a **calibrated official-plus-VRI pattern**, not a pure official overlay.
The 2015 spatial layer is vintage-mismatched against the 2024 Data Package
target.

## Rebuilt model universe

- 527,992 official THLB polygons
- AFLB **3,098,168.0 ha**
- THLB **1,660,053.0 ha**
- NTHLB **1,438,115.0 ha**
- THLB share **53.58%**
- 69 AUs; 134 raw strata matched to 23 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **527,992**
- Fragments: **796,532**
- Managed area: **1,660,053 ha**
- NTHLB: **1,438,115 ha**
- Standing volume: **765,223,143.307 m³**
- 100-year harvest: **294,072,478.285 m³**
- Harvest target: **2,937,509 m³/yr**
- Max sustainable at 70% floor: **7,912,046.303 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2024 Data Package Table 3 (`29ts24dp.pdf`), land-base milestones.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa29_thlb.gdb`
  (`tsa_29_2015`, version 6).
- `tsr/tsa-29/metadata/tsa29_thlb_reconstructed.audit.json`
- `tsr/tsa-29/metadata/tsa29_thlb_reconstructed.benchmark.json`
- `tsa-29/provenance/model_universe_summary.json`
