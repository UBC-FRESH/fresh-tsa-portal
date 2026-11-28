# TSA 20 TSR land base reconstruction

Morice TSA reconstruction from the 2015 AAC rationale aggregate land base.

## Official benchmarks

- Total TSA area: **1,501,711 ha**
- Crown forest land base: **932,612 ha**
- Current timber harvesting land base: **648,956 ha**

## Reconstructed result

- GLB input: **1,501,711 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFLB / AFLB: **932,612 ha**
- Reconstructed current THLB: **648,956 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 569,099 ha to the CFLB; 283,656 ha to the current THLB.

The rationale rounds the CFLB to about 932,000 ha; the discussion-paper Table 1
value 932,612 ha is used. The rationale notes small THLB estimation issues
(810 ha riparian; wildlife tree retention) but retains the published base case
of 648,956 ha.

The model universe is the existing compiled-full Morice
management-land-base model (826,286.30 ha) with proportional TSR retention:

```text
RETENTION = 1 - 648,956 / 826,286.304 = 0.21461
```

so WS4 reports exactly 648,956 ha managed.

## Rebuilt model universe

- 110,519 stands
- AFLB **826,286.30 ha**
- THLB **648,956 ha**
- NTHLB **177,330.30 ha**
- THLB share **78.54%**
- 18 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **648,956 ha**
- NTHLB: **177,330.30 ha**
- 100-year harvest: **139,590,482.415 m³**
- Harvest target: **1,395,081 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2013 AAC rationale (`20ts15ra.pdf`), land base contributing to timber harvesting.
- TSR 2013 discussion paper (`20tspdp14.pdf`), Table 1 land base classification.
- `tsr/tsa-20/metadata/tsa20_thlb_reconstructed.audit.json`
- `tsr/tsa-20/metadata/tsa20_thlb_reconstructed.benchmark.json`
- `tsa-20/provenance/model_universe_summary.json`
