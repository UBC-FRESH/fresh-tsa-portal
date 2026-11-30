# TSA base-case rollout

200-year horizon, 20 ten-year accounting periods.

Level targets are minimum-only aspirations. Flat profiles add a dominant
±5% even-flow band. The base case does not impose an arbitrary stock floor;
the stock column is a separate diagnostic against 90% of initial managed stock.
The state-watch engine is single-core; `objective` is the verified weighted
penalty, and `exact` means the reported state objective replays exactly.

| TSA | Name | Engine | Iterations | Objective | Exact | Levels below | Stock floor | Final stock/initial |
|---|---|---|---:|---:|---|---:|---|---:|
| 1 | Arrow | state | 94,474 | 0.000 | True | 0 | True | 1.2296 |
| 2 | Boundary | state | 100,000 | 0.000 | True | 0 | True | 1.4803 |
| 3 | Bulkley | state | 89,724 | 0.000 | True | 0 | True | 1.0131 |
| 4 | Cassiar | state | 100,000 | 0.000 | True | 0 | True | 1.2910 |
| 5 | Cranbrook | state | 57,241 | 0.000 | True | 0 | True | 1.4926 |
| 7 | Golden | state | 898,172 | 0.000 | True | 0 | True | 1.1976 |
| 8 | Fort Nelson | state | 32,672 | 0.000 | True | 0 | False | 0.5595 |
| 9 | Invermere | state | 66,641 | 0.000 | True | 0 | True | 1.6947 |
| 10 | Kalum | state | 100,000 | 0.000 | True | 0 | True | 0.9683 |
| 11 | Kamloops | state | 76,153 | 0.000 | True | 0 | True | 1.5704 |
| 12 | Kispiox | state | 100,000 | 0.000 | True | 0 | True | 1.0100 |
| 13 | Kootenay Lake | state | 69,304 | 0.000 | True | 0 | True | 1.4721 |
| 14 | Lakes | state | 62,621 | 0.000 | True | 0 | True | 1.1724 |
| 15 | Lillooet | state | 61,562 | 0.000 | True | 0 | True | 1.1508 |
| 16 | Mackenzie | state | 59,412 | 0.000 | True | 0 | True | 1.1639 |
| 17 | Robson Valley | state | 100,000 | 0.000 | True | 0 | True | 1.0964 |
| 18 | Merritt | state | 86,058 | 0.000 | True | 0 | True | 1.4432 |
| 20 | Morice | state | 74,103 | 0.000 | True | 0 | True | 1.1514 |
| 22 | Okanagan | state | 45,038 | 0.000 | True | 0 | True | 1.4024 |
| 23 | 100 Mile House | state | 75,102 | 0.000 | True | 0 | True | 1.5176 |
| 24 | Prince George | state | 48,974 | 0.000 | True | 0 | True | 0.9737 |
| 25 | Haida Gwaii | state | 60,409 | 0.000 | True | 0 | True | 1.1278 |
| 26 | Quesnel | state | 64,335 | 0.000 | True | 0 | True | 1.5735 |
| 27 | Revelstoke | state | 100,000 | 0.000 | True | 0 | True | 1.5167 |
| 29 | Williams Lake | state | 245,532 | 0.000 | True | 0 | True | 1.5373 |
| 30 | Fraser | state | 98,269 | 0.000 | True | 0 | True | 1.5623 |
| 31 | Soo | state | 263,391 | 0.000 | True | 0 | True | 1.3346 |
| 38 | Arrowsmith | state | 90,553 | 0.000 | True | 0 | True | 1.1821 |
| 39 | Sunshine Coast | state | 100,000 | 0.000 | True | 0 | True | 1.5322 |
| 40 | Fort St. John | state | 277,338 | 0.000 | True | 0 | True | 1.1117 |
| 41 | Dawson Creek | state | 100,000 | 0.000 | True | 0 | True | 1.3688 |
| 43 | Nass | state | 100,000 | 0.000 | True | 0 | True | 1.1026 |
| 44 | Pacific | state | 241,259 | 0.000 | True | 0 | True | 1.4499 |
| 45 | Cascadia | state | 234,621 | 0.000 | True | 0 | True | 1.2382 |
| 48 | North Island | state | 166,977 | 0.000 | True | 0 | True | 1.4857 |

TSA 08 is the expected exception: its published base case draws managed stock to 56% of initial, so it fails the 90% diagnostic but meets its published profile. TSA 07 now converges at 0.0 with the corrected seed.
