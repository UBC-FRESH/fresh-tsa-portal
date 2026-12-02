# TSR fidelity audit and dispositions

Review instances audited: **34**  •  Stock-floor failures: **5**  •  Infeasible: **29**

The TSA 07 standard requires the published base-case target, a 90%
final managed-stock floor, BTC curves, the age 1-29 cohort, and the
official FAIB/AFLB landbase. The corrected BTC yields do not meet both
the target and the stock floor for these instances.

| TSA | Name | Tier | Target Mm3 | Scheduled Mm3 | Min ratio | Final stock Mm3 | Initial stock Mm3 | Stock ratio | Floor met | Disposition |
|---|---|---|---:|---:|---:|---:|---:|---:|---|---|
| 1 | Arrow | btc_young_au | 125.6 | 69.5 | 0.1314 | 15.102432915 | 63.397688644 | 0.2382 | False | infeasible_on_corrected_btc |
| 2 | Boundary | btc_young_au | 145.4 | 145.5 | 1.0 | 37.074683782 | 61.741410783 | 0.6005 | False | tsr_stock_floor_failed |
| 3 | Bulkley | btc_young_au | 163.1 | 105.5 | 0.397 | 18.17660537 | 149.241162398 | 0.1218 | False | infeasible_on_corrected_btc |
| 4 | Cassiar | btc_young_au | 33.1 | 33.2 | 1.0 | 22.396550784000002 | 28.496647554000003 | 0.7859 | False | tsr_stock_floor_failed |
| 5 | Cranbrook | btc_young_au | 164.9 | 147.3 | 0.6742 | 21.188631945 | 62.330841563 | 0.3399 | False | infeasible_on_corrected_btc |
| 8 | Fort Nelson | btc_managed_natural | 632.6 | 550.2 | 0.5215 | 45.59094163 | 270.769984305 | 0.1684 | False | infeasible_on_corrected_btc |
| 9 | Invermere | btc_young_au | 89.4 | 70.2 | 0.4551 | 12.007765864 | 32.776063771000004 | 0.3664 | False | infeasible_on_corrected_btc |
| 10 | Kalum | btc_young_au | 80.2 | 68.7 | 0.3445 | 9.853288981 | 44.609528438 | 0.2209 | False | infeasible_on_corrected_btc |
| 11 | Kamloops | btc_young_au | 408.4 | 346.2 | 0.658 | 43.609574711 | 168.19651742300002 | 0.2593 | False | infeasible_on_corrected_btc |
| 12 | Kispiox | btc_young_au | 161.6 | 107.6 | 0.1163 | 13.575415967 | 133.654337519 | 0.1016 | False | infeasible_on_corrected_btc |
| 13 | Kootenay Lake | btc_young_au | 111.4 | 78.0 | 0.4197 | 11.786293197 | 42.490839552000004 | 0.2774 | False | infeasible_on_corrected_btc |
| 14 | Lakes | btc_young_au | 157.8 | 96.5 | 0.1906 | 12.328224147 | 44.6235696 | 0.2763 | False | infeasible_on_corrected_btc |
| 15 | Lillooet | btc_young_au | 97.7 | 37.4 | 0.106 | 3.2176021009999998 | 44.728586596 | 0.0719 | False | infeasible_on_corrected_btc |
| 16 | Mackenzie | btc_young_au | 585.7 | 467.7 | 0.4725 | 56.039106638999996 | 413.161543799 | 0.1356 | False | infeasible_on_corrected_btc |
| 17 | Robson Valley | btc_young_au | 68.3 | 27.3 | 0.0815 | 3.660117394 | 80.158234454 | 0.0457 | False | infeasible_on_corrected_btc |
| 18 | Merritt | btc_young_au | 278.2 | 160.2 | 0.2548 | 17.723867821 | 209.64347719600002 | 0.0845 | False | infeasible_on_corrected_btc |
| 20 | Morice | btc_young_au | 373.2 | 294.7 | 0.4711 | 32.276655563 | 249.02474099399998 | 0.1296 | False | infeasible_on_corrected_btc |
| 22 | Okanagan | btc_young_au | 497.0 | 357.8 | 0.4611 | 49.155976203 | 174.439565165 | 0.2818 | False | infeasible_on_corrected_btc |
| 23 | 100 Mile House | btc_young_au | 281.6 | 217.1 | 0.4063 | 26.906883962000002 | 104.39697622 | 0.2577 | False | infeasible_on_corrected_btc |
| 24 | Prince George | btc_young_au | 1,759.5 | 1,301.3 | 0.3115 | 136.868776423 | 832.9195785 | 0.1643 | False | infeasible_on_corrected_btc |
| 25 | Haida Gwaii | btc_young_au | 96.1 | 96.1 | 1.0 | 20.634812461 | 96.357894183 | 0.2141 | False | tsr_stock_floor_failed |
| 26 | Quesnel | btc_young_au | 403.2 | 331.5 | 0.4439 | 29.053839716 | 151.69945547999998 | 0.1915 | False | infeasible_on_corrected_btc |
| 27 | Revelstoke | btc_existing_managed | 42.4 | 34.6 | 0.3709 | 4.17392267 | 10.03 | 0.4161 | False | infeasible_on_corrected_btc |
| 29 | Williams Lake | btc_young_au | 524.2 | 388.6 | 0.355 | 68.91935070000001 | 218.966746386 | 0.3147 | False | infeasible_on_corrected_btc |
| 30 | Fraser | btc_young_au | 252.0 | 252.0 | 1.0 | 36.804756382 | 86.170320924 | 0.4271 | False | tsr_stock_floor_failed |
| 31 | Soo | btc_young_au | 113.5 | 61.3 | 0.2662 | 6.542783577 | 33.68965489 | 0.1942 | False | infeasible_on_corrected_btc |
| 38 | Arrowsmith | btc_young_au | 79.1 | 79.1 | 1.0 | 11.23125742 | 26.275635403000003 | 0.4274 | False | tsr_stock_floor_failed |
| 39 | Sunshine Coast | btc_young_au | 275.7 | 269.2 | 0.7146 | 23.423620996 | 117.649747491 | 0.1991 | False | infeasible_on_corrected_btc |
| 40 | Fort St. John | btc_young_au | 375.8 | 363.6 | 0.596 | 26.263755572 | 259.37795619 | 0.1013 | False | infeasible_on_corrected_btc |
| 41 | Dawson Creek | btc_young_au | 292.6 | 190.2 | 0.2074 | 33.55254368 | 170.071480476 | 0.1973 | False | infeasible_on_corrected_btc |
| 43 | Nass | btc_young_au | 95.7 | 84.5 | 0.1141 | 17.718914223000002 | 134.27402165200002 | 0.132 | False | infeasible_on_corrected_btc |
| 44 | Pacific | btc_young_au | 123.4 | 109.3 | 0.5342 | 11.935810892000001 | 39.778400048 | 0.3001 | False | infeasible_on_corrected_btc |
| 45 | Cascadia | btc_young_au | 60.3 | 44.3 | 0.2793 | 6.15577788 | 21.462866088 | 0.2868 | False | infeasible_on_corrected_btc |
| 48 | North Island | btc_young_au | 237.1 | 184.6 | 0.5201 | 19.237531420000003 | 57.267627387999994 | 0.3359 | False | infeasible_on_corrected_btc |

## Disposition counts

- `infeasible_on_corrected_btc`: 29
- `tsr_stock_floor_failed`: 5

The five instances whose annual targets are met still fail the 90%
final-stock floor; they are **not** TSR-faithful. The 29 target
failures are infeasible on the corrected BTC curves. Both groups are
explicitly dispositioned, not validated.

Resolving them requires a TSR decision: revise the AAC/stock-floor
target, or accept a lower sustainable harvest. No further code-only
fix can make the current targets feasible on these yields.
