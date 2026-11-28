# TSA 11 TSR land base reconstruction

Kamloops TSA reconstruction from the 2015 discussion-paper land base classification.

## Official benchmarks

- Total TSA area: **2,769,436 ha**
- Total Crown managed forest land base: **1,686,363 ha**
- Current timber harvesting land base: **931,373 ha**
- 2016 AAC rationale base-case THLB: about **931,000 ha**

## Reconstructed result

- GLB input: **2,769,436 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFMLB / AFLB: **1,686,363 ha**
- Reconstructed current THLB: **931,373 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 1,083,073 ha to the CFMLB; 754,990 ha to the current THLB.

Table 1 reports overlapping category areas rather than a sequential netdown, so
the recipe applies the published aggregate differences instead of summing the
individual factor rows.

The model universe is the existing compiled-full Kamloops
management-land-base model (1,422,150.16 ha) with proportional TSR retention:

```text
RETENTION = 1 - 931,373 / 1,422,150.159 = 0.34510
```

so WS4 reports exactly 931,373 ha managed.

## Rebuilt model universe

- 226,352 stands
- AFLB **1,422,150.16 ha**
- THLB **931,373 ha**
- NTHLB **490,777.16 ha**
- THLB share **65.49%**
- 60 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **931,373 ha**
- NTHLB: **490,777.16 ha**
- 100-year harvest: **212,268,920.073 m³**
- Harvest target: **2,100,000 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2014 discussion paper (`11tspdp15_final.pdf`), Table 1 land base classification.
- TSR 2016 AAC rationale (`11tsra2016_2.pdf`), land base contributing to timber harvesting.
- `tsr/tsa-11/metadata/tsa11_thlb_reconstructed.audit.json`
- `tsr/tsa-11/metadata/tsa11_thlb_reconstructed.benchmark.json`
- `tsa-11/provenance/model_universe_summary.json`
