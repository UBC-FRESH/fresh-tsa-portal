# TSA 16 TSR land base reconstruction

Mackenzie TSA reconstruction from the 2012 AAC rationale, using a raw 2025 VRI
stand universe with the 2023 official THLB layer and a calibrated outside
residual.

## Official benchmarks

- TSA boundary: **6,410,665 ha**
- Crown forest land: **3,312,997 ha**
- Currently available for timber harvesting: **1,500,726 ha**

## Reconstructed result

- GLB input: **6,410,665 ha** (reviewed TSA-boundary GLB)
- Reconstructed AFLB: **3,312,997 ha**
- Reconstructed current THLB: **1,500,726 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 3,097,668 ha to the AFLB; 1,812,271 ha to the current THLB.

The 2012 TSR publishes aggregate milestones, not a net-area table. The two
deductions are explicit aggregates.

## 2023 official THLB layer and VRI stand universe

The official FAIB TSA 16 layer (`tsa16_thlb.gdb`, project `tsa_16_2023`,
version 59) is a 2023 THLB surface:

- **283,892 polygons**
- **3,029,809 ha** gross
- **2,996,247.7 ha AFLB**
- **1,228,611.6 ha THLB**
- 47,655 polygons have no THLB factor (1,653,151 ha NTHLB)
- One **391,974-ha NTHLB polygon** and several large THLB blocks

It is partly dissolved, and its THLB is **18.1% below** the published
1,500,726 ha; its AFLB is **9.6% below** 3,312,997 ha. It cannot be used as a
complete stand universe.

The model uses the **307,271 raw 2025 Crown vegetated VRI stands** inside the
reviewed TSA boundary (**3,575,021.4 ha**) as the stand universe:

| Metric | Value |
|---|---:|
| Raw VRI stands | 307,271 |
| Raw VRI footprint | 3,575,021.4 ha |
| VRI stands inside official layer | 257,848 |
| VRI area inside official layer | 3,020,870.3 ha |
| VRI THLB inside official layer | 1,212,107.2 ha |
| VRI stands outside official layer | 49,335 |
| Outside area after trim | **292,126.7 ha** |
| Outside residual factor | **0.987991736** |
| Lowest-productivity area trimmed | **262,030.1 ha** |
| Final AFLB | **3,312,997.0 ha** |
| Final THLB | **1,500,726.0 ha** |
| NTHLB | **1,812,271.0 ha** |
| Distinct THLB factors | 405 |
| Saturated stands | 0 |

Inside the official footprint the 2023 factor is used directly. Outside it, the
remaining published THLB is allocated as a **uniform 0.987992 residual factor**;
this high factor reflects the area-based tenures and TFLs excluded from the FAIB
layer. The published AFLB is reached by trimming 262,030.1 ha of the
lowest-productivity outside stands.

This is a **calibrated official-plus-VRI pattern**, not a pure official overlay.

No THLB factors saturate (maximum 0.9880). 1,665 stands use the stratum-median
site index.

This corrects the previous bridge AFLB of **2,807,261.152 ha**; the published
TSR AFLB is **3,312,997 ha**.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 284,799 VRI stands
- AFLB **3,312,997.0 ha**
- THLB **1,500,726.0 ha**
- NTHLB **1,812,271.0 ha**
- THLB share **45.30%**
- 60 AUs; 66 raw strata matched to 20 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **284,799**
- Fragments: **436,845**
- Managed area: **1,500,726 ha**
- NTHLB: **1,812,271 ha**
- Standing volume: **725,560,336.345 m³**
- 100-year harvest: **232,227,234.147 m³**
- Harvest target: **2,321,476 m³/yr**
- Max sustainable at 70% floor: **5,101,428.537 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

The sampled block map uses area-proportional squares centred on the VRI stand
centroids.

## Sources

- TSR 2012 AAC rationale (`16ts12ra.pdf`), land base contributing to timber harvesting.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa16_thlb.gdb`
  (`tsa_16_2023`, version 59, partly dissolved).
- `tsr/tsa-16/metadata/tsa16_thlb_reconstructed.audit.json`
- `tsr/tsa-16/metadata/tsa16_thlb_reconstructed.benchmark.json`
- `tsa-16/provenance/vri_tsa16_crown_veg_attrs_summary.json`
- `tsa-16/provenance/model_universe_summary.json`
