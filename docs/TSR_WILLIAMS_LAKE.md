# TSA 29 TSR land base reconstruction

Williams Lake TSA reconstruction from the TSR 2024 Data Package Table 3.

## Official benchmarks

- Total TSA area: **4,933,635 ha**
- AFLB: **3,098,168 ha**
- THLB subtotal: **1,682,843 ha**
- Long-term THLB: **1,660,053 ha**

## Reconstructed result

- GLB input: **4,933,708.7 ha** (VRI clip plus 100,497.8 ha coverage residual)
- Reconstructed AFLB: **3,098,241.7 ha** (+73.7 ha)
- Reconstructed THLB subtotal: **1,682,916.7 ha**
- Reconstructed long-term THLB: **1,660,126.7 ha** (+73.7 ha, **+0.004%**)
- Execution mode: `reconstructed`; 24 steps (20 applied, 4 no-op milestones)

Every step's `net_removed_area_ha` matches the TSR net-area-removed marginal.
The constant +73.7 ha delta is the VRI coverage residual's geometry area versus
its effective area; the effective ladder starts at the TSR total 4,933,635 ha.

Two rows are reconciled to the printed subtotals:

- Cultural heritage: **27,421 ha** applied (printed 34,205 ha) to land on the
  1,682,843 ha THLB subtotal.
- Future roads: **22,790 ha** applied (printed 22,754 ha) to land on the
  1,660,053 ha long-term THLB.

The public source-layer set is not a complete full-TSA exact-overlay set, so
the rows are explicit `aspatial_fallback` deductions.

## Rebuilt model universe

- 329,403 stands
- AFLB **3,098,241.7 ha**
- THLB **1,660,126.7 ha**
- NTHLB **1,438,115.0 ha**
- THLB share **53.58%** (TSR 53.66%)
- 68 AUs; 502 raw strata matched to 23 AU strata
- 100% AU/curve coverage
- 34,505 stands / 618,317.6 ha missing site index filled with the stratum median

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **1,660,126.745 ha**
- NTHLB: **1,438,115.0 ha**
- 100-year harvest: **293,811,530.123 m³**
- Harvest target: **2,937,509 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2024 Data Package, Table 3, PDF page 24.
- `tsr/tsa-29/metadata/tsa29_thlb_reconstructed.audit.json`
- `tsr/tsa-29/metadata/tsa29_thlb_reconstructed.benchmark.json`
- `tsa-29/provenance/model_universe_summary.json`
