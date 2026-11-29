# TSA 30 TSR land base reconstruction

Fraser TSA reconstruction from the 2013 discussion-paper Table 1 netdown, using
a raw 2025 VRI stand universe with the partly dissolved 2015 official THLB layer.

## Official benchmarks

- TSA gross area: **1,423,038 ha**
- Crown forest land in TSA: **816,847 ha**
- Managed forest land base in TSA: **631,310 ha**
- Current timber harvesting land base: **250,405 ha**

## Reconstructed result

- GLB input: **1,423,038 ha**
- Reconstructed AFLB: **816,847 ha**
- Reconstructed LHLB: **631,310 ha**
- Reconstructed THLB: **250,405 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 7 steps (3 applied, 4 no-op/reference)
- Aggregate deductions: 606,191 ha to the AFLB; 566,442 ha to the current THLB.

The TSR gross area is 1,423,038 ha; the administrative FADM boundary in this
instance is larger because it includes the post-TSR Chilliwack-Yale Supply
Block. The published parks removal is 185,536 ha, but the published cumulative
managed forest land base is 631,310 ha; the 1-ha rounding difference is
reconciled in the recipe.

## Partly dissolved 2015 official THLB layer and VRI stand universe

The official FAIB TSA 30 layer (`tsa30_thlb.gdb`, project `tsa_30_2015`,
version 38) is partly dissolved:

- **2,688 polygons**, mean **55 parts**
- One **160,375-ha THLB feature**
- **845,652.6 ha AFLB**
- **252,921.7 ha THLB**
- 3.5% above the published AFLB
- 1.0% above the THLB target

The model uses the **95,702 raw 2025 Crown vegetated VRI stands** inside the TSA
boundary (**942,419.7 ha**) as the stand universe:

| Metric | Value |
|---|---:|
| Raw VRI stands | 95,702 |
| Raw VRI footprint | 942,419.7 ha |
| VRI stands inside official footprint | 71,607 |
| VRI area inside official footprint | 685,081.4 ha |
| VRI THLB inside official footprint | 238,393.4 ha |
| VRI stands outside official footprint | 24,084 |
| Outside area after trim | **131,765.6 ha** |
| Outside residual factor | **0.091159212** |
| Lowest-productivity area trimmed | **125,576.8 ha** |
| Final AFLB | **816,847.0 ha** |
| Final THLB | **250,405.0 ha** |
| NTHLB | **566,442.0 ha** |
| Distinct THLB factors | 1,164 |
| Saturated stands | 22,947 |
| NTHLB-only stands | 44,217 |
| Maximum THLB factor | 1.0 |

Inside the official footprint the official factor is used directly. Outside it,
the 131,765.6-ha remainder is selected from the highest-productivity stands and
receives a **0.091159 residual**. The published AFLB is reached by trimming
125,576.8 ha of the lowest-productivity outside stands.

This is a **calibrated official-plus-VRI pattern**, not a pure official overlay.
It corrects the previous bridge AFLB from **868,302.653 ha** to **816,847 ha**.

22,947 official THLB stands saturate at 1.0; 262 stands use the stratum-median
site index.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 85,512 VRI stands
- AFLB **816,847.0 ha**
- THLB **250,405.0 ha**
- NTHLB **566,442.0 ha**
- THLB share **30.66%**
- 48 AUs; 102 raw strata matched to 16 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **85,512**
- Fragments: **103,860**
- Managed area: **250,405 ha**
- NTHLB: **566,442 ha**
- Standing volume: **337,060,804.882 m³**
- 100-year harvest: **122,284,261.367 m³**
- Harvest target: **1,220,808 m³/yr**
- Max sustainable at 70% floor: **2,213,045.751 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

The sampled block map uses area-proportional squares centred on the VRI stand
centroids.

## Sources

- TSR 2013 discussion paper Table 1 (`30ts13dp.pdf`), land-base netdown.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa30_thlb.gdb`
  (`tsa_30_2015`, version 38, partly dissolved).
- `tsr/tsa-30/metadata/tsa30_thlb_reconstructed.audit.json`
- `tsr/tsa-30/metadata/tsa30_thlb_reconstructed.benchmark.json`
- `tsa-30/provenance/vri_tsa30_crown_veg_attrs_summary.json`
- `tsa-30/provenance/model_universe_summary.json`
