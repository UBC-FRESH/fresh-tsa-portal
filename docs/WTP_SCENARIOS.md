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

The table keeps each facility's raw line cost and raw WTP.  The Scenario Lab
default cost share is 0.40; the table is the 0.38 reference calibration used to
compare mill classes.  Medians:

| Class | Own line cost | Raw WTP | WTP at 0.38 reference cost share |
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

The 37 TSA tranches total **1,746,805 m³/yr** with a volume-weighted full-WTP
net margin of **31.213 CAD/m³**.  The full table is
`data/supply_chain/portfolio/real_marginal_supply.csv`.

The Scenario Lab uses the tranche table directly in the quadratic goal program:

* each tranche's margin is recomputed at the current bid share:
  `bid_share * weighted_wtp - upstream_cost`;
* tranches are sorted by margin and dispatched in merit order;
* the accessible tranche volume is capped at **50,000 m³/yr**;
* the legacy linear backstop remains selectable as `marginal_source=legacy`.

The transport layer is now the full-TSA route matrix
`data/supply_chain/portfolio/tsa_facility_routes.csv`: Dijkstra distances from
every WTP facility connector to the 40-block demand sample, volume-weighted per
TSA.  It has **4,954 real-graph rows** for the 33 full-TSA bundles, 62
Euclidean fallback rows for facilities outside the connected graph component,
and 608 documented portfolio fallback rows for TSAs 23/27/46/47.

```text
tranches                    37
potential                   1,746,805 m3/yr
accessible cap                 50,000 m3/yr
marginal supply at 50%         50,000 m3/yr
marginal supply at 75%         50,000 m3/yr
BAU net                     128,255,453 CAD/yr
75% net                     -126,222,058 CAD/yr
profit drop                 254,477,511 CAD/yr
```

The 75% profit drop is **-0.16%** versus the published ladder.  BAU net is
**-31.1%** versus the old synthetic-circuity BAU because the real road
distances are longer; the BAU harvest remains 50% of 45M.  Lower 55-70% levels
run below the legacy ladder as the real transport cost curve enters.  The parity
record is `data/supply_chain/portfolio/wtp_recalibration.json
data/supply_chain/portfolio/tsa_facility_routes.csv
data/supply_chain/portfolio/tsa_facility_routes.json`.

The bid/cost pair is **0.624 bid share, 0.40 conversion-cost share**.  The
50,000 m³/yr cap and the route matrix carry the real-route recalibration; the
real tranche volumes and relative margins are unchanged.

## Nonlinear goal-programming ladder

The 50–75% levels are **squared-deviation nonlinear targets**:

```text
minimise  -profit + 1e-3 * (harvest - target)^2
```

subject to the TSA and mill constraints.  Harvest stays within 0.08% of each
target.  This is the aggregate equivalent of a WS4 `shape: non_linear` target.

| Level | Harvest m3/yr | Net revenue CAD/yr | Profit drop CAD/yr | Drop vs 50% |
|---:|---:|---:|---:|---:|
| 50% | 22,498,471 | 128,255,453 | 0 | 0.00% |
| 55% | 24,747,672 | 119,962,097 | 8,293,356 | 6.47% |
| 60% | 26,991,015 | 95,679,377 | 32,576,076 | 25.40% |
| 65% | 29,233,964 | 38,139,128 | 90,116,325 | 70.26% |
| 70% | 31,481,646 | -42,250,838 | 170,506,290 | 132.94% |
| 75% | 33,731,118 | -126,222,058 | 254,477,511 | 198.41% |

Forcing the 75% mandate costs about **254.5M CAD/yr**, or **198.4%** of the 50%
BAU profit; this is within 1% of the published **254.9M CAD/yr** estimate.  At 75% the industry net revenue is negative under these
assumptions, so the relative drop exceeds 100%.

## Local profit drop

QP local TSA-level drops from 50% to 75%:

| TSA | Net at 50% | Net at 75% | Drop | Drop % |
|---|---:|---:|---:|---:|
| Fort Nelson | 0.00M | -34.91M | 34.91M | n/a at 50% |
| Quesnel | 13.84M | -14.73M | 28.57M | 206.4% |
| Okanagan | 19.19M | -9.18M | 28.37M | 147.8% |
| Kamloops | 12.04M | -12.24M | 24.28M | 201.6% |
| North Island | 0.00M | -14.27M | 14.28M | n/a at 50% |
| Fraser | 6.36M | -7.08M | 13.45M | 211.3% |
| Great Bear Rainforest North | 0.00M | -11.96M | 11.96M | n/a at 50% |
| Cranbrook | 2.36M | -8.84M | 11.20M | 474.8% |
| Prince George | -4.75M | -15.10M | 10.34M | -217.5% |
| 100 Mile House | 7.69M | -2.54M | 10.23M | 133.1% |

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
data/supply_chain/portfolio/tsa_facility_routes.csv
data/supply_chain/portfolio/tsa_facility_routes.json
scripts/build_mill_wtp.py
scripts/calibrate_wtp.py
scripts/build_real_marginal_supply.py
scripts/recalibrate_wtp_real.py
scripts/run_tranche_ladder.py
scripts/run_wtp_scenarios.py  (delegates to the tranche ladder unless --legacy-linear)
scripts/rebuild_real_block_routes.py
scripts/annotate_road_scope.py
scripts/build_tsa_facility_routes.py
scenarios/industrial/tsa-01/targets_ws4_75_harvest_only.yaml
```

## Caveats

- WTP is a maximum, not an observed price.  The 0.40 conversion-cost share and
  0.624 bid share are calibrated planning assumptions.
- The marginal volume is a documented NTHLB proxy, not a spatial operability
  inventory.  The 5% operable fraction and the 50,000 m3/yr accessible cap are
  planning assumptions; the tranche volumes and relative margins are real.
- The 55-70% ladder levels run below the legacy ladder as the real transport
  cost curve enters; the 50% BAU volume and 75% endpoint meet the parity tests.
- The 33 full-TSA route rows are real graph paths plus documented potential
  bridges.  TSAs 23/27/46/47 use documented fallback rows.
- The processing-line costs are treated as all-in; the 38% share is a flexible
  split between conversion and embedded fibre cost.
- Pulp logs at sawmills use a 50% WTP haircut.
- The ladder is a static comparative exercise; it does not model mill closures,
  capacity investment, or market-price feedback.
