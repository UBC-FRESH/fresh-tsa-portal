# TSA 03 TSR land base reconstruction

Bulkley TSA reconstruction from the TSR AAC rationale aggregate land base,
using stand-level official THLB polygons with 2025 VRI attributes.

## Official benchmarks

- Total TSA area: **762,734 ha**
- Crown forest land base: **500,034 ha**
- Current timber harvesting land base: **283,510 ha**
- Long-term THLB: **274,970 ha**

## Reconstructed result

- GLB input: **762,734 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFLB / AFLB: **500,034 ha**
- Reconstructed current THLB: **283,510 ha**
- Delta: **0 ha (0.00%)**
- Long-term THLB reference: **274,970 ha**
- Execution mode: `reconstructed`; 7 steps (2 applied, 5 no-op/reference)
- Aggregate deductions: 262,700 ha to the CFLB; 216,524 ha to the current THLB.

The 8,540 ha future reduction to the 274,970 ha long-term THLB is retained as
a reference target, not applied to the current model.

## Calibrated official THLB polygon overlay

The official FAIB TSA 03 layer (`tsa03_thlb.gdb`, project `tsa_3_2013`,
version 48) is stand-level: **45,627 polygons**, no overlaps, and every
geometry area matches its attributes.

| Metric | Value |
|---|---:|
| Official polygons | 45,627 |
| Official AFLB | 528,309.368 ha |
| Official THLB | 304,571.623 ha |
| Area scale to published AFLB | 0.946479526 |
| THLB scale to published THLB | 0.930848374 |
| Final AFLB | 500,034.0 ha |
| Final THLB | 283,510.0 ha |
| NTHLB | 216,524.0 ha |
| Distinct THLB factors | 29,777 |
| Saturated polygons | 0 |
| Maximum THLB factor | 0.9835 |

The official layer carries **6.9% more THLB** and **5.4% more AFLB** than the
published TSR totals. Both are scaled down, so the per-polygon factors scale by
0.9835 and none saturate. This is a calibrated official-plus-VRI pattern, not a
pure official overlay.

VRI attributes (BEC zone, species, site index, age, opening indicator) come
from the 2025 Crown vegetated attribute table by nearest centroid (114,372
stands); **400 polygons** use the stratum-median site index.

The TSA 03 AU table has no `ESSF_BL` low-site curve, so **5,249 polygons
(134,506.78 ha)** are mapped from `ESSF_BL` L to `ESSF_BL` M. This is a
documented AU-availability fallback, not a site-index reclassification.

This corrects the previous bridge AFLB of **493,930.441 ha**; the published TSR
AFLB is **500,034 ha**.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 45,627 official THLB polygons
- AFLB **500,034.0 ha**
- THLB **283,510.0 ha**
- NTHLB **216,524.0 ha**
- THLB share **56.70%**
- 20 AUs; 61 raw strata matched to 7 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **45,627**
- Fragments: **84,864**
- Managed area: **283,510 ha**
- NTHLB: **216,524 ha**
- Standing volume: **187,612,719.106 m³**
- 100-year harvest: **83,426,861.164 m³**
- Harvest target: **833,268 m³/yr**
- Max sustainable at 70% floor: **1,394,211.718 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR AAC rationale (`03tsra14.pdf`), land base contributing to timber harvesting.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa03_thlb.gdb`
  (`tsa_3_2013`, version 48).
- `tsr/tsa-03/metadata/tsa03_thlb_reconstructed.audit.json`
- `tsr/tsa-03/metadata/tsa03_thlb_reconstructed.benchmark.json`
- `tsa-03/provenance/vri_tsa03_crown_veg_attrs_summary.json`
- `tsa-03/provenance/model_universe_summary.json`
