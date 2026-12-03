# Mill-gate WTP accounting and forced-harvest profit ladder

## Boundary

The max-profit case now stops at the mill gate:

```text
net revenue = fibre payment at the mill gate
              - harvest cost - road cost - haul cost
```

Lumber, pulp, paper, panel production and downstream sales are outside the
model.  Each mill's maximum fibre payment is pre-computed from its **own**
CLEWs processing-line operating cost and the output price table.

## Per-facility WTP

`scripts/build_mill_wtp.py` writes
`data/supply_chain/facilities/mill_wtp.csv`.  Unit conversions are explicit:

```text
$/mbf      -> x 0.212 mbf/m3 log
$/m3       -> as reported
cad/admt   -> x 0.92 admt pulp/odt chip
$/odt      -> x 0.97 odt pellet/odt residue
$/kwh      -> x 3,888.9 kwh/odt hogfuel
```

The table keeps each facility's raw line cost and raw WTP.  Medians:

| Class | Own line cost | Raw WTP | WTP at 50% conversion-cost share |
|---|---:|---:|---:|
| Sawmill | 33.04 $/m3 (155.85 $/mbf) | 116.56 | 133.08 |
| Plywood | 195.18 $/m3 | 11.82 | 109.41 |
| OSB | 145.49 $/m3 | 61.51 | 134.25 |
| Pulp | 272.77 cad/admt | -118.14 | 10.81 |

Plywood WTP ranges from -16.91 to 78.52 across facilities; OSB is 61.51; pulp
raw WTP is negative because the processing-line cost is an all-in cost.  The
50% conversion-cost share is the flexible parameter: it treats half of the
all-in line cost as conversion and half as the fibre-cost component already
embedded in the line cost.

## Calibration

The realized fibre price is `bid_share × WTP`.  `bid_share` is the flexible
market-power parameter.

```text
conversion-cost share       0.50
calibrated bid share        0.678841
unconstrained max profit    23,183,992 m3/yr  = 51.52% of 45M AAC
net revenue                 279,967,305 CAD/yr
active TSAs / mills         30 / 78
```

The 50% BAU reference (nonlinear harvest target at 22.5M m3/yr) has net
revenue 279,967,277 CAD/yr, within 0.0001% of the unconstrained calibration
point.  The calibrated max-profit harvest is therefore ~50% of AAC; it lands at
51.5% because the LP solution jumps between discrete TSA-mill combinations.

## Nonlinear goal-programming ladder

The 50–75% levels are **squared-deviation nonlinear targets**, not hard
equality constraints.  The model minimises

```text
-profit + penalty * (harvest - target)^2
```

subject to the TSA and mill constraints, with `penalty = 1e-3`.  This is the
aggregate equivalent of a WS4 `shape: non_linear` target.  The harvested volume
stays within 0.05% of each target.

| Harvest level | Harvest m3/yr | Target m3/yr | Net revenue CAD/yr | Profit drop CAD/yr | Drop vs 50% |
|---:|---:|---:|---:|---:|---:|
| 50% | 22,499,992 | 22,500,000 | 279,968,220 | 0 | 0.00% |
| 55% | 24,746,076 | 24,750,000 | 274,222,611 | 5,745,608 | 2.05% |
| 60% | 26,991,986 | 27,000,000 | 247,206,686 | 32,761,533 | 11.70% |
| 65% | 29,235,603 | 29,250,000 | 196,026,532 | 83,941,688 | 29.98% |
| 70% | 31,483,989 | 31,500,000 | 126,766,538 | 153,201,681 | 54.72% |
| 75% | 33,732,935 | 33,750,000 | 51,904,053 | 228,064,167 | 81.46% |

Forcing the 75% mandate costs about **228.1M CAD/yr**, or **81.5%** of the 50%
BAU profit, under these assumptions.

## Local profit drop

QP local TSA-level drops from 50% to 75%:

| TSA | Net at 50% | Net at 75% | Drop | Drop % |
|---|---:|---:|---:|---:|
| Williams Lake | 22.69M | -7.29M | 29.99M | 132.1% |
| Okanagan | 29.98M | 5.89M | 24.09M | 80.3% |
| Fort Nelson | 0.00M | -22.26M | 22.26M | n/a at 50% |
| Kamloops | 24.65M | 3.58M | 21.07M | 85.5% |
| Merritt | 11.39M | -0.03M | 11.42M | 100.3% |
| Mackenzie | 0.00M | -10.79M | 10.79M | n/a at 50% |
| Great Bear Rainforest South | 0.00M | -10.30M | 10.30M | n/a at 50% |
| Great Bear Rainforest North | 0.00M | -9.75M | 9.75M | n/a at 50% |
| 100 Mile House | 11.05M | 1.67M | 9.38M | 84.9% |
| North Island | 0.40M | -8.14M | 8.55M | 2,120% |

Where the 50% base is zero, the absolute drop is the meaningful number.

## WS4 nonlinear target validation

The 75% floor was also written as an active WS4 target:

```yaml
- account: product.HarvestedVolume.managed.Total.CC
  period: 1
  period_width: 1
  minimum: 375000.0
  shape: non_linear
  active: true
  min_weight: 10.0
```

`ws4 optimize` on the TSA 01 expanded pilot met the 75% floor in 9 of 10
periods; the one shortfall was 369,390 m3 against 375,000 m3 (penalty 839). This
validates the WS4 encoding of the ladder floor.  The full provincial ladder is
solved with the squared-deviation QP because a 37-TSA WS4 goal program is not
tractable in one run.

## Files

```text
data/supply_chain/facilities/mill_wtp.csv
data/supply_chain/facilities/mill_wtp_summary.json
data/supply_chain/portfolio/wtp_scenarios.json
data/supply_chain/portfolio/wtp_qp_profit_drop.csv
data/supply_chain/portfolio/wtp_qp_local_profit_drop.csv
data/supply_chain/portfolio/wtp_qp_flows_50.csv ... wtp_qp_flows_75.csv
scripts/build_mill_wtp.py
scripts/run_wtp_scenarios.py
scenarios/industrial/tsa-01/targets_ws4_75_harvest_only.yaml
```

## Caveats

- WTP is a maximum, not an observed price.  The 0.679 bid share and 0.50
  conversion-cost share are calibrated planning assumptions.
- The processing-line costs are treated as all-in; the 50% share is a flexible
  split between conversion and embedded fibre cost.
- Pulp logs at sawmills use a 50% WTP haircut.
- The ladder is a static comparative exercise; it does not model mill closures,
  capacity investment, or market-price feedback.
