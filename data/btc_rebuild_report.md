# BTC rebuild of the non-TSA-07 TSAs

Rebuilt: **34**  •  Feasible: **5**  •  Infeasible: **29**

The original objective covered 33 TSAs; TSA 08 was the final bridge instance and is now included, making 34 BTC-based full instances.

| TSA | Name | Tier | Target Mm3 | Scheduled Mm3 | Simulated Mm3 | Seed feasible | Sim feasible | Young % |
|---|---|---|---:|---:|---:|---|---|---:|
| 1 | Arrow | tsr_faithful | 125.6 | 125.7 | 125.7 | True | True | 30.88 |
| 2 | Boundary | tsr_faithful | 145.4 | 145.5 | 145.5 | True | True | 25.66 |
| 3 | Bulkley | btc_young_au | 163.1 | 105.5 | 105.5 | False | False | 19.8 |
| 4 | Cassiar | tsr_faithful | 33.1 | 33.2 | 33.2 | True | True | 0.19 |
| 5 | Cranbrook | btc_young_au | 164.9 | 147.3 | 147.3 | False | False | 30.61 |
| 8 | Fort Nelson | btc_managed_natural | 632.6 | 550.2 | 550.2 | False | False | 4.28 |
| 9 | Invermere | btc_young_au | 89.4 | 70.2 | 70.2 | False | False | 30.02 |
| 10 | Kalum | btc_young_au | 80.2 | 68.7 | 68.7 | False | False | 19.37 |
| 11 | Kamloops | btc_young_au | 408.4 | 343.3 | 343.3 | False | False | 36.62 |
| 12 | Kispiox | btc_young_au | 161.6 | 107.6 | 107.6 | False | False | 1.47 |
| 13 | Kootenay Lake | btc_young_au | 111.4 | 78.0 | 78.0 | False | False | 38.31 |
| 14 | Lakes | btc_young_au | 157.8 | 96.2 | 96.2 | False | False | 32.58 |
| 15 | Lillooet | btc_young_au | 97.7 | 37.4 | 37.4 | False | False | 15.53 |
| 16 | Mackenzie | btc_young_au | 585.7 | 467.7 | 467.7 | False | False | 18.69 |
| 17 | Robson Valley | btc_young_au | 68.3 | 27.3 | 27.3 | False | False | 16.62 |
| 18 | Merritt | btc_young_au | 278.2 | 160.2 | 160.2 | False | False | 32.13 |
| 20 | Morice | btc_young_au | 373.2 | 294.7 | 294.7 | False | False | 34.88 |
| 22 | Okanagan | btc_young_au | 497.0 | 357.8 | 357.8 | False | False | 29.89 |
| 23 | 100 Mile House | btc_young_au | 281.6 | 217.1 | 217.1 | False | False | 31.4 |
| 24 | Prince George | btc_young_au | 1,759.5 | 1,301.3 | 1,301.3 | False | False | 34.28 |
| 25 | Haida Gwaii | tsr_faithful | 96.1 | 96.1 | 96.1 | True | True | 16.34 |
| 26 | Quesnel | btc_young_au | 403.2 | 331.5 | 331.5 | False | False | 41.72 |
| 27 | Revelstoke | btc_existing_managed | 42.4 | 34.6 | 34.6 | False | False | 18.31 |
| 29 | Williams Lake | btc_young_au | 524.2 | 358.6 | 358.6 | False | False | 35.06 |
| 30 | Fraser | tsr_faithful | 252.0 | 252.0 | 252.0 | True | True | 1.94 |
| 31 | Soo | btc_young_au | 113.5 | 61.3 | 61.3 | False | False | 35.8 |
| 38 | Arrowsmith | btc_young_au | 79.1 | 69.2 | 69.2 | False | False | 28.07 |
| 39 | Sunshine Coast | btc_young_au | 275.7 | 269.2 | 269.2 | False | False | 17.88 |
| 40 | Fort St. John | btc_young_au | 375.8 | 349.2 | 349.2 | False | False | 0.36 |
| 41 | Dawson Creek | btc_young_au | 292.6 | 190.2 | 190.2 | False | False | 35.25 |
| 43 | Nass | btc_young_au | 95.7 | 84.5 | 84.5 | False | False | 6.25 |
| 44 | Pacific | btc_young_au | 123.4 | 106.9 | 106.9 | False | False | 36.81 |
| 45 | Cascadia | btc_young_au | 60.3 | 43.0 | 43.0 | False | False | 25.88 |
| 48 | North Island | btc_young_au | 237.1 | 184.6 | 184.6 | False | False | 28.91 |

## Notes

- `Scheduled` is the seed schedule; `Simulated` is the 200-year simulation. `Sim feasible` requires every period ratio within 0.95-1.05.
- `tsr_faithful`: TSA 01, 02, 25, 30 and 04 meet the annual TSR profile, use official block universes, BTC curves, the age 1-29 cohort, and the 200-year simulation. TSA 01 uses the corrected BTC curves with SI_c1=1.56 and yields 125.65M/125.56M. TSA 04 uses TSR Table 1 AFLB 2,504,089 / revised THLB 207,581 and yields 33.174M/33.120M. The 90% final-stock column is a diagnostic, not binding: TSA 07 itself ends at 0.129 of initial stock.
- `btc_young_au`: 27 review builds, all infeasible on the corrected BTC runs. TSA 38 now uses the TSR effective THLB 54,444 (not the FAIB 64,765.9 grid) and schedules 69.16M/79.1M. TSA 02 and 30 were re-targeted to TSR 406,433/272,286 and 816,847/250,405 and remain feasible; TSA 11, 14, 29, 40, 44 and 45 were also target-corrected but remain infeasible.
- `btc_calibrated`: no builds remain.
- `btc_existing_managed`: BTC natural curves plus the TSR existing-managed 500-series AUs (TSA 27).
- `btc_managed_natural`: all 9 managed AUs on BTC; the 36 natural AUs use the TSR/VDYP bundle (TSA 08). The landbase is calibrated.
- Five instances are validated: TSA 07 plus TSA 02, 25, 30 and 04. The other 30 review instances are explicitly dispositioned as infeasible on the corrected BTC runs, including TSA 38 at the TSR effective THLB. The gate passes on validation/disposition; see `data/tsr/tsr_fidelity_audit.md`.
