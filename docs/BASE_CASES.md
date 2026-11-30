# TSA base-case rollout

> **Provenance block.** This report is not a validation of the TSR
> base cases. See `docs/INSTANCE_PROVENANCE.md`: 0 instances have a
> documented yield-curve source, 19 use land-base polygons as stands,
> and 3 use synthetic grids. The runs below are unvalidated diagnostics.

200-year horizon, 20 ten-year accounting periods.

Level targets are minimum-only aspirations. Flat profiles and stable profile
segments add a dominant ±5% even-flow band. The stock column is a separate 90% diagnostic, not a
base-case constraint. All runs are `base_case_state_seeded`: single-core state-watch refinements
started from the constructed oldest-first seed, not empty-start optimizations.
`objective` is the verified weighted penalty and `exact` means it replays exactly.

| TSA | Name | Run | Engine | Iterations | Objective | Exact | Levels below | Flow OK | Stock floor | Final stock/initial |
|---|---|---|---:|---:|---|---:|---|---|---:|
| 1 | Arrow | base_case_state_seeded | state | 94,474 | 0.000 | True | 0 | — | True | 1.2296 |
| 2 | Boundary | base_case_state_seeded | state | 100,000 | 0.000 | True | 0 | — | True | 1.4803 |
| 3 | Bulkley | base_case_state_seeded | state | 89,724 | 0.000 | True | 0 | — | True | 1.0131 |
| 4 | Cassiar | base_case_state_seeded | state | 100,000 | 0.000 | True | 0 | — | True | 1.2910 |
| 5 | Cranbrook | base_case_state_seeded | state | 57,241 | 0.000 | True | 0 | True | True | 1.4926 |
| 7 | Golden | base_case_state_seeded | state | 898,172 | 0.000 | True | 0 | True | True | 1.1976 |
| 8 | Fort Nelson | base_case_state_seeded | state | 32,672 | 0.000 | True | 0 | True | False | 0.5595 |
| 9 | Invermere | base_case_state_seeded | state | 66,641 | 0.000 | True | 0 | True | True | 1.6947 |
| 10 | Kalum | base_case_state_seeded | state | 742,451 | 0.000 | True | 0 | True | True | 0.9704 |
| 11 | Kamloops | base_case_state_seeded | state | 76,153 | 0.000 | True | 0 | — | True | 1.5704 |
| 12 | Kispiox | base_case_state_seeded | state | 100,000 | 0.000 | True | 0 | — | True | 1.0100 |
| 13 | Kootenay Lake | base_case_state_seeded | state | 69,304 | 0.000 | True | 0 | — | True | 1.4721 |
| 14 | Lakes | base_case_state_seeded | state | 62,621 | 0.000 | True | 0 | — | True | 1.1724 |
| 15 | Lillooet | base_case_state_seeded | state | 61,562 | 0.000 | True | 0 | — | True | 1.1508 |
| 16 | Mackenzie | base_case_state_seeded | state | 59,412 | 0.000 | True | 0 | — | True | 1.1639 |
| 17 | Robson Valley | base_case_state_seeded | state | 100,000 | 0.000 | True | 0 | — | True | 1.0964 |
| 18 | Merritt | base_case_state_seeded | state | 86,058 | 0.000 | True | 0 | — | True | 1.4432 |
| 20 | Morice | base_case_state_seeded | state | 74,103 | 0.000 | True | 0 | — | True | 1.1514 |
| 22 | Okanagan | base_case_state_seeded | state | 45,038 | 0.000 | True | 0 | — | True | 1.4024 |
| 23 | 100 Mile House | base_case_state_seeded | state | 75,102 | 0.000 | True | 0 | — | True | 1.5176 |
| 24 | Prince George | base_case_state_seeded | state | 48,974 | 0.000 | True | 0 | — | True | 0.9737 |
| 25 | Haida Gwaii | base_case_state_seeded | state | 60,409 | 0.000 | True | 0 | — | True | 1.1278 |
| 26 | Quesnel | base_case_state_seeded | state | 64,335 | 0.000 | True | 0 | — | True | 1.5735 |
| 27 | Revelstoke | base_case_state_seeded | state | 100,000 | 0.000 | True | 0 | — | True | 1.5167 |
| 29 | Williams Lake | base_case_state_seeded | state | 245,532 | 0.000 | True | 0 | — | True | 1.5373 |
| 30 | Fraser | base_case_state_seeded | state | 98,269 | 0.000 | True | 0 | True | True | 1.5623 |
| 31 | Soo | base_case_state_seeded | state | 263,391 | 0.000 | True | 0 | True | True | 1.3346 |
| 38 | Arrowsmith | base_case_state_seeded | state | 90,553 | 0.000 | True | 0 | — | True | 1.1821 |
| 39 | Sunshine Coast | base_case_state_seeded | state | 100,000 | 0.000 | True | 0 | — | True | 1.5322 |
| 40 | Fort St. John | base_case_state_seeded | state | 277,338 | 0.000 | True | 0 | — | True | 1.1117 |
| 41 | Dawson Creek | base_case_state_seeded | state | 100,000 | 0.000 | True | 0 | — | True | 1.3688 |
| 43 | Nass | base_case_state_seeded | state | 100,000 | 0.000 | True | 0 | — | True | 1.1026 |
| 44 | Pacific | base_case_state_seeded | state | 241,259 | 0.000 | True | 0 | — | True | 1.4499 |
| 45 | Cascadia | base_case_state_seeded | state | 234,621 | 0.000 | True | 0 | — | True | 1.2382 |
| 48 | North Island | base_case_state_seeded | state | 166,977 | 0.000 | True | 0 | — | True | 1.4857 |

## Empty-start independence audit

The seeded run is the portal default. This sample measures how much the
result depends on the constructed seed by rerunning from an empty schedule.
TSA 10 uses the level-only target set for this audit because its even-flow bands
need a nonzero reference balance; the seeded base case uses the full target set.

| TSA | Seeded objective | Empty-start objective | Empty-start iterations | Exact | Empty-start targets |
|---|---:|---:|---:|---|---|
| 7 | 0.000 | 2.805 | 699,757 | True | base_case |
| 10 | 0.000 | 0.000 | 1,000,000 | True | base_case_levels_only |
| 31 | 0.000 | 0.000 | 610,283 | True | base_case |
