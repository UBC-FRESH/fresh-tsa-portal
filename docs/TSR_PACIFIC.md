# TSA 44 TSR land base reconstruction

Pacific TSA reconstruction from the 2016 full-TSA analysis, with the 2017
non-GBR determination, using the official THLB polygons with AFLB scaling.

## Official benchmarks

- Total Pacific TSA area: **698,041 ha**
- Crown forested land base: **393,559 ha**
- Full-TSA analysis THLB: **102,187 ha**
- Future THLB: **101,218 ha** (reference only)
- 2017 final non-GBR THLB: **90,622 ha** (subset)

## Reconstructed result

- GLB input: **698,041 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFLB / AFLB: **393,559 ha**
- Reconstructed full-TSA THLB: **102,187 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 7 steps (2 applied, 5 no-op/reference)
- Aggregate deductions: 304,482 ha to the CFLB; 291,372 ha to the full-TSA THLB.

The 2017 final rationale determined only the non-GBR part of the Pacific TSA:
total 641,436 ha, THLB 90,622 ha. The GBR part has its AAC set by regulation and
no published TSR THLB. The full-TSA 2016 analysis value of 102,187 ha is used so
the reconstruction matches the full instance scope; the 90,622 ha non-GBR final
subset is flagged.

## Official THLB polygon stand universe with AFLB scaling

The official FAIB TSA 44 THLB layer (`tsa44_thlb.gdb`, project `tsa_44_2017`,
version 15) covers the TSR analysis area with **46,933 polygons**:

- Official polygon AFLB: **399,120.329 ha**
- Official polygon THLB: **102,177.545 ha**
- Area scale to published AFLB: **0.986066035**
- THLB scale to published THLB: **1.000092537**
- Final AFLB: **393,559.0 ha**
- Final THLB: **102,187.0 ha**
- NTHLB: **291,372.0 ha**
- Distinct THLB factors: **34,047**
- Saturated polygons: **0**

The official layer's AFLB is 5,561 ha above the published TSR AFLB, so polygon
areas are scaled down while THLB is held exact. The result is
**official-plus-calibrated**, not a pure official overlay. VRI attributes come
from the 2025 Crown vegetated attribute table by nearest centroid (1,042,218
stands); **322 polygons** use the stratum-median site index.

This corrects the previous bridge AFLB of **382,500.266 ha**; the published TSR
AFLB is **393,559 ha**.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 46,933 polygons
- AFLB **393,559.0 ha**
- THLB **102,187.0 ha**
- NTHLB **291,372.0 ha**
- THLB share **25.96%**
- 24 AUs; 37 raw strata matched to 8 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **46,933**
- Fragments: **92,954**
- Managed area: **102,187 ha**
- NTHLB: **291,372 ha**
- Standing volume: **143,115,513.128 m³**
- 100-year harvest: **85,738,432.248 m³**
- Harvest target: **845,286 m³/yr**
- Max sustainable at 70% floor: **1,022,030.897 m³/yr**
- `target_capped`: **false** — the new spatial model supports the current AAC
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2016 Pacific data package (`Pacific_TSA_Info_Package_Final.pdf`), Table 9 full-TSA netdown.
- TSR 2017 AAC rationale (`44tsra_2017.pdf`), non-GBR final THLB 90,622 ha.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa44_thlb.gdb` (`tsa_44_2017`).
- `tsr/tsa-44/metadata/tsa44_thlb_reconstructed.audit.json`
- `tsr/tsa-44/metadata/tsa44_thlb_reconstructed.benchmark.json`
- `tsa-44/provenance/vri_tsa44_crown_veg_attrs_summary.json`
- `tsa-44/provenance/model_universe_summary.json`
