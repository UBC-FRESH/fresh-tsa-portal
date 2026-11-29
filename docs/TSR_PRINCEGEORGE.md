# TSA 24 TSR land base reconstruction

Prince George TSA reconstruction from the 2015 Discussion Paper Table 3, with a
calibrated official 2017 spatial THLB pattern.

## Official benchmarks

- Gross Timber Supply Area: **7,965,496 ha**
- Crown Forest Management Land Base: **5,096,789 ha**
- Management Land Base / AFLB: **4,762,224 ha**
- Current THLB: **3,070,301 ha**

The 2017 AAC rationale also uses **3,070,301 ha** in the base case and notes
that five post-2015 area-based tenures were not reflected in the netdown,
reducing THLB by 72,720 ha (2.3%).

## Reconstructed result

- GLB input: **7,965,496 ha** (TSA-boundary GLB)
- Reconstructed CFMLB: **5,096,789 ha**
- Reconstructed Management Land Base / AFLB: **4,762,224 ha**
- Reconstructed THLB: **3,070,301 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 17 steps (12 applied, 5 no-op milestones)

Every step's `net_removed_area_ha` matches the TSR marginal. Two rows are
reconciled by 1 ha each to the printed subtotals: agricultural/settlement
52,356 ha vs 52,357 printed, and WTP/riparian 328,595 ha vs 328,594 printed.

## Calibrated spatial overlay

The official FAIB provincial THLB compilation (`tsa24_thlb.gdb`, project
`tsa_24_2017`, 100 m/1 ha grid) was aggregated to 25-ha blocks and calibrated to
the base-case totals:

- Official 2017 THLB: **2,724,750.629 ha**
- Official 2017 AFLB: **4,988,399.478 ha**
- Calibration THLB factor: **1.126819**
- Calibration AFLB factor: **0.954660**
- Final THLB: **3,070,301.00 ha**
- Final AFLB: **4,762,224.00 ha**
- Blocks: **246,553**
- Distinct per-block THLB factors: **15,929**
- Blocks with THLB: **172,287**

Block attributes (AU, age, origin, silv state) come from the nearest raw-VRI
stand centroid (median 151 m, p95 331 m, max 1,835 m).

This is a **calibrated, vintage-mismatched derived layer**, not an official 2015
or 2025 spatial TSR overlay. The official 2017 layer is 345,550.371 ha (11.25%)
below the base-case THLB; the calibration preserves the 2017 spatial pattern but
not the official layer's total. The FAIB dataset is **Access Only** and may be
up to 15 years old.

## Rebuilt model universe

- 246,553 blocks at 25 ha
- AFLB **4,762,224 ha**
- THLB **3,070,301 ha**
- NTHLB **1,691,923 ha**
- THLB share **64.47%**
- 27 AUs; 83 raw strata matched to 9 AU strata
- 10,623 blocks with missing site index filled with the stratum median
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **3,070,301 ha**
- NTHLB: **1,691,923 ha**
- 100-year harvest: **691,783,027.305 m³**
- Harvest target: **6,917,231 m³/yr**
- Max sustainable at 70% inventory floor: **11,648,017.277 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2015 Discussion Paper Table 3, PDF page 11.
- TSR 2017 AAC Rationale, PDF pp. 17–18 (base-case THLB 3,070,301 ha;
  post-2015 area-based tenure removals).
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa24_thlb.gdb` (`tsa_24_2017`).
- `tsr/tsa-24/metadata/tsa24_thlb_reconstructed.audit.json`
- `tsr/tsa-24/metadata/tsa24_thlb_reconstructed.benchmark.json`
- `tsa-24/provenance/tsa24_grid_blocks_summary.json`
- `tsa-24/provenance/model_universe_summary.json`
