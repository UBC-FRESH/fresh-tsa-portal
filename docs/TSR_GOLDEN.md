# TSA 07 TSR land base reconstruction

Golden TSA reconstruction from the 2010 AAC rationale.

## Official benchmarks

- Golden analysis area: **1,184,611 ha**
- Productive Crown forest land: **432,677 ha**
- Current timber harvesting land base: **141,530 ha**

The administrative TSA boundary is 1,310,865 ha including 417,171 ha of
adjacent park area; the analysis area of 1,184,611 ha matches the land-base
accounting and is used here.

## Reconstructed result

- GLB input: **1,184,611 ha** (reviewed TSA-boundary GLB)
- Reconstructed productive Crown forest / AFLB: **432,677 ha**
- Reconstructed current THLB: **141,530 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 751,934 ha to the productive Crown forest land base; 291,147 ha to the current THLB.

The 2010 determination remains the latest completed TSR; the 2021 AAC was a
postponement. The rationale notes a 1,129 ha woodlot-related THLB
underestimation after the analysis; the published base case of 141,530 ha is
used with that caveat.

The model universe is the existing compiled-full Golden
management-land-base model (548,800.03 ha) with proportional TSR retention:

```text
RETENTION = 1 - 141,530 / 548,800.032 = 0.74211
```

so WS4 reports exactly 141,530 ha managed.

## Rebuilt model universe

- 77,069 stands
- AFLB **548,800.03 ha**
- THLB **141,530 ha**
- NTHLB **407,270.03 ha**
- THLB share **25.79%**
- 27 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **141,530 ha**
- NTHLB: **407,270.03 ha**
- 100-year harvest: **48,523,436.015 m³**
- Harvest target: **485,000 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2009 AAC rationale (`07ts10ra.pdf`), land base contributing to timber harvesting.
- TSR 2009 analysis report, current THLB 141,530 ha.
- `tsr/tsa-07/metadata/tsa07_thlb_reconstructed.audit.json`
- `tsr/tsa-07/metadata/tsa07_thlb_reconstructed.benchmark.json`
- `tsa-07/provenance/model_universe_summary.json`
