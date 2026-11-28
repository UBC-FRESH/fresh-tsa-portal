# TSA 23 TSR land base reconstruction

100 Mile House TSA reconstruction from the 2012 AAC rationale aggregate land
base.

## Official benchmarks

- Total TSA area: **1,237,626 ha**
- Forested Crown land, parks and protected areas: **839,789 ha**
- Timber harvesting land base: **670,372 ha**

The 2012 data package describes the land-base factors qualitatively; the AAC
rationale gives these aggregate milestones. It does not publish a net-area
table for each factor.

## Reconstructed result

- GLB input: **1,237,626 ha** (VRI clip plus 14,077.3 ha coverage residual)
- Reconstructed AFLB: **839,789 ha**
- Reconstructed THLB: **670,372 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 397,837 ha to the forested Crown land base; 169,417 ha to THLB.

The 397,837 ha aggregate covers non-forested and non-Crown land outside the
forested Crown land base. The 169,417 ha aggregate covers the rationale's
accepted THLB factors (inoperable, low site, non-merchantable, WHA, recreation,
roads, OGMA, etc.).

## Rebuilt model universe

- 136,401 stands
- AFLB **839,789 ha**
- THLB **670,372 ha**
- NTHLB **169,417 ha**
- THLB share **79.83%**
- 45 AUs; 284 raw strata matched to 15 AU strata
- 100% AU/curve coverage
- 10,091 stands / 76,279.8 ha missing site index filled with the stratum median

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **670,372 ha**
- NTHLB: **169,417 ha**
- 100-year harvest: **96,855,117.863 m³**
- Harvest target: **967,805 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2012 AAC rationale (`23ts13ra.pdf`), land base contributing to timber harvesting.
- `tsr/tsa-23/metadata/tsa23_thlb_reconstructed.audit.json`
- `tsr/tsa-23/metadata/tsa23_thlb_reconstructed.benchmark.json`
- `tsa-23/provenance/model_universe_summary.json`
