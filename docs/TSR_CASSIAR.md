# TSA 04 TSR land base reconstruction

Cassiar TSA reconstruction from the 2015 AAC rationale revised base case,
using a raw 2025 VRI stand universe with a coarse official THLB mask.

## Official benchmarks

- Total TSA area: **13,131,876 ha**
- Crown forest land base: **2,504,089 ha**
- Current timber harvesting land base: **207,581 ha**
- Long-term THLB: **195,061 ha** (reference only)

## Reconstructed result

- GLB input: **13,131,876 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFLB / AFLB: **2,504,089 ha**
- Reconstructed current THLB: **207,581 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 7 steps (2 applied, 5 no-op/reference)
- Aggregate deductions: 10,627,787 ha to the CFLB; 2,296,508 ha to the current THLB.

The data package reports 210,681 ha current THLB; the rationale revised base case
is 207,581 ha after the Kaska Dene Interim Treaty Agreement Area update (about
3,100 ha). The rationale also excludes the Iskut "B" operable block at the
determination stage, but does not publish an area for that exclusion. The revised
base-case 207,581 ha is used with that caveat.

## Coarse official THLB mask on a VRI stand universe

The official FAIB TSA 04 layer (`tsa04_thlb.gdb`, project `tsa_4_2015`,
version 28) has only **1,421 polygons** but **12,494 parts**:

- A 2,593,010-ha non-THLB multipart feature with 8,855 parts.
- An 88,097-ha THLB multipart feature with 1,213 parts.
- A 40,477-ha THLB multipart feature with 861 parts.

It is a management-unit mask, not a stand layer. Using it directly as a universe
would make the 88k-ha THLB block a single stand, so the **122,459 raw 2025 Crown
vegetated VRI stands** whose centroids fall in the official footprint are the
stand universe.

| Metric | Value |
|---|---:|
| Raw VRI stands | 122,459 |
| Raw VRI footprint | 2,871,751.2 ha |
| Managed (official THLB polygon) VRI area | 213,929.9 ha |
| Raw overlay THLB | 201,821.8 ha |
| THLB scale | 1.028535983 |
| Final AFLB | **2,504,089.0 ha** |
| Final THLB | **207,581.0 ha** |
| NTHLB | **2,296,508.0 ha** |
| Distinct THLB factors | 1,062 |
| Saturated stands | 4,730 |
| Zero-THLB stands | 95,004 |
| NTHLB trimmed | **367,670.0 ha** |

The official layer THLB is **210,680.963 ha**; the 3,100-ha difference from the
published revised base case is the Kaska Dene Interim Treaty Agreement Area
update. THLB factors are scaled by 1.028536 to 207,581 ha; 4,730 stands saturate.

The published AFLB is 2,504,089 ha, so **367,670.0 ha of NTHLB is removed** by a
documented proxy:

1. VRI non-productive codes first.
2. Non-tree BCLCS4 classes (`SL`, `TB`, `ST`, `HE`, `HG`) next.
3. The lowest site-index stands last.

This is an **aspatial productivity proxy**, not a mapped netdown. The result is
labelled `stand_level_calibrated_official_thlb`.

VRI attributes come from the 2025 Crown vegetated attribute table; **22 stands**
use the stratum-median site index.

This corrects the previous bridge AFLB of **4,977,203.558 ha**; the published TSR
AFLB is **2,504,089 ha**.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 106,033 VRI stands
- AFLB **2,504,089.0 ha**
- THLB **207,581.0 ha**
- NTHLB **2,296,508.0 ha**
- THLB share **8.29%**
- 33 AUs; 73 raw strata matched to 11 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **106,033**
- Fragments: **112,332**
- Managed area: **207,581 ha**
- NTHLB: **2,296,508 ha**
- Standing volume: **344,524,227.538 m³**
- 100-year harvest: **12,174,230.017 m³**
- Harvest target: **119,791 m³/yr**
- Max sustainable at 70% floor: **853,153.15 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2013 AAC rationale (`04tsra15.pdf`), land base contributing to timber harvesting.
- TSR 2013 data package (`04tsdp13.pdf`), Table 1 netdown.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa04_thlb.gdb`
  (`tsa_4_2015`, version 28, coarse mask).
- `tsr/tsa-04/metadata/tsa04_thlb_reconstructed.audit.json`
- `tsr/tsa-04/metadata/tsa04_thlb_reconstructed.benchmark.json`
- `tsa-04/provenance/vri_tsa04_crown_veg_attrs_summary.json`
- `tsa-04/provenance/model_universe_summary.json`
