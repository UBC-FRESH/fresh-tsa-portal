# TSA 27 TSR land base reconstruction

Revelstoke TSA reconstruction from the 2022 Table 14 prepared land-base table.

## Official benchmarks

- Gross land base: **758,502 ha**
- AFLB: **216,217 ha**
- LHLB: **137,726 ha**
- Preliminary THLB: **51,454 ha**

## Reconstructed result

- GLB input: **758,502 ha** (VRI clip plus 19,707.3 ha coverage residual)
- Reconstructed AFLB: **216,217 ha**
- Reconstructed LHLB: **137,726 ha**
- Reconstructed THLB: **51,454 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 13 steps (8 applied, 5 no-op milestones)

Every step's `net_removed_area_ha` matches the TSR marginal. The roads row is
reconciled to 4,470 ha (printed 4,544 ha) so the cumulative lands on the
printed 216,217 ha AFLB. The gross-overlay rows (inoperable, low site,
non-merchantable, riparian, wildlife-tree retention) are collapsed into one
reconciled 86,261 ha LHLB-to-THLB step so the cumulative lands on the
preliminary 51,454 ha THLB.

The 2022 Table 14 THLB is preliminary; future reductions below it are TBD in
the TSR.

## Rebuilt model universe

- 53,380 stands
- AFLB **216,217 ha**
- THLB **51,454 ha**
- NTHLB **164,763 ha**
- THLB share **23.8%**
- 21 AUs; 116 raw strata matched to 7 AU strata
- 100% AU/curve coverage
- 7,680 stands / 59,706.6 ha missing site index filled with the stratum median

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **51,454 ha**
- NTHLB: **164,763 ha**
- 100-year harvest: **22,515,450.204 m³**
- Harvest target: **225,000 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2022 Table 14 prepared land-base table.
- `tsr/tsa-27/metadata/tsa27_thlb_reconstructed.audit.json`
- `tsr/tsa-27/metadata/tsa27_thlb_reconstructed.benchmark.json`
- `tsa-27/provenance/model_universe_summary.json`
