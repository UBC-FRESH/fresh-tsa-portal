# TSA 10 TSR land base reconstruction

Kalum TSA reconstruction from the 2011 AAC rationale, using stand-level official
THLB polygons with 2025 VRI attributes.

## Official benchmarks

- TSR core area: **522,700 ha** (administrative FADM boundary 1,760,035 ha)
- Productive Crown forest land: **158,318 ha**
- Current/long-term THLB: **80,820 ha**

## Reconstructed result

- GLB input: **522,700 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFLB / AFLB: **158,318 ha**
- Reconstructed current THLB: **80,820 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 364,382 ha to the CFLB; 77,498 ha to the current THLB.

The 2018 AAC of 329,024 m³/yr is a Part 13 reduction for the
Kitsumkalum-Kitselas Designated Area, not a new TSR land base. The current THLB
is 14 percent smaller than the 1999 analysis, mainly from Nisgaa Final Agreement
lands, new protected areas, WHA/UWR, and a community forest.

## Calibrated official THLB polygon overlay

The official FAIB TSA 10 layer (`tsa10_thlb.gdb`, project `tsa_10_2010`,
version 31) is stand-level: **9,389 single polygons**, no overlaps.

Its field names are misleading:

- `area_ha` is the **total AFLB**: **158,317.816 ha**
- `thlb_area_ha` is the **THLB**: **84,826.325 ha**
- `aflb_ha` is the **non-THLB area**: **73,491.492 ha**

The published totals are **158,318 ha AFLB** and **80,820 ha THLB**, so areas
are scaled by **1.000001162** and THLB by **0.952770267**.

| Metric | Value |
|---|---:|
| Official polygons | 9,389 |
| Official AFLB | 158,317.816 ha |
| Official THLB | 84,826.325 ha |
| Area scale | 1.000001162 |
| THLB scale | 0.952770267 |
| Final AFLB | **158,318.0 ha** |
| Final THLB | **80,820.0 ha** |
| NTHLB | **77,498.0 ha** |
| Distinct THLB factors | 3,873 |
| Saturated polygons | 0 |
| NTHLB-only polygons | 1,829 |
| Maximum THLB factor | 0.9528 |

The official THLB is **4.96% above** the published target; scaling it down
preserves the official stand pattern without saturation. VRI attributes (BEC
zone, species, site index, age, opening indicator) come from 64,783 Crown
vegetated stands by nearest centroid; **96 polygons** use the stratum-median
site index.

This is a **calibrated official-plus-VRI pattern**, not a pure official overlay.
It corrects the previous bridge AFLB of **580,815.549 ha**; the published TSR
AFLB is **158,318 ha**.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 9,389 official THLB polygons
- AFLB **158,318.0 ha**
- THLB **80,820.0 ha**
- NTHLB **77,498.0 ha**
- THLB share **51.05%**
- 24 AUs; 49 raw strata matched to 8 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **9,389**
- Fragments: **16,949**
- Managed area: **80,820 ha**
- NTHLB: **77,498 ha**
- Standing volume: **70,327,123.083 m³**
- 100-year harvest: **33,547,925.004 m³**
- Harvest target: **329,024 m³/yr**
- Max sustainable at 70% floor: **505,451.138 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2011 AAC rationale (`10ts11ra.pdf`), land base contributing to timber harvesting.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa10_thlb.gdb`
  (`tsa_10_2010`, version 31).
- `tsr/tsa-10/metadata/tsa10_thlb_reconstructed.audit.json`
- `tsr/tsa-10/metadata/tsa10_thlb_reconstructed.benchmark.json`
- `tsa-10/provenance/vri_tsa10_crown_veg_attrs_summary.json`
- `tsa-10/provenance/model_universe_summary.json`
