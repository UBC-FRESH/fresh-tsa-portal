# TSA 09 TSR land base reconstruction

Invermere TSA reconstruction from the 2017 AAC rationale, using the official
THLB polygons as the stand universe.

## Official benchmarks

- Total TSA area: **1,315,602 ha**
- Crown forest management land base: **577,095 ha**
- Current timber harvesting land base: **195,616 ha**

## Reconstructed result

- GLB input: **1,315,602 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFMLB / AFLB: **577,095 ha**
- Reconstructed current THLB: **195,616 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 738,507 ha to the CFMLB; 381,479 ha to the current THLB.

The current THLB is about 16 percent smaller than the 2005 review, mainly due
to inoperability, terrain, wildlife habitat areas, and problem forest types. The
rationale notes 3,046 ha of private managed forest land was incorrectly included
in the THLB; the published base case is retained with that caveat.

The 2022 AAC of 424,800 m³/yr is the second tier of the same 2017 determination.

## Official THLB polygon stand universe with small scaling

The official FAIB TSA 09 THLB layer (`tsa09_thlb.gdb`, project `tsa_9_2016`,
version 40) covers the TSR analysis area with **204,401 polygons**:

- Official polygon AFLB: **577,004.273 ha**
- Official polygon THLB: **195,613.866 ha**
- Area scale to published AFLB: **1.000157238**
- THLB scale to published THLB: **1.000010909**
- Final AFLB: **577,095.0 ha**
- Final THLB: **195,616.0 ha**
- NTHLB: **381,479.0 ha**
- Distinct THLB factors: **59,332**
- Saturated polygons: **0**

The official layer is very close to the published totals; both are scaled by
less than 0.02%. VRI attributes (BEC zone, species, site index, age, opening
indicator) come from the 2025 Crown vegetated attribute table by nearest
centroid (123,129 stands); **2,193 polygons** use the stratum-median site index.

This corrects the previous bridge AFLB of **579,740.014 ha**; the published TSR
AFLB is **577,095 ha**.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 204,401 polygons
- AFLB **577,095.0 ha**
- THLB **195,616.0 ha**
- NTHLB **381,479.0 ha**
- THLB share **33.90%**
- 39 AUs; 73 raw strata matched to 13 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **204,401**
- Fragments: **306,911**
- Managed area: **195,616 ha**
- NTHLB: **381,479 ha**
- Standing volume: **126,908,027.915 m³**
- 100-year harvest: **42,516,968.74 m³**
- Harvest target: **424,800 m³/yr**
- Max sustainable at 70% floor: **967,724.481 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2017 AAC rationale (`09ts2017ra.pdf`), land base contributing to timber harvesting.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa09_thlb.gdb` (`tsa_9_2016`).
- `tsr/tsa-09/metadata/tsa09_thlb_reconstructed.audit.json`
- `tsr/tsa-09/metadata/tsa09_thlb_reconstructed.benchmark.json`
- `tsa-09/provenance/vri_tsa09_crown_veg_attrs_summary.json`
- `tsa-09/provenance/model_universe_summary.json`
