# TSA 14 TSR land base reconstruction

Lakes TSA reconstruction from the 2019 AAC rationale aggregate land base.

## Official benchmarks

- Total land area: **1,577,450 ha**
- Crown managed forest land base: **552,983 ha**
- Current timber harvesting land base: **363,194 ha**

## Reconstructed result

- GLB input: **1,577,450 ha** (reviewed TSA-boundary GLB)
- Reconstructed CMFLB / AFLB: **552,983 ha**
- Reconstructed current THLB: **363,194 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 1,024,467 ha to the CMFLB; 189,789 ha to the current THLB.

The base case excludes two First Nations woodland licences (10,088 ha;
7,965 ha THLB). The rationale accounts for that as a two percent short-term
underestimation separately; the published THLB of 363,194 ha is applied here.

The model universe is the existing compiled-full Lakes
management-land-base model (828,630.85 ha) with proportional TSR retention:

```text
RETENTION = 1 - 363,194 / 828,630.845 = 0.56169
```

so WS4 reports exactly 363,194 ha managed.

## Rebuilt model universe

- 149,117 stands
- AFLB **828,630.85 ha**
- THLB **363,194 ha**
- NTHLB **465,436.85 ha**
- THLB share **43.83%**
- 24 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **363,194 ha**
- NTHLB: **465,436.85 ha**
- 100-year harvest: **97,055,922.705 m³**
- Harvest target: **970,000 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2018 AAC rationale (`14tsra_2019.pdf`), land base contributing to timber harvesting.
- `tsr/tsa-14/metadata/tsa14_thlb_reconstructed.audit.json`
- `tsr/tsa-14/metadata/tsa14_thlb_reconstructed.benchmark.json`
- `tsa-14/provenance/model_universe_summary.json`
