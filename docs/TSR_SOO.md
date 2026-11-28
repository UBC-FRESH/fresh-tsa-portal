# TSA 31 TSR land base reconstruction

Soo TSA reconstruction from the 2011 AAC rationale base case.

## Official benchmarks

- Total TSA area: **909,519 ha**
- Productive Crown forest land: **266,646 ha**
- Current timber harvesting land base: **93,152 ha**
- 2010 discussion-paper THLB: about 98,000 ha (pre-decision)

## Reconstructed result

- GLB input: **909,519 ha** (reviewed TSA-boundary GLB)
- Reconstructed productive Crown forest / AFLB: **266,646 ha**
- Reconstructed current THLB: **93,152 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 642,873 ha to the productive Crown forest land base; 173,494 ha to the current THLB.

The 2010 discussion paper showed pre-decision values of about 254,000 ha CFLB
and 98,000 ha THLB. The final 2011 rationale values are used. The TSR analysis
area is 909,519 ha; the administrative FADM boundary in this instance is larger
because the layer includes the post-TSR Soo supply blocks 31B and 31D.

The model universe is the existing compiled-full Soo
management-land-base model (420,818.33 ha) with proportional TSR retention:

```text
RETENTION = 1 - 93,152 / 420,818.334 = 0.77864
```

so WS4 reports exactly 93,152 ha managed.

## Rebuilt model universe

- 55,715 stands
- AFLB **420,818.33 ha**
- THLB **93,152 ha**
- NTHLB **327,666.33 ha**
- THLB share **22.14%**
- 33 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **93,152 ha**
- NTHLB: **327,666.33 ha**
- 100-year harvest: **36,849,625.846 m³**
- Harvest target: **368,276 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2011 AAC rationale (`31tsra11.pdf`), land base contributing to timber harvesting.
- `tsr/tsa-31/metadata/tsa31_thlb_reconstructed.audit.json`
- `tsr/tsa-31/metadata/tsa31_thlb_reconstructed.benchmark.json`
- `tsa-31/provenance/model_universe_summary.json`
