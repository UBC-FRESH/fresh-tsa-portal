# BTC rebuild of the non-TSA-07 TSAs

Rebuilt: **34**  •  Feasible: **6**  •  Infeasible: **28**

The original objective covered 33 TSAs; TSA 08 was the final bridge instance and is now included, making 34 BTC-based full instances.

| TSA | Name | Tier | Target Mm3 | Scheduled Mm3 | Simulated Mm3 | Seed feasible | Sim feasible | Young % |
|---|---|---|---:|---:|---:|---|---|---:|
| 1 | Arrow | btc_young_au | 125.6 | 69.5 | 69.5 | False | False | 30.88 |
| 2 | Boundary | btc_young_au | 145.4 | 145.5 | 145.5 | True | True | 25.96 |
| 3 | Bulkley | btc_young_au | 163.1 | 105.5 | 105.5 | False | False | 19.8 |
| 4 | Cassiar | btc_young_au | 33.1 | 33.2 | 33.2 | True | True | 1.51 |
| 5 | Cranbrook | btc_young_au | 164.9 | 147.3 | 147.3 | False | False | 30.61 |
| 8 | Fort Nelson | btc_managed_natural | 632.6 | 550.2 | 550.2 | False | False | 4.28 |
| 9 | Invermere | btc_young_au | 89.4 | 70.2 | 70.2 | False | False | 30.02 |
| 10 | Kalum | btc_young_au | 80.2 | 68.7 | 68.7 | False | False | 19.37 |
| 11 | Kamloops | btc_young_au | 408.4 | 346.2 | 346.2 | False | False | 37.09 |
| 12 | Kispiox | btc_calibrated | 161.6 | 98.2 | 98.2 | False | False | 7.53 |
| 13 | Kootenay Lake | btc_young_au | 111.4 | 78.0 | 78.0 | False | False | 38.31 |
| 14 | Lakes | btc_young_au | 157.8 | 96.5 | 96.5 | False | False | 32.5 |
| 15 | Lillooet | btc_calibrated | 97.7 | 24.4 | 24.4 | False | False | 12.07 |
| 16 | Mackenzie | btc_young_au | 585.7 | 467.7 | 467.7 | False | False | 18.69 |
| 17 | Robson Valley | btc_young_au | 68.3 | 27.3 | 27.3 | False | False | 16.62 |
| 18 | Merritt | btc_young_au | 278.2 | 160.2 | 160.2 | False | False | 32.13 |
| 20 | Morice | btc_young_au | 373.2 | 294.7 | 294.7 | False | False | 34.88 |
| 22 | Okanagan | btc_young_nearest | 497.0 | 359.9 | 359.9 | False | n/a | 25.99 |
| 23 | 100 Mile House | btc_young_nearest | 281.6 | 210.6 | 210.6 | False | n/a | 27.36 |
| 24 | Prince George | btc_young_au | 1,759.5 | 1,301.3 | 1,301.3 | False | False | 34.28 |
| 25 | Haida Gwaii | btc_calibrated | 96.1 | 96.1 | 96.1 | True | True | 6.76 |
| 26 | Quesnel | btc_young_nearest | 403.2 | 301.8 | 301.8 | False | n/a | 36.73 |
| 27 | Revelstoke | btc_existing_managed | 42.4 | 34.6 | 34.6 | False | False | 18.31 |
| 29 | Williams Lake | btc_young_au | 524.2 | 388.6 | 388.6 | False | False | 34.5 |
| 30 | Fraser | btc_young_au | 252.0 | 252.0 | 252.0 | True | True | 15.66 |
| 31 | Soo | btc_young_au | 113.5 | 61.3 | 61.3 | False | False | 35.8 |
| 38 | Arrowsmith | btc_young_au | 79.1 | 79.1 | 79.1 | True | True | 28.07 |
| 39 | Sunshine Coast | btc_young_au | 275.7 | 269.2 | 269.2 | False | False | 17.88 |
| 40 | Fort St. John | btc_young_au | 375.8 | 363.6 | 363.6 | False | False | 8.43 |
| 41 | Dawson Creek | btc_young_au | 292.6 | 190.2 | 190.2 | False | False | 35.25 |
| 43 | Nass | btc_calibrated | 95.7 | 95.8 | 95.8 | True | True | 13.96 |
| 44 | Pacific | btc_young_au | 123.4 | 109.3 | 109.3 | False | False | 36.63 |
| 45 | Cascadia | btc_young_au | 60.3 | 44.3 | 44.3 | False | False | 25.88 |
| 48 | North Island | btc_young_au | 237.1 | 184.6 | 184.6 | False | False | 28.91 |

## Notes

- `Scheduled` is the seed schedule; `Simulated` is the 200-year simulation. `Sim feasible` requires every period ratio within 0.95-1.05.
- `btc_young_au`: full-build VRI + BTC curves + age 1-29 cohort; each young polygon is assigned to the model universe's BEC/species/SI analysis unit. 18 of 291,860 young stands fall back to the prior nearest AU because the model universe has no BEC/species match. `Simulated Mm3` is the 200-year base-case simulation; the 3 blocked `btc_young_nearest` builds were not simulated on the combined path.
- `btc_calibrated`: BTC curves on the calibrated/partial official landbase (TSA 12, 15, 25, 43).
- `btc_existing_managed`: BTC natural curves plus the TSR existing-managed 500-series AUs (TSA 27).
- `btc_managed_natural`: all 9 managed AUs on BTC; the 36 natural AUs use the TSR/VDYP bundle (TSA 08). The landbase is calibrated.
- The gate still reports 1 validated (TSA 07), 34 review and 2 screening-only; BTC rebuilds are review, not validated.
- `btc_young_nearest`: TSA 22 (Okanagan), 23 (100 Mile House), 26 (Quesnel) remain on the earlier nearest-AU dataset. Their official block universe lacks base ages; the reconstructed-block age fill does not reconcile, and the combined base case collapses. They are explicitly blocked, not validated.
