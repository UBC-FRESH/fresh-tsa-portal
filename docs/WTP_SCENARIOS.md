# Mill-gate WTP accounting and forced-harvest profit ladder

## Boundary

The max-profit case now stops at the mill gate:

```text
net revenue = fibre payment at the mill gate
              - harvest cost - road cost - haul cost
```

Lumber, pulp, paper, panel production and downstream sales are outside the
model.  The mill's maximum fibre payment is pre-computed from its CLEWs
processing lines, recovery coefficients, and output prices.

## Per-mill WTP

`scripts/build_mill_wtp.py` writes
`data/supply_chain/facilities/mill_wtp.csv`.

| Class | Output revenue per m3 fibre | Conversion cost | WTP |
|---|---:|---:|---:|
| Sawmill | 149.60 | 33.04 | 116.56 |
| Plywood | 207.00 | 41.38 | 165.62 |
| OSB | 207.00 | 30.85 | 176.16 |
| Pulp | 147.20 | 35.00 | 112.20 |

Sawmill WTP uses 0.50 m3 lumber + 0.20 odt chips + 0.09 odt sawdust per m3 log.
Plywood/OSB use 0.50 m3 panel + 0.20 odt chips.  Pulp uses 0.92 odt pulp per odt
chip and the CLEWs BC-mini conversion cost; the processing-line cost is treated
as an all-in cost and is not used as a conversion cost.

Pulp logs at a sawmill are valued at 50% of the sawmill WTP because they do not
earn the full lumber recovery.

## Calibration

The realized fibre price is `bid_share × WTP`.  `bid_share` is the flexible
market-power parameter: WTP is the maximum the mill can pay, while the actual
negotiated price is a share of it.

```text
calibrated bid share        0.718163
unconstrained max profit    22,922,870 m3/yr  = 50.94% of 45M AAC
net revenue                 304,419,912 CAD/yr
active TSAs / mills         29 / 83
```

The 50% BAU reference (equality at 22.5M m3/yr) has net revenue 304,419,596
CAD/yr, within 0.0001% of the unconstrained calibration point.

## Forced-harvest ladder

The 55–75% levels are equality constraints on total harvest.  The model
maximises the same WTP net revenue, so the only change is the forced use of
higher-cost or lower-WTP fibre.

| Harvest level | Harvest m3/yr | Net revenue CAD/yr | Profit drop CAD/yr | Drop vs 50% |
|---:|---:|---:|---:|---:|
| 50% | 22,500,000 | 304,419,596 | 0 | 0.00% |
| 55% | 24,750,000 | 302,360,271 | 2,059,325 | 0.68% |
| 60% | 27,000,000 | 295,464,987 | 8,954,609 | 2.94% |
| 65% | 29,250,000 | 280,768,005 | 23,651,591 | 7.77% |
| 70% | 31,500,000 | 252,537,497 | 51,882,099 | 17.04% |
| 75% | 33,750,000 | 212,888,410 | 91,531,186 | 30.07% |

The 75% mandate costs about **91.5M CAD/yr** of industry net revenue, or
**30.1%** of the 50% BAU profit, under these assumptions.

## Local profit drop

Largest absolute TSA-level drops from 50% to 75%:

| TSA | Net at 50% | Net at 75% | Drop | Drop % |
|---|---:|---:|---:|---:|
| Dawson Creek | 36.87M | 6.07M | 30.80M | 83.5% |
| Mackenzie | 0.00M | -19.87M | 19.87M | n/a (inactive at 50%) |
| Prince George | 11.43M | 0.69M | 10.74M | 93.9% |
| Pacific | 0.00M | -9.78M | 9.78M | n/a (inactive at 50%) |
| Okanagan | 61.20M | 51.64M | 9.56M | 15.6% |
| Fraser | 13.50M | 4.57M | 8.93M | 66.2% |
| North Island | 0.06M | -7.86M | 7.93M | 12,681% |
| Great Bear Rainforest North | 0.00M | -6.10M | 6.10M | n/a (inactive at 50%) |
| Quesnel | 18.60M | 12.75M | 5.86M | 31.5% |
| Merritt | 5.82M | 2.99M | 2.83M | 48.6% |

Where the 50% net is zero, the percentage is not meaningful; the absolute drop
is the relevant number.

## Files

```text
data/supply_chain/facilities/mill_wtp.csv
data/supply_chain/facilities/mill_wtp_summary.json
data/supply_chain/portfolio/wtp_scenarios.json
data/supply_chain/portfolio/wtp_profit_drop.csv
data/supply_chain/portfolio/wtp_local_profit_drop.csv
data/supply_chain/portfolio/wtp_flows_bau.csv
data/supply_chain/portfolio/wtp_flows_50.csv ... wtp_flows_75.csv
scripts/build_mill_wtp.py
scripts/run_wtp_scenarios.py
```

## Caveats

- WTP is a maximum, not an observed price.  The 0.718 bid share is calibrated,
  not estimated from mill contracts.
- The pulp conversion cost is a CLEWs BC-mini technology value; the
  processing-line cost is an all-in figure.
- Pulp logs at sawmills use a 50% WTP haircut, a planning assumption.
- The ladder is a static comparative exercise; it does not model mill closures,
  capacity investment, or market-price feedback.
