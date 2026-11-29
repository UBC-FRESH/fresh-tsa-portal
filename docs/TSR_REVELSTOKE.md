# TSA 27 TSR land base reconstruction

Revelstoke TSA reconstruction from the 2022 Table 14, using the official 2009
THLB polygons with nearest-centroid VRI attributes.

## Official benchmarks

- Gross land base: **758,502 ha** (2022 Table 14)
- Analysis forest land base: **216,217 ha**
- Total legally harvestable land base: **137,726 ha**
- Timber harvesting land base (preliminary): **51,454 ha**

## Reconstructed result

- GLB input: **758,502 ha**
- Reconstructed AFLB: **216,217 ha**
- Reconstructed current THLB: **51,454 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 13 steps (8 applied, 5 no-op/reference)
- Aggregate deductions: 542,285 ha to the AFLB; 164,763 ha to the current THLB.

The 2022 Table 14 THLB is preliminary; future reductions below it are TBD in the
TSR.

## Calibrated 2009 official THLB polygons with VRI attributes

The official FAIB TSA 27 layer (`tsa27_thlb.gdb`, project `tsa_27_2009`,
version 35) is a binary 2009 THLB surface:

- **8,144 single polygons**
- **236,125.5 ha AFLB**
- **57,907.5 ha THLB**
- 9.2% above the 2022 Table 14 AFLB
- 12.5% above the 2022 Table 14 THLB

| Metric | Value |
|---|---:|
| Official polygons | 8,144 |
| Official AFLB | 236,125.498 ha |
| Official THLB | 57,907.547 ha |
| Area scale | 0.915686792 |
| THLB scale | 0.888554306 |
| Final AFLB | **216,217.0 ha** |
| Final THLB | **51,454.0 ha** |
| NTHLB | **164,763.0 ha** |
| Distinct THLB factors | 5 |
| Saturated polygons | 0 |
| NTHLB-only polygons | 4,408 |
| Maximum THLB factor | 0.97037 |

The surface is binary, so the model has only 5 distinct THLB factors (0 and
0.97037). VRI attributes come from the existing **53,380-stand** TSA 27 checkpoint
by nearest centroid; **238 polygons** use the stratum-median site index.

This is a **calibrated official-plus-VRI pattern**, not a pure official overlay.
The 2009 spatial layer is vintage-mismatched against the 2022 Table 14 target. It
replaces the old uniform **0.237974** VRI bridge and preserves the official
binary THLB pattern.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 8,144 official THLB polygons
- AFLB **216,217.0 ha**
- THLB **51,454.0 ha**
- NTHLB **164,763.0 ha**
- THLB share **23.80%**
- 21 AUs; 25 raw strata matched to 7 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **8,144**
- Fragments: **11,880**
- Managed area: **51,454 ha**
- NTHLB: **164,763 ha**
- Standing volume: **67,650,990.392 m³**
- 100-year harvest: **26,300,773.170 m³**
- Harvest target: **225,000 m³/yr**
- Max sustainable at 70% floor: **455,483.887 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2022 Table 14 prepared land-base table (`tsa27_thlb_netdown_table14_2022.csv`).
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa27_thlb.gdb`
  (`tsa_27_2009`, version 35, binary surface).
- `tsr/tsa-27/metadata/tsa27_thlb_reconstructed.audit.json`
- `tsr/tsa-27/metadata/tsa27_thlb_reconstructed.benchmark.json`
- `tsa-27/provenance/model_universe_summary.json`
