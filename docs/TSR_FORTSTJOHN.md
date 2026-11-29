# TSA 40 TSR land base reconstruction

Fort St. John TSA reconstruction from the 2015 Discussion Paper Table 2, using
raw 2025 VRI stands with the fine 2017 official THLB layer and a calibrated
THLB scaling.

## Official benchmarks

- TSA boundary: **4,864,884 ha**
- Crown Forest Management Land Base: **2,757,161 ha**
- Timber harvesting land base: **1,020,817 ha**

## Reconstructed result

- GLB input: **4,864,884 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFMLB / AFLB: **2,757,161 ha**
- Reconstructed THLB: **1,020,817 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 32 steps (29 applied, 3 no-op milestones)

Every step's `net_removed_area_ha` matches the TSR marginal. Two explicit
reconciliation rows close the printed-table gaps:

- 36 ha to the CFMLB (sum of printed unique-area rows vs printed CFMLB).
- 27,620 ha to the THLB (sum of printed THLB netdowns vs printed THLB).

## Fine 2017 official layer with a 6.4% THLB overshoot

The official FAIB TSA 40 layer (`tsa40_thlb.gdb`, project `tsa_40_2017`,
version 20) is fine-grained:

- **146,290 polygons**, mean **1.17 parts**, maximum **3,810 parts**
- **2,791,544.4 ha AFLB**
- **1,086,286.8 ha THLB**
- 1.25% above the published AFLB
- 6.41% above the published THLB

The model uses **495,991 raw 2025 Crown vegetated VRI stands**
(**3,736,406.3 ha**):

| Metric | Value |
|---|---:|
| Raw VRI stands | 495,991 |
| Raw VRI footprint | 3,736,406.3 ha |
| VRI stands inside official footprint | 396,034 |
| VRI area inside official footprint | 2,768,839.5 ha |
| VRI centroid THLB | 1,091,909.5 ha |
| Lowest-productivity area trimmed | **11,678.5 ha** |
| THLB scale | **0.941550433** |
| Kept THLB before scaling | 1,084,187.3 ha |
| Final AFLB | **2,757,161.0 ha** |
| Final THLB | **1,020,817.0 ha** |
| NTHLB | **1,736,344.0 ha** |
| Distinct THLB factors | 30 |
| Saturated stands | 0 |
| NTHLB-only stands | 233,838 |
| Maximum THLB factor | **0.941550433** |

Inside the official footprint the official factor is used directly. The
centroid assignment covers 2,768,839.5 ha and **1,091,909.5 ha THLB**, 0.5%
above the layer's own 1,086,286.8 ha because VRI polygons straddle official
boundaries. The lowest-productivity **11,678.5 ha** are trimmed to the AFLB
target and the THLB pattern is scaled by **0.941550** to the exact
1,020,817-ha target. No stands saturate.

This is a **calibrated VRI/official overlay**, not a pure official overlay. It
corrects the previous bridge AFLB from **2,498,186.95 ha** to **2,757,161 ha**.
The official 2017 layer is 6.41% above the published THLB; the THLB is
calibrated down, not observed at the target total.

724 stands use the stratum-median site index. The FAIB THLB dataset is **Access
Only** and may be up to 15 years old; review the licence before redistribution.

## Rebuilt model universe

- 395,801 VRI stands
- AFLB **2,757,161.0 ha**
- THLB **1,020,817.0 ha**
- NTHLB **1,736,344.0 ha**
- THLB share **37.02%**
- 36 AUs; 257 raw strata matched to 12 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **395,801**
- Fragments: **557,764**
- Managed area: **1,020,817 ha**
- NTHLB: **1,736,344 ha**
- Standing volume: **757,118,642.065 m³**
- 100-year harvest: **211,550,968.712 m³**
- Harvest target: **2,115,000 m³/yr**
- Max sustainable at 70% floor: **4,362,131.611 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

The sampled block map uses area-proportional squares centred on the VRI stand
centroids.

## Sources

- TSR 2015 Discussion Paper Table 2, PDF page 9.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa40_thlb.gdb`
  (`tsa_40_2017`, version 20).
- `tsr/tsa-40/metadata/tsa40_thlb_reconstructed.audit.json`
- `tsr/tsa-40/metadata/tsa40_thlb_reconstructed.benchmark.json`
- `tsa-40/provenance/vri_tsa40_crown_veg_attrs_summary.json`
- `tsa-40/provenance/model_universe_summary.json`
