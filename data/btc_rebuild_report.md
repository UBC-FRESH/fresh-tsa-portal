# BTC rebuild of the non-TSA-07 TSAs

Rebuilt: **34**  •  Feasible: **5**  •  Infeasible: **29**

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
| 12 | Kispiox | btc_young_au | 161.6 | 107.6 | 107.6 | False | False | 1.47 |
| 13 | Kootenay Lake | btc_young_au | 111.4 | 78.0 | 78.0 | False | False | 38.31 |
| 14 | Lakes | btc_young_au | 157.8 | 96.5 | 96.5 | False | False | 32.5 |
| 15 | Lillooet | btc_young_au | 97.7 | 37.4 | 37.4 | False | False | 15.53 |
| 16 | Mackenzie | btc_young_au | 585.7 | 467.7 | 467.7 | False | False | 18.69 |
| 17 | Robson Valley | btc_young_au | 68.3 | 27.3 | 27.3 | False | False | 16.62 |
| 18 | Merritt | btc_young_au | 278.2 | 160.2 | 160.2 | False | False | 32.13 |
| 20 | Morice | btc_young_au | 373.2 | 294.7 | 294.7 | False | False | 34.88 |
| 22 | Okanagan | btc_young_au | 497.0 | 357.8 | 357.8 | False | False | 29.89 |
| 23 | 100 Mile House | btc_young_au | 281.6 | 217.1 | 217.1 | False | False | 31.4 |
| 24 | Prince George | btc_young_au | 1,759.5 | 1,301.3 | 1,301.3 | False | False | 34.28 |
| 25 | Haida Gwaii | btc_young_au | 96.1 | 96.1 | 96.1 | True | True | 16.34 |
| 26 | Quesnel | btc_young_au | 403.2 | 331.5 | 331.5 | False | False | 41.72 |
| 27 | Revelstoke | btc_existing_managed | 42.4 | 34.6 | 34.6 | False | False | 18.31 |
| 29 | Williams Lake | btc_young_au | 524.2 | 388.6 | 388.6 | False | False | 34.5 |
| 30 | Fraser | btc_young_au | 252.0 | 252.0 | 252.0 | True | True | 15.66 |
| 31 | Soo | btc_young_au | 113.5 | 61.3 | 61.3 | False | False | 35.8 |
| 38 | Arrowsmith | btc_young_au | 79.1 | 79.1 | 79.1 | True | True | 28.07 |
| 39 | Sunshine Coast | btc_young_au | 275.7 | 269.2 | 269.2 | False | False | 17.88 |
| 40 | Fort St. John | btc_young_au | 375.8 | 363.6 | 363.6 | False | False | 8.43 |
| 41 | Dawson Creek | btc_young_au | 292.6 | 190.2 | 190.2 | False | False | 35.25 |
| 43 | Nass | btc_young_au | 95.7 | 84.5 | 84.5 | False | False | 6.25 |
| 44 | Pacific | btc_young_au | 123.4 | 109.3 | 109.3 | False | False | 36.63 |
| 45 | Cascadia | btc_young_au | 60.3 | 44.3 | 44.3 | False | False | 25.88 |
| 48 | North Island | btc_young_au | 237.1 | 184.6 | 184.6 | False | False | 28.91 |

## Notes

- `Scheduled` is the seed schedule; `Simulated` is the 200-year simulation. `Sim feasible` requires every period ratio within 0.95-1.05.
- `btc_young_au`: full-build VRI + BTC curves + age 1-29 cohort; each young polygon is assigned to the model universe's BEC/species/SI analysis unit. 18 of 291,860 young stands fall back to the prior nearest AU because the model universe has no BEC/species match. `Simulated Mm3` is the 200-year base-case simulation for all 34 BTC-based full instances.
- `btc_calibrated`: no builds remain. TSA 12, 15, 25 and 43 were moved to `btc_young_au` on the official block-level FAIB/AFLB layer; their THLB gdb layers had zero `aflb_ha`, so the FAIB layer was rebuilt from the official model universe.
- `btc_existing_managed`: BTC natural curves plus the TSR existing-managed 500-series AUs (TSA 27).
- `btc_managed_natural`: all 9 managed AUs on BTC; the 36 natural AUs use the TSR/VDYP bundle (TSA 08). The landbase is calibrated.
- Only TSA 07 is validated. The 34 review instances are explicitly dispositioned: 5 meet the annual target but fail the TSR 90% final-stock floor, and 29 are infeasible. The gate passes on dispositions, not validation; see `data/tsr/tsr_fidelity_audit.md`.
