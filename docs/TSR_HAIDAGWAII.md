# TSA 25 TSR land base reconstruction

Haida Gwaii TSA reconstruction from the 2019/2020 AAC rationale, using the
model-derived official 1-ha THLB grid with nearest-centroid VRI attributes.

## Official benchmarks

- TSA 25 total area: **339,063 ha**
- TSA 25 Crown forest land base: **286,964 ha** (derived)
- TSA 25 current THLB: **91,091 ha**

## Reconstructed result

- GLB input: **339,063 ha** (reviewed TSA-boundary GLB)
- Reconstructed AFLB: **286,964 ha**
- Reconstructed current THLB: **91,091 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 52,099 ha to the AFLB; 195,873 ha to the current THLB.

The final rationale publishes the TSA 25 THLB (91,091 ha) and an HGMA-wide CFLB.
The TSA 25 CFLB milestone (286,964 ha) is derived from the 2019 data-package
sequential netdown. The 2019 data package showed a pre-revision TSA 25 THLB of
77,893 ha; the final revised value of 91,091 ha is used. The current AAC of
272,061 m³/yr is effective September 28, 2021.

## Model-derived 1-ha official THLB grid with sparse VRI attributes

The official FAIB TSA 25 layer (`tsa25_thlb.gdb`, project `tsa_25_2020`,
version 57) is a **model-derived 1-ha THLB grid**:

- **212,857 cells**
- **231,750.8 ha** total
- **88,098.7 ha THLB**
- No `aflb_ha` field
- Covers only **80.8%** of the published 286,964 ha AFLB

VRI coverage on Haida Gwaii is sparse: only **1,426 Crown vegetated stands**
covering **13,936.9 ha**. The grid cells are therefore the stand universe, with
VRI attributes assigned by nearest centroid.

| Metric | Value |
|---|---:|
| Grid cells | 212,857 |
| Grid area | 231,750.828 ha |
| Grid THLB | 88,098.700 ha |
| Area scale | 1.238243687 |
| THLB scale | 1.033965312 |
| Final AFLB | **286,964.0 ha** |
| Final THLB | **91,091.0 ha** |
| NTHLB | **195,873.0 ha** |
| Distinct THLB factors | 14,080 |
| Saturated cells | 0 |
| Maximum THLB factor | 0.7766 |
| VRI stands used for attributes | 1,426 |

The grid is a model product, not a survey stand layer. This is a **calibrated
official-grid model**, not a raw-VRI stand overlay. It corrects the previous
bridge AFLB of **834,256.65 ha**; the published TSR AFLB is **286,964 ha**.

47 cells use the stratum-median site index.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 212,857 grid cells
- AFLB **286,964.0 ha**
- THLB **91,091.0 ha**
- NTHLB **195,873.0 ha**
- THLB share **31.74%**
- 8 AUs; 6 raw strata matched to 3 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **212,857**
- Fragments: **425,714**
- Managed area: **91,091 ha**
- NTHLB: **195,873 ha**
- Standing volume: **198,278,634.144 m³**
- 100-year harvest: **27,420,912.771 m³**
- Harvest target: **272,061 m³/yr**
- Max sustainable at 70% floor: **887,997.464 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2019/2020 AAC rationale (`25ts20ra.pdf`), TSA 25 THLB and HGMA-wide CFLB.
- 2019 TSR data package (`25tsdp19.pdf`), sequential netdown.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa25_thlb.gdb`
  (`tsa_25_2020`, version 57, model-derived 1-ha grid).
- `tsr/tsa-25/metadata/tsa25_thlb_reconstructed.audit.json`
- `tsr/tsa-25/metadata/tsa25_thlb_reconstructed.benchmark.json`
- `tsa-25/provenance/vri_tsa25_crown_veg_attrs_summary.json`
- `tsa-25/provenance/model_universe_summary.json`
