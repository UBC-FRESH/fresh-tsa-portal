# TSA 25 TSR land base reconstruction

Haida Gwaii TSA reconstruction from the 2020 AAC rationale and 2019 data package.

## Official benchmarks

- TSA 25 total area: **339,063 ha**
- TSA 25 Crown forest land base (derived): **286,964 ha**
- TSA 25 current THLB: **91,091 ha**
- HGMA-wide CFLB: 440,190 ha; HGMA-wide THLB: 155,493 ha (TSA 25 + TFL 58 + TFL 60)

## Reconstructed result

- GLB input: **339,063 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFLB / AFLB: **286,964 ha** (derived from the 2019 data-package sequential netdown)
- Reconstructed current THLB: **91,091 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 52,099 ha to the CFLB; 195,873 ha to the current THLB.

The final rationale publishes TSA 25 THLB by management unit (91,091 ha) and an
HGMA-wide CFLB; the TSA 25 CFLB milestone is derived at 286,964 ha from the 2019
data-package sequential netdown. The data package shows a pre-revision TSA 25
THLB of 77,893 ha; the final revised value of 91,091 ha is used.

The model universe is the existing compiled-full Haida Gwaii
management-land-base model (834,256.65 ha) with proportional TSR retention:

```text
RETENTION = 1 - 91,091 / 834,256.65 = 0.89081
```

so WS4 reports exactly 91,091 ha managed. QA flags the high managed volume per
hectare (2,253.8 m³/ha), which reflects coastal old-growth volumes rather than
a data error.

## Rebuilt model universe

- 87,213 stands
- AFLB **834,256.65 ha**
- THLB **91,091 ha**
- NTHLB **743,165.65 ha**
- THLB share **10.92%**
- 9 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **91,091 ha**
- NTHLB: **743,165.65 ha**
- 100-year harvest: **27,340,151.739 m³**
- Harvest target: **272,061 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2020 AAC rationale (`HG_MU_ra_2020.pdf`), TSA 25 THLB by management unit.
- TSR 2019 data package (`HaidaGwaii_TSR_DraftDataPackage_Nov14_2019_final.pdf`), TSA 25 sequential netdown.
- `tsr/tsa-25/metadata/tsa25_thlb_reconstructed.audit.json`
- `tsr/tsa-25/metadata/tsa25_thlb_reconstructed.benchmark.json`
- `tsa-25/provenance/model_universe_summary.json`
