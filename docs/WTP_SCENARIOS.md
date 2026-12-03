# Mill-gate WTP accounting and forced-harvest profit ladder

## Boundary

The max-profit case stops at the mill gate:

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

| Class | Own line cost | Raw WTP | WTP at calibrated 38% cost share |
|---|---:|---:|---:|
| Sawmill | 33.04 $/m3 (155.85 $/mbf) | 116.56 | 137.04 |
| Plywood | 195.18 $/m3 | 11.82 | 132.83 |
| OSB | 145.49 $/m3 | 61.51 | 151.71 |
| Pulp | 272.77 cad/admt | -118.14 | 46.37 |

Plywood raw WTP ranges from -16.91 to 78.52 across facilities; OSB is 61.51;
pulp raw WTP is negative because the processing-line cost is an all-in cost.
The conversion-cost share is the flexible parameter: it separates conversion
cost from the fibre-cost component already embedded in the line cost.

## Joint calibration

`scripts/calibrate_wtp.py` scanned a joint grid of conversion-cost share and
bid share, then refined around the best point:

```text
best grid point: cost share 0.38, bid share 0.624
unconstrained max profit   22,386,339 m3/yr  = 49.75% of 45M AAC
net revenue                185,520,064 CAD/yr
```

A 22.5M m3/yr solution exists on the same near-optimal face:

```text
BAU reference harvest      22,499,945 m3/yr  = 50.00% of 45M AAC
BAU reference net revenue  185,503,558 CAD/yr
unconstrained net revenue  185,520,064 CAD/yr
profit gap                 16,507 CAD/yr = 0.0089%
```

The 50% BAU reference is therefore the near-optimal 22.5M solution, not a
forced target: its profit is within **0.009%** of the unconstrained optimum.
The remaining 0.25% harvest gap is the discrete TSA-supply step in the LP.

## Nonlinear goal-programming ladder

The 50–75% levels are **squared-deviation nonlinear targets**:

```text
minimise  -profit + 1e-3 * (harvest - target)^2
```

subject to the TSA and mill constraints.  Harvest stays within 0.08% of each
target.  This is the aggregate equivalent of a WS4 `shape: non_linear` target.

| Level | Harvest m3/yr | Net revenue CAD/yr | Profit drop CAD/yr | Drop vs 50% |
|---:|---:|---:|---:|---:|
| 50% | 22,499,945 | 185,503,558 | 0 | 0.00% |
| 55% | 24,743,665 | 171,933,437 | 13,570,121 | 7.31% |
| 60% | 26,989,577 | 134,215,984 | 51,287,574 | 27.65% |
| 65% | 29,234,056 | 74,759,729 | 110,743,829 | 59.70% |
| 70% | 31,482,936 | -336,866 | 185,840,424 | 100.18% |
| 75% | 33,731,732 | -80,181,789 | 265,685,346 | 143.22% |

Forcing the 75% mandate costs about **265.7M CAD/yr**, or **143.2%** of the 50%
BAU profit.  At 70% and 75% the industry net revenue is negative under these
assumptions, so the relative drop exceeds 100%.

## Local profit drop

QP local TSA-level drops from 50% to 75%:

| TSA | Net at 50% | Net at 75% | Drop | Drop % |
|---|---:|---:|---:|---:|
| Williams Lake | 13.16M | -15.78M | 28.95M | 219.9% |
| Okanagan | 26.29M | 0.33M | 25.95M | 98.7% |
| Fort Nelson | 0.00M | -23.64M | 23.64M | n/a at 50% |
| Kamloops | 17.66M | -3.49M | 21.15M | 119.8% |
| Mackenzie | 0.00M | -18.62M | 18.62M | n/a at 50% |
| Great Bear Rainforest South | 0.00M | -13.11M | 13.11M | n/a at 50% |
| North Island | 0.16M | -12.82M | 12.97M | 8,349% |
| Great Bear Rainforest North | 0.00M | -12.47M | 12.47M | n/a at 50% |
| Merritt | 7.33M | -4.95M | 12.28M | 167.5% |
| Cranbrook | 4.74M | -5.46M | 10.21M | 215.3% |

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

`ws4 optimize` on the expanded TSA 01 pilot was run at every 5-point level with
the harvest floor encoded as an active nonlinear target:

| Level | Periods met (harvest-only floor) |
|---:|---:|
| 50% | 9 / 10 |
| 55% | 9 / 10 |
| 60% | 8 / 10 |
| 65% | 9 / 10 |
| 70% | 6 / 10 |
| 75% | 4 / 10 |

The 75% equality target (minimum = maximum = 375,000 m3) produced period
harvests from 293,238 to 410,155 m3.  The WS4 metaheuristic is not fully
converged at the higher floors; the target encoding is validated, but the
provincial profit ladder is solved with the squared-deviation QP because a
37-TSA WS4 goal program is not tractable in one run.

## Files

```text
data/supply_chain/facilities/mill_wtp.csv
data/supply_chain/facilities/mill_wtp_summary.json
data/supply_chain/portfolio/wtp_calibration.json
data/supply_chain/portfolio/wtp_calibration_grid.csv
data/supply_chain/portfolio/wtp_scenarios.json
data/supply_chain/portfolio/wtp_qp_profit_drop.csv
data/supply_chain/portfolio/wtp_qp_local_profit_drop.csv
data/supply_chain/portfolio/wtp_qp_flows_50.csv ... wtp_qp_flows_75.csv
scripts/build_mill_wtp.py
scripts/calibrate_wtp.py
scripts/run_wtp_scenarios.py
scenarios/industrial/tsa-01/targets_ws4_75_harvest_only.yaml
```

## Caveats

- WTP is a maximum, not an observed price.  The 0.38 conversion-cost share and
  0.624 bid share are calibrated planning assumptions.
- The processing-line costs are treated as all-in; the 38% share is a flexible
  split between conversion and embedded fibre cost.
- Pulp logs at sawmills use a 50% WTP haircut.
- The ladder is a static comparative exercise; it does not model mill closures,
  capacity investment, or market-price feedback.
