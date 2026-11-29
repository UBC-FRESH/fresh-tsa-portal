# TSA 17 TSR land base reconstruction

Robson Valley TSA reconstruction from the 2014 AAC rationale base case, using
stand-level official THLB polygons with 2025 VRI attributes.

## Official benchmarks

- Total area within outer boundary: **1,458,588 ha**
- Crown forest management land base: **462,280 ha**
- Base case THLB: **132,497 ha**

## Reconstructed result

- GLB input: **1,458,588 ha** (reviewed TSA-boundary GLB)
- Reconstructed AFLB: **462,280 ha**
- Reconstructed THLB: **132,497 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 996,308 ha to the AFLB; 329,783 ha to the current THLB.

The 2013 discussion paper showed a pre-decision THLB of 139,154 ha; the final
rationale base case of 132,497 ha is used. The rationale notes the base case may
underestimate THLB by about four percent after considering stand-level retention
and other factors.

## Calibrated official THLB polygon overlay

The official FAIB TSA 17 layer (`tsa17_thlb.gdb`, TSR2014, version 47) is
stand-level: **35,531 single polygons**, no overlaps.

Its fields are:

- `area_ha` = gross polygon area: **1,180,377.9 ha**
- `aflb_ha` = analysis forest land base: **470,496.4 ha**
- `thlb_area_ha` = THLB: **135,721.8 ha**

The `thlb_fact` field is inconsistent with the `thlb_area_ha / aflb_ha` ratio for
some polygons, so the model uses `thlb_area_ha`.

| Metric | Value |
|---|---:|
| Official polygons | 35,531 |
| Official AFLB | 470,496.421 ha |
| Official THLB | 135,721.800 ha |
| Area scale | 0.982536699 |
| THLB scale | 0.976239635 |
| Final AFLB | **462,280.0 ha** |
| Final THLB | **132,497.0 ha** |
| NTHLB | **329,783.0 ha** |
| Distinct THLB factors | 4,794 |
| Saturated polygons | 0 |
| NTHLB-only polygons | 18,859 |
| Maximum THLB factor | 0.9936 |

The official AFLB is **1.78% above** the published target and the THLB is
**2.43% above** target; both are scaled down without saturation. VRI attributes
come from 110,685 Crown vegetated stands by nearest centroid; **125 polygons**
use the stratum-median site index.

This is a **calibrated official-plus-VRI pattern**, not a pure official overlay.
It corrects the previous bridge AFLB of **528,378.436 ha**; the published TSR
AFLB is **462,280 ha**.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 35,531 official THLB polygons
- AFLB **462,280.0 ha**
- THLB **132,497.0 ha**
- NTHLB **329,783.0 ha**
- THLB share **28.66%**
- 24 AUs; 58 raw strata matched to 8 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **35,531**
- Fragments: **52,203**
- Managed area: **132,497 ha**
- NTHLB: **329,783 ha**
- Standing volume: **144,381,286.898 m³**
- 100-year harvest: **33,919,583.082 m³**
- Harvest target: **337,574 m³/yr**
- Max sustainable at 70% floor: **648,459.412 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2014 AAC rationale (`17ts14ra.pdf`), land base contributing to timber harvesting.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa17_thlb.gdb` (TSR2014, version 47).
- `tsr/tsa-17/metadata/tsa17_thlb_reconstructed.audit.json`
- `tsr/tsa-17/metadata/tsa17_thlb_reconstructed.benchmark.json`
- `tsa-17/provenance/vri_tsa17_crown_veg_attrs_summary.json`
- `tsa-17/provenance/model_universe_summary.json`
