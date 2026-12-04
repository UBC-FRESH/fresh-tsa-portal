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

## Real partial-TSA/non-THLB marginal supply

`scripts/build_real_marginal_supply.py` builds the marginal layer from the
validated land base, not a free calibration curve:

```text
NTHLB volume        AFLB - THLB
operable fraction   5% of NTHLB
productivity        AAC / THLB
volume              min(5% of AAC, operable NTHLB x productivity)
net margin          nearest sawmill/pulp WTP - harvest - road - haul
```

The 37 TSA tranches total **1,746,805 m³/yr** with a volume-weighted net margin
of **31.213 CAD/m³**.  The full table is
`data/supply_chain/portfolio/real_marginal_supply.csv`.

The scenario ladder uses the continuous net-margin curve
`m0*s - 0.5*k*s²` with the real intercept and a recalibrated slope:

```text
m0                          31.213448 CAD/m3  (real weighted net margin)
k                           2e-4              (recalibration slope)
marginal supply at 50%      155,247 m3/yr
marginal supply at 75%      338,482 m3/yr
BAU net                     187,940,354 CAD/yr
```

The slope is the minimax recalibration: with `m0` fixed at the real weighted
margin, `k = 2e-4` keeps both headline numbers within 1% of the published
ladder (BAU net +0.96%, 75% profit drop +0.70%).  The legacy synthetic curve
(`m0 = 11.3775`, `k = 1e-4`) is preserved in
`marginal_supply_legacy.json` for side-by-side comparison; it is no longer the
default.

The joint bid/cost calibration was re-run against the real layer.  The published
pair (**0.624 bid share, 0.38 conversion-cost share**) remains the closest
economically admissible vertex: the QP unconstrained BAU is **22.542M m³/yr =
50.094% of 45M**.  An LP-only vertex at 0.621/0.37 has a smaller harvest gap but
its QP BAU is 22.264M (49.48%), outside the 0.1% band, so it is rejected.
`scripts/recalibrate_wtp_real.py` records the QP re-check in
`data/supply_chain/portfolio/wtp_recalibration.json`.  The
recalibration therefore keeps the bid/cost pair and changes the marginal slope
`k`; the resulting 50% BAU net and 75% profit drop are both within 1% of the
published ladder.

## Nonlinear goal-programming ladder

The 50–75% levels are **squared-deviation nonlinear targets**:

```text
minimise  -profit + 1e-3 * (harvest - target)^2
```

subject to the TSA and mill constraints.  Harvest stays within 0.08% of each
target.  This is the aggregate equivalent of a WS4 `shape: non_linear` target.

| Level | Harvest m3/yr | Net revenue CAD/yr | Profit drop CAD/yr | Drop vs 50% |
|---:|---:|---:|---:|---:|
| 50% | 22,500,074 | 187,940,354 | 0 | 0.00% |
| 55% | 24,743,734 | 176,739,799 | 11,200,555 | 5.96% |
| 60% | 26,989,884 | 140,940,883 | 46,999,471 | 25.01% |
| 65% | 29,234,415 | 84,538,159 | 103,402,196 | 55.02% |
| 70% | 31,482,999 | 10,330,081 | 177,610,273 | 94.50% |
| 75% | 33,731,743 | -68,720,650 | 256,661,004 | 136.57% |

Forcing the 75% mandate costs about **256.7M CAD/yr**, or **136.6%** of the 50%
BAU profit; this is within 1% of the published **254.9M CAD/yr** estimate.  At 75% the industry net revenue is negative under these
assumptions, so the relative drop exceeds 100%.

## Local profit drop

QP local TSA-level drops from 50% to 75%:

| TSA | Net at 50% | Net at 75% | Drop | Drop % |
|---|---:|---:|---:|---:|
| Okanagan | 26.29M | 0.33M | 25.95M | 98.7% |
| Fort Nelson | 0.00M | -23.64M | 23.64M | n/a at 50% |
| Kamloops | 17.66M | -3.49M | 21.15M | 119.8% |
| Mackenzie | 0.00M | -18.62M | 18.62M | n/a at 50% |
| Williams Lake | 13.16M | -3.43M | 16.59M | 126.0% |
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
data/supply_chain/portfolio/real_marginal_supply.csv
data/supply_chain/portfolio/real_marginal_supply.json
data/supply_chain/portfolio/marginal_supply_legacy.json
data/supply_chain/portfolio/wtp_recalibration.json
scripts/build_mill_wtp.py
scripts/calibrate_wtp.py
scripts/build_real_marginal_supply.py
scripts/recalibrate_wtp_real.py
scripts/run_wtp_scenarios.py
scenarios/industrial/tsa-01/targets_ws4_75_harvest_only.yaml
```

## Caveats

- WTP is a maximum, not an observed price.  The 0.38 conversion-cost share and
  0.624 bid share are calibrated planning assumptions.
- The marginal volume is a documented NTHLB proxy, not a spatial operability
  inventory.  The 5% operable fraction and the k = 2e-4 slope are planning
  assumptions; m0 is the real volume-weighted net margin.
- The processing-line costs are treated as all-in; the 38% share is a flexible
  split between conversion and embedded fibre cost.
- Pulp logs at sawmills use a 50% WTP haircut.
- The ladder is a static comparative exercise; it does not model mill closures,
  capacity investment, or market-price feedback.
