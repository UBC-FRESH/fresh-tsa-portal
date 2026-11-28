# TSA 02 TSR land base reconstruction

Boundary TSA reconstruction from the 2014 AAC rationale base case.

## Official benchmarks

- Total TSA area: **659,000 ha**
- Crown forested land base: **406,433 ha**
- Current timber harvesting land base: **272,286 ha**

## Reconstructed result

- GLB input: **659,000 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFLB / AFLB: **406,433 ha**
- Reconstructed current THLB: **272,286 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 252,567 ha to the CFLB; 134,147 ha to the current THLB.

The discussion paper Table 1 reports overlapping unique deductions; the recipe
applies the published aggregate differences. The THLB is 5.5 percent smaller
than the 2001 review, mainly from modelling assumptions and old-seral/OGMA
treatment.

The model universe is the existing compiled-full Boundary
management-land-base model (513,573.42 ha) with proportional TSR retention:

```text
RETENTION = 1 - 272,286 / 513,573.425 = 0.46982
```

so WS4 reports exactly 272,286 ha managed.

## Rebuilt model universe

- 155,579 stands
- AFLB **513,573.42 ha**
- THLB **272,286 ha**
- NTHLB **241,287.42 ha**
- THLB share **53.02%**
- 48 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **272,286 ha**
- NTHLB: **241,287.42 ha**
- 100-year harvest: **61,995,918.504 m³**
- Harvest target: **619,746 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2011 AAC rationale (`02tsra14.pdf`), land base contributing to timber harvesting.
- TSR 2011 public discussion paper (`02tspdp13.pdf`), Table 1 area exclusions.
- `tsr/tsa-02/metadata/tsa02_thlb_reconstructed.audit.json`
- `tsr/tsa-02/metadata/tsa02_thlb_reconstructed.benchmark.json`
- `tsa-02/provenance/model_universe_summary.json`
