# TSA 11 TSR land base reconstruction

Kamloops TSA reconstruction from the 2015 discussion-paper land base
classification, using the official THLB polygons with AFLB scaling.

## Official benchmarks

- Total TSA area: **2,769,436 ha**
- Total Crown managed forest land base: **1,686,363 ha**
- Current timber harvesting land base: **931,373 ha**
- 2016 AAC rationale base-case THLB: about **931,000 ha**

## Reconstructed result

- GLB input: **2,769,436 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFMLB / AFLB: **1,686,363 ha**
- Reconstructed current THLB: **931,373 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 1,083,073 ha to the CFMLB; 754,990 ha to the current THLB.

Table 1 reports overlapping category areas rather than a sequential netdown, so
the recipe applies the published aggregate differences instead of summing the
individual factor rows.

## Official THLB polygon stand universe with AFLB scaling

The official FAIB TSA 11 THLB layer (`tsa11_thlb.gdb`, project `tsa_11_2016`,
version 37) covers the TSR analysis area with **183,081 polygons**:

- Official polygon AFLB: **1,602,328.042 ha**
- Official polygon THLB: **931,373.805 ha**
- Area scale to published AFLB: **1.052445539**
- THLB scale to published THLB: **0.999999136**
- Final AFLB: **1,686,363.0 ha**
- Final THLB: **931,373.0 ha**
- NTHLB: **754,990.0 ha**
- Distinct THLB factors: **90,231**
- Saturated polygons: **0**

The official layer's AFLB is 84,035 ha below the published TSR AFLB, so polygon
areas are scaled up while THLB is held exact. This adds non-THLB area and gives
a THLB share of 55.23%, versus the official layer's 58.13%. The result is
**official-plus-calibrated**, not a pure official overlay.

VRI attributes (BEC zone, species, site index, age, opening indicator) come
from the 2025 Crown vegetated VRI attribute table by nearest centroid (444,799
stands); **1,981 polygons** use the stratum-median site index.

This corrects the previous bridge AFLB of **1,422,150.159 ha**; the published
TSR AFLB is **1,686,363 ha**.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 183,081 polygons
- AFLB **1,686,363.0 ha**
- THLB **931,373.0 ha**
- NTHLB **754,990.0 ha**
- THLB share **55.23%**
- 60 AUs; 110 raw strata matched to 20 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **183,081**
- Fragments: **330,575**
- Managed area: **931,373 ha**
- NTHLB: **754,990 ha**
- Standing volume: **522,311,084.845 m³**
- 100-year harvest: **210,463,784.753 m³**
- Harvest target: **2,100,000 m³/yr**
- Max sustainable at 70% floor: **5,097,200.436 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2014 discussion paper (`11tspdp15_final.pdf`), Table 1 land base classification.
- TSR 2016 AAC rationale (`11tsra2016_2.pdf`), land base contributing to timber harvesting.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa11_thlb.gdb` (`tsa_11_2016`).
- `tsr/tsa-11/metadata/tsa11_thlb_reconstructed.audit.json`
- `tsr/tsa-11/metadata/tsa11_thlb_reconstructed.benchmark.json`
- `tsa-11/provenance/vri_tsa11_crown_veg_attrs_summary.json`
- `tsa-11/provenance/model_universe_summary.json`
