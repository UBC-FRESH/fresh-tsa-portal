# TSR fidelity audit and dispositions

Audited: **34**  •  TSR-faithful validated: **3**  •  Landbase partial: **1**  •  Target mislabel: **1**  •  Infeasible: **29**

The 90% final-stock column is a **diagnostic**, not the binding TSA 07
standard: TSA 07 itself ends at 0.129 of initial stock.
The five annual-feasible builds were previously mis-dispositioned on that
diagnostic. Three have official landbases and are validated here. TSA 04's
`aflb_ha` target is the TSA gross area, not the forested AFLB: the target is
3,023,269 while the official forested AFLB is 2,504,089, so its model was
scaled to the gross and its annual result is not a valid official-landbase
validation. TSA 38's official THLB is 54,444 against a 64,765 target (84.1%),
so it remains landbase-partial.

| TSA | Name | Tier | Target Mm3 | Scheduled Mm3 | Min ratio | Stock diagnostic | Official AFLB | Official THLB | Disposition |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| 1 | Arrow | btc_young_au | 125.6 | 69.5 | 0.1314 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 2 | Boundary | tsr_faithful | 145.4 | 145.5 | 1.0 | 0.844 | 100.1% | 101.5% | tsr_faithful_validated |
| 3 | Bulkley | btc_young_au | 163.1 | 105.5 | 0.397 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 4 | Cassiar | btc_young_au | 33.1 | 33.2 | 1.0 | 0.842 | 82.8% | 98.5% | target_mislabel |
| 5 | Cranbrook | btc_young_au | 164.9 | 147.3 | 0.6742 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 8 | Fort Nelson | btc_managed_natural | 632.6 | 550.2 | 0.5215 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 9 | Invermere | btc_young_au | 89.4 | 70.2 | 0.4551 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 10 | Kalum | btc_young_au | 80.2 | 68.7 | 0.3445 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 11 | Kamloops | btc_young_au | 408.4 | 346.2 | 0.658 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 12 | Kispiox | btc_young_au | 161.6 | 107.6 | 0.1163 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 13 | Kootenay Lake | btc_young_au | 111.4 | 78.0 | 0.4197 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 14 | Lakes | btc_young_au | 157.8 | 96.5 | 0.1906 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 15 | Lillooet | btc_young_au | 97.7 | 37.4 | 0.106 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 16 | Mackenzie | btc_young_au | 585.7 | 467.7 | 0.4725 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 17 | Robson Valley | btc_young_au | 68.3 | 27.3 | 0.0815 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 18 | Merritt | btc_young_au | 278.2 | 160.2 | 0.2548 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 20 | Morice | btc_young_au | 373.2 | 294.7 | 0.4711 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 22 | Okanagan | btc_young_au | 497.0 | 357.8 | 0.4611 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 23 | 100 Mile House | btc_young_au | 281.6 | 217.1 | 0.4063 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 24 | Prince George | btc_young_au | 1,759.5 | 1,301.3 | 0.3115 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 25 | Haida Gwaii | tsr_faithful | 96.1 | 96.1 | 1.0 | 0.497 | 100.0% | 100.0% | tsr_faithful_validated |
| 26 | Quesnel | btc_young_au | 403.2 | 331.5 | 0.4439 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 27 | Revelstoke | btc_existing_managed | 42.4 | 34.6 | 0.3709 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 29 | Williams Lake | btc_young_au | 524.2 | 388.6 | 0.355 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 30 | Fraser | tsr_faithful | 252.0 | 252.0 | 1.0 | 0.552 | 96.6% | 99.0% | tsr_faithful_validated |
| 31 | Soo | btc_young_au | 113.5 | 61.3 | 0.2662 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 38 | Arrowsmith | btc_young_au | 79.1 | 79.1 | 1.0 | 0.666 | 100.0% | 84.1% | landbase_partial |
| 39 | Sunshine Coast | btc_young_au | 275.7 | 269.2 | 0.7146 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 40 | Fort St. John | btc_young_au | 375.8 | 363.6 | 0.596 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 41 | Dawson Creek | btc_young_au | 292.6 | 190.2 | 0.2074 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 43 | Nass | btc_young_au | 95.7 | 84.5 | 0.1141 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 44 | Pacific | btc_young_au | 123.4 | 109.3 | 0.5342 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 45 | Cascadia | btc_young_au | 60.3 | 44.3 | 0.2793 | n/a | n/a | n/a | infeasible_on_corrected_btc |
| 48 | North Island | btc_young_au | 237.1 | 184.6 | 0.5201 | n/a | n/a | n/a | infeasible_on_corrected_btc |

## Disposition counts

- `infeasible_on_corrected_btc`: 29
- `tsr_faithful_validated`: 3
- `target_mislabel`: 1
- `landbase_partial`: 1

The 29 infeasible instances are genuine target failures on the corrected
BTC curves. Resolving those requires a TSR decision on the AAC or yield
assumptions; the three new validations show the build/scenario pipeline is
not TSA-07-only.
