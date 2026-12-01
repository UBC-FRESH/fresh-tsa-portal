# BTC rebuild of the 33 TSAs

Rebuilt: **33**  •  Feasible: **8**  •  Infeasible: **25**

| TSA | Name | Tier | Target Mm3 | Scheduled Mm3 | Feasible | Young % |
|---|---|---|---:|---:|---|---:|
| 1 | Arrow | btc_young_nearest | 125.6 | 74.0 | False | 19.19 |
| 2 | Boundary | btc_young_nearest | 145.4 | 145.5 | True | 23.49 |
| 3 | Bulkley | btc_young_nearest | 163.1 | 108.4 | False | 12.56 |
| 4 | Cassiar | btc_young_nearest | 33.1 | 33.2 | True | 1.51 |
| 5 | Cranbrook | btc_young_nearest | 164.9 | 146.8 | False | 21.17 |
| 9 | Invermere | btc_young_nearest | 89.4 | 68.1 | False | 23.92 |
| 10 | Kalum | btc_young_nearest | 80.2 | 70.5 | False | 8.59 |
| 11 | Kamloops | btc_young_nearest | 408.4 | 342.5 | False | 28.63 |
| 12 | Kispiox | btc_calibrated | 161.6 | 98.2 | False | 7.53 |
| 13 | Kootenay Lake | btc_young_nearest | 111.4 | 87.4 | False | 24.9 |
| 14 | Lakes | btc_young_nearest | 157.8 | 106.7 | False | 28.91 |
| 15 | Lillooet | btc_calibrated | 97.7 | 24.4 | False | 12.07 |
| 16 | Mackenzie | btc_young_nearest | 585.7 | 478.9 | False | 18.48 |
| 17 | Robson Valley | btc_young_nearest | 68.3 | 33.2 | False | 10.36 |
| 18 | Merritt | btc_young_nearest | 278.2 | 154.4 | False | 31.33 |
| 20 | Morice | btc_young_nearest | 373.2 | 266.3 | False | 25.2 |
| 22 | Okanagan | btc_young_nearest | 497.0 | 359.9 | False | 25.99 |
| 23 | 100 Mile House | btc_young_nearest | 281.6 | 210.6 | False | 27.36 |
| 24 | Prince George | btc_young_nearest | 1,759.5 | 1,366.2 | False | 27.18 |
| 25 | Haida Gwaii | btc_calibrated | 96.1 | 96.1 | True | 6.76 |
| 26 | Quesnel | btc_young_nearest | 403.2 | 301.8 | False | 36.73 |
| 27 | Revelstoke | btc_existing_managed | 42.4 | 34.6 | False | 18.31 |
| 29 | Williams Lake | btc_young_nearest | 524.2 | 401.7 | False | 24.94 |
| 30 | Fraser | btc_young_nearest | 252.0 | 252.0 | True | 13.96 |
| 31 | Soo | btc_young_nearest | 113.5 | 88.5 | False | 13.45 |
| 38 | Arrowsmith | btc_young_nearest | 79.1 | 79.2 | True | 15.02 |
| 39 | Sunshine Coast | btc_young_nearest | 275.7 | 275.7 | True | 15.49 |
| 40 | Fort St. John | btc_young_nearest | 375.8 | 373.4 | False | 8.64 |
| 41 | Dawson Creek | btc_young_nearest | 292.6 | 227.2 | False | 16.06 |
| 43 | Nass | btc_calibrated | 95.7 | 95.8 | True | 13.96 |
| 44 | Pacific | btc_young_nearest | 123.4 | 123.4 | True | 23.47 |
| 45 | Cascadia | btc_young_nearest | 60.3 | 51.3 | False | 17.01 |
| 48 | North Island | btc_young_nearest | 237.1 | 221.4 | False | 20.06 |

## Notes

- `btc_young_nearest`: full-build VRI + BTC curves + age 1-29 cohort; young AU assigned to the nearest AU-assigned stand.
- `btc_calibrated`: BTC curves on the calibrated/partial official landbase (TSA 12, 15, 25, 43).
- `btc_existing_managed`: BTC natural curves plus the TSR existing-managed 500-series AUs (TSA 27).
- TSA 08 is not in this set: its available BTC input covers 9 of 45 AUs, so a full BTC rebuild needs a complete TSA 08 TSR input.
- The gate still reports 1 validated (TSA 07), 34 review and 2 screening-only; BTC rebuilds are recorded as review, not validated.
