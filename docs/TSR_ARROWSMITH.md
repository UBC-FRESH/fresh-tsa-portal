# TSA 38 TSR land base reconstruction

Arrowsmith TSA reconstruction from the 2018 AAC rationale effective land base,
using the model-derived official 1-ha THLB grid with nearest-centroid VRI
attributes.

## Official benchmarks

- Total TSA land area: **840,356 ha**
- Productive Crown forest management land base: **114,940 ha**
- Base-case THLB: **59,721 ha**
- Effective THLB after FNWL N2L exclusion: **54,444 ha**

## Reconstructed result

- GLB input: **840,356 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFMLB / AFLB: **114,940 ha**
- Reconstructed base-case THLB: **59,721 ha**
- Reconstructed effective THLB: **54,444 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 7 steps (3 applied, 4 no-op milestones)
- Deductions: 725,416 ha to the CFMLB; 55,219 ha to the base-case THLB; 5,277 ha FNWL N2L exclusion to the effective THLB.

The base-case THLB was 59,721 ha. The post-data-package First Nations
Woodlot Licence N2L exclusion at Rosewall Creek (5,277 ha) yields the effective
THLB of 54,444 ha used here. The rationale notes a six percent overestimate in
base-case timber supply from area-based tenure timing; that is a harvest-level
consideration, not an area adjustment.

## Model-derived official 1-ha THLB grid

The official FAIB TSA 38 layer (`tsa38_thlb.gdb`, project `tsa_38_2016`,
version 19) is a **model-derived 1-ha grid**:

- **114,940 polygons**, exactly **1 ha** each
- **114,940 ha AFLB**
- **64,765.9 ha THLB**
- 18.95% above the 54,444-ha effective target
- A model product, not a survey stand layer
- Vintage-mismatched: 2016 spatial layer against the 2015/2018 effective target

The published effective THLB is 54,444 ha after the 5,277-ha FNWL N2L exclusion
from the 59,721-ha base case, so the grid keeps AFLB at 114,940 ha and scales
THLB by **0.840627**:

| Metric | Value |
|---|---:|
| Grid cells | 114,940 |
| Cell area | 1.0 ha |
| AFLB | **114,940.0 ha** |
| Source THLB | 64,765.9 ha |
| Effective THLB target | **54,444.0 ha** |
| THLB scale | **0.840627107** |
| NTHLB | **60,496.0 ha** |
| Distinct THLB factors | 106 |
| Maximum THLB factor | 0.8406 |
| Saturated cells | 0 |
| NTHLB-only cells | 43,168 |
| VRI stands available | 74,448 |
| VRI footprint | 757,404.7 ha |
| Cells using stratum-median site index | 8,137 |

VRI attributes come from 74,448 Crown vegetated stands inside the TSA boundary,
matched by nearest centroid. This is an attribute assignment, not a per-polygon
VRI overlay.

The result is a **calibrated official-grid model**, not a raw-VRI stand overlay.
It corrects the previous bridge AFLB from **768,408.37 ha** to **114,940 ha**.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 114,940 grid cells
- AFLB **114,940.0 ha**
- THLB **54,444.0 ha**
- NTHLB **60,496.0 ha**
- THLB share **47.37%**
- 21 AUs; 29 raw strata matched to 7 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **114,940**
- Fragments: **186,712**
- Managed area: **54,444 ha**
- NTHLB: **60,496 ha**
- Standing volume: **84,950,945.475 m³**
- 100-year harvest: **27,301,911.869 m³**
- Harvest target: **272,911 m³/yr**
- Max sustainable at 70% floor: **669,081.694 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

The sampled block map uses area-proportional squares centred on the 1-ha grid
cell centroids.

## Sources

- TSR 2015 AAC rationale (`38tsra2018_signed.pdf`), land base contributing to
  timber harvesting.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa38_thlb.gdb`
  (`tsa_38_2016`, version 19, model-derived 1-ha grid).
- `tsr/tsa-38/metadata/tsa38_thlb_reconstructed.audit.json`
- `tsr/tsa-38/metadata/tsa38_thlb_reconstructed.benchmark.json`
- `tsa-38/provenance/vri_tsa38_crown_veg_attrs_summary.json`
- `tsa-38/provenance/model_universe_summary.json`
