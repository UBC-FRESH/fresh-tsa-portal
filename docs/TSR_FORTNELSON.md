# TSA 08 TSR land base reconstruction

Fort Nelson TSA reconstruction from the 2006 AAC rationale aggregate land base,
using a raw 2025 VRI stand universe with the partial 2022 official THLB grid.

## Official benchmarks

- TSA boundary: **9,860,869 ha**
- Productive Crown forested land base: **5,741,212 ha**
- Current timber harvesting land base: **1,432,269 ha**

The 2016 data package does not publish a final THLB aggregate. The 2006 AAC
determination is the latest complete official cycle with a published THLB.

## Reconstructed result

- GLB input: **9,860,869 ha** (reviewed TSA-boundary GLB)
- Reconstructed productive Crown forest / AFLB: **5,741,212 ha**
- Reconstructed THLB: **1,432,269 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 4,119,657 ha to the productive Crown forest land base; 4,308,943 ha to THLB.

The TSR does not publish a complete net-area table for each factor, so the
recipe uses the rationale’s published productive Crown forest and THLB
milestones with explicit aggregate deductions.

## Partial 2022 official THLB grid and VRI stand universe

The official FAIB TSA 08 layer (`tsa08_thlb.gdb`, project `tsa_8_2022`,
version 58) is a **partial 2022 THLB-factor grid**:

- 266,147 one-hectare cells
- 719,534 ha gross
- **630,562.836 ha THLB**
- No `aflb_ha` field
- Covers only **44%** of the published 1,432,269-ha THLB

It is a partial and vintage-mismatched update of the 2006 determination, so it
cannot be used as a complete spatial overlay.

The model uses the **615,617 raw 2025 Crown vegetated VRI stands** inside the
reviewed TSA boundary (**5,992,741.4 ha**) as the stand universe:

| Metric | Value |
|---|---:|
| Raw VRI stands | 615,617 |
| Raw VRI footprint | 5,992,741.4 ha |
| VRI stands inside official grid | 81,564 |
| VRI area inside official grid | 708,177.1 ha |
| VRI THLB inside official grid | 621,797.4 ha |
| VRI stands outside official grid | 534,040 |
| Outside area after trim | 5,033,034.9 ha |
| Residual factor outside | 0.161030388 |
| Outside THLB | 810,471.6 ha |
| Lowest-productivity area trimmed | **251,530.4 ha** |
| Final AFLB | **5,741,212.0 ha** |
| Final THLB | **1,432,269.0 ha** |
| NTHLB | **4,308,943.0 ha** |
| Distinct THLB factors | 557 |
| Saturated stands | 0 |

Inside the official footprint the 2022 factor is used directly. Outside it, the
remaining published THLB is allocated as a **uniform 0.161030 residual factor**.
The published AFLB is reached by trimming 251,530.4 ha of the lowest-productivity
outside stands (non-productive codes, non-tree BCLCS4 classes, then lowest site
index). This is a **calibrated partial official overlay plus a residual**, not a
complete current official spatial THLB.

No THLB factors saturate (maximum 0.9068). 276 stands use the stratum-median
site index.

This corrects the previous bridge AFLB of **4,342,601.077 ha**; the published
TSR AFLB is **5,741,212 ha**.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 565,942 VRI stands
- AFLB **5,741,212.0 ha**
- THLB **1,432,269.0 ha**
- NTHLB **4,308,943.0 ha**
- THLB share **24.95%**
- 27 AUs; 36 raw strata matched to 9 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **565,942**
- Fragments: **1,131,884**
- Managed area: **1,432,269 ha**
- NTHLB: **4,308,943 ha**
- Standing volume: **787,708,545.631 m³**
- 100-year harvest: **258,281,208.646 m³**
- Harvest target: **2,582,350 m³/yr**
- Max sustainable at 70% floor: **2,694,961.691 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

The sampled block map uses area-proportional squares centred on the VRI stand
centroids. The model universe itself stores the stand area and attributes; the
squares are an indicative visual proxy.

## Sources

- TSR 2006 AAC rationale (`08ts06ra.pdf`), land base contributing to timber harvesting.
- TSR 2016 data package (`08tsdp_17.pdf`) for the current factor definitions.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa08_thlb.gdb`
  (`tsa_8_2022`, version 58, partial grid).
- `tsr/tsa-08/metadata/tsa08_thlb_reconstructed.audit.json`
- `tsr/tsa-08/metadata/tsa08_thlb_reconstructed.benchmark.json`
- `tsa-08/provenance/vri_tsa08_crown_veg_attrs_summary.json`
- `tsa-08/provenance/model_universe_summary.json`
