# TSA 18 TSR land base reconstruction

Merritt TSA reconstruction from the 2015 AAC rationale, using a raw 2025 VRI
stand universe with the binary 2015 official THLB mask.

## Official benchmarks

- Total TSA area: **1,131,178 ha**
- Crown forest land base: **805,857 ha**
- Current THLB: **592,687 ha**
- Future THLB: **546,194 ha** (reference only)

## Reconstructed result

- GLB input: **1,131,178 ha** (reviewed TSA-boundary GLB)
- Reconstructed AFLB: **805,857 ha**
- Reconstructed current THLB: **592,687 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 7 steps (2 applied, 5 no-op/reference)
- Aggregate deductions: 325,321 ha to the AFLB; 213,170 ha to the current THLB.

The 2016 determination set a two-tier AAC: **1,500,000 m³/yr for 2016–2021** and
**1,200,000 m³/yr from March 30, 2021**. The future THLB of 546,194 ha is a
reference only, not applied to the current model.

## Binary 2015 official THLB mask and VRI stand universe

The official FAIB TSA 18 layer (`tsa18_thlb.gdb`, project `tsa_18_2015`,
version 34) is a **binary THLB mask**:

- **55,492 polygons** covering **806,058 ha** AFLB
- **5,476 THLB polygons** carrying **557,813 ha** at factor 1
- **50,016 NTHLB polygons** covering **248,245 ha**
- The THLB polygons are large dissolved blocks (135,740, 101,520, 43,581, … ha)

The official AFLB is **0.025% above** the published 805,857 ha, but the official
THLB is **5.88% below** the 592,687-ha target. It cannot be used directly as a
stand universe.

The model uses the **90,680 raw 2025 Crown vegetated VRI stands** inside the
official AFLB (**807,093.5 ha**) as the stand universe:

| Metric | Value |
|---|---:|
| VRI stands inside official AFLB | 90,680 |
| VRI area inside official AFLB | 807,093.5 ha |
| Official THLB area in VRI | 560,223.0 ha |
| Official NTHLB area in VRI | 246,870.5 ha |
| Lowest-productivity NTHLB edge trimmed | **1,238.4 ha** |
| Target NTHLB area | 245,634.0 ha |
| NTHLB residual factor | **0.132164114** |
| Final AFLB | **805,857.0 ha** |
| Final THLB | **592,687.0 ha** |
| NTHLB | **213,170.0 ha** |
| Distinct THLB factors | 2 |
| Saturated stands | 60,479 |

Inside the official mask, THLB stands carry factor 1 and NTHLB stands receive a
**uniform 0.132164 residual** to reach the published THLB. The published AFLB is
reached by trimming 1,238.4 ha of the lowest-productivity NTHLB edge.

This is a **calibrated official-plus-VRI pattern with a binary THLB mask**, not a
pure official overlay. 60,479 THLB stands saturate at 1.0; there are only two
distinct THLB factors. 1,179 stands use the stratum-median site index.

This corrects the previous bridge AFLB of **681,453.367 ha**; the published TSR
AFLB is **805,857 ha**.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 90,680 VRI stands
- AFLB **805,857.0 ha**
- THLB **592,687.0 ha**
- NTHLB **213,170.0 ha**
- THLB share **73.55%**
- 24 AUs; 69 raw strata matched to 8 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **90,680**
- Fragments: **120,881**
- Managed area: **592,687 ha**
- NTHLB: **213,170 ha**
- Standing volume: **238,722,533.131 m³**
- 100-year harvest: **120,142,043.738 m³**
- Harvest target: **1,200,000 m³/yr**
- Max sustainable at 70% floor: **2,938,762.235 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

The sampled block map uses area-proportional squares centred on the VRI stand
centroids.

## Sources

- TSR 2015 AAC rationale (`18ts15ra.pdf`), land base contributing to timber harvesting.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa18_thlb.gdb`
  (`tsa_18_2015`, version 34, binary mask).
- `tsr/tsa-18/metadata/tsa18_thlb_reconstructed.audit.json`
- `tsr/tsa-18/metadata/tsa18_thlb_reconstructed.benchmark.json`
- `tsa-18/provenance/vri_tsa18_crown_veg_attrs_summary.json`
- `tsa-18/provenance/model_universe_summary.json`
