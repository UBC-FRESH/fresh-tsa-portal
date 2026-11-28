# TSA 08 TSR land base reconstruction

Fort Nelson TSA reconstruction from the 2006 AAC rationale aggregate land base.

## Official benchmarks

- TSA boundary: **9,860,869 ha**
- Productive Crown forested land base: **5,741,212 ha**
- Current timber harvesting land base: **1,432,269 ha**

The 2016 data package does not publish a final THLB aggregate. The 2006 AAC
determination is the latest complete official cycle with a published THLB.

## Reconstructed result

- GLB input: **9,860,869 ha** (reviewed TSA-boundary GLB)
- Reconstructed productive Crown forest / AFLB: **5,741,212 ha**
- Reconstructed THLB: **1,432,269 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 4,119,657 ha to the productive Crown forest land base; 4,308,943 ha to THLB.

The TSR does not publish a complete net-area table for each factor, so the
recipe uses the rationale’s published productive Crown forest and THLB
milestones with explicit aggregate deductions.

The model universe is the existing compiled-full Fort Nelson
management-land-base model (4,342,601.08 ha) with proportional TSR retention:

```text
RETENTION = 1 - 1,432,269 / 4,342,601.077 = 0.67018
```

so WS4 reports exactly 1,432,269 ha managed.

## Rebuilt model universe

- 500,510 stands
- AFLB **4,342,601.08 ha**
- THLB **1,432,269 ha**
- NTHLB **2,910,332.08 ha**
- THLB share **32.98%**
- 9 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **1,432,269 ha**
- NTHLB: **2,910,332.08 ha**
- 100-year harvest: **258,377,511.68 m³**
- Harvest target: **2,582,350 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2006 AAC rationale (`08ts06ra.pdf`), land base contributing to timber harvesting.
- TSR 2016 data package (`08tsdp_17.pdf`) for the current factor definitions.
- `tsr/tsa-08/metadata/tsa08_thlb_reconstructed.audit.json`
- `tsr/tsa-08/metadata/tsa08_thlb_reconstructed.benchmark.json`
- `tsa-08/provenance/model_universe_summary.json`
