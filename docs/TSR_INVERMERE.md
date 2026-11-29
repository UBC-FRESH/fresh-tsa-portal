# TSA 09 TSR land base reconstruction

Invermere TSA reconstruction from the 2017 AAC rationale.

## Official benchmarks

- Total TSA area: **1,315,602 ha**
- Crown forest management land base: **577,095 ha**
- Current timber harvesting land base: **195,616 ha**

## Reconstructed result

- GLB input: **1,315,602 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFMLB / AFLB: **577,095 ha**
- Reconstructed current THLB: **195,616 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 738,507 ha to the CFMLB; 381,479 ha to the current THLB.

The current THLB is about 16 percent smaller than the 2005 review, mainly due
to inoperability, terrain, wildlife habitat areas, and problem forest types. The
rationale notes 3,046 ha of private managed forest land was incorrectly included
in the THLB; the published base case is retained with that caveat.

The 2022 AAC of 424,800 m³/yr is the second tier of the same 2017 determination.

The model universe is the existing compiled-full Invermere
management-land-base model (579,740.01 ha) with proportional TSR retention:

```text
RETENTION = 1 - 195,616 / 579,740.014 = 0.66258
```

so WS4 reports exactly 195,616 ha managed.

## Rebuilt model universe

- 80,212 stands
- AFLB **579,740.01 ha**
- THLB **195,616 ha**
- NTHLB **384,124.01 ha**
- THLB share **33.74%**
- 39 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **195,616 ha**
- NTHLB: **384,124.01 ha**
- 100-year harvest: **42,655,914.141 m³**
- Harvest target: **424,800 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2017 AAC rationale (`09ts2017ra.pdf`), land base contributing to timber harvesting.
- `tsr/tsa-09/metadata/tsa09_thlb_reconstructed.audit.json`
- `tsr/tsa-09/metadata/tsa09_thlb_reconstructed.benchmark.json`
- `tsa-09/provenance/model_universe_summary.json`
