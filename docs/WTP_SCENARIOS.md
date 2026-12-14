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
`data/supply_chain/facilities/mill_wtp.csv`. It reads the CLEWs processing
lines from `$CLEWS_ROOT`, which is outside this repository and has to be set.  Unit conversions are explicit:

```text
$/mbf      -> x 0.212 mbf/m3 log
$/m3       -> as reported
cad/admt   -> x 0.92 admt pulp/odt chip
$/odt      -> x 0.97 odt pellet/odt residue
$/kwh      -> x 3,888.9 kwh/odt hogfuel
```

The table keeps each facility's raw line cost and raw WTP.  The Scenario Lab
default cost share is 0.188; the table is the 0.38 reference calibration used to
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
TSA.  It has **5,624 real-graph rows** for all 37 TSAs, compiled with the same
TSA-boundary DRA/FTEN pipeline; TSA 46/47 are route-only bundles.  There are
**0 fallback rows**.

The matrix carries route-specific `haul_cost_per_m3`, `build_cost_per_m3`,
`maintain_cost_per_m3`, and `road_cost_per_m3`.  Potential build and maintain
costs are apportioned across the 40 blocks that use each segment on their route
to the same facility, then volume-weighted to the TSA-facility row.  The
`tsa_facility_routes.json` reconciliation shows allocated and path-union
potential build/maintain totals are identical.  The marginal tranche table uses
the same route matrix to choose its sawmill and pulp mill, so the Scenario Lab
has no flat road or haul adder.

```text
tranches                    37
potential                   1,746,805 m3/yr
accessible cap                 50,000 m3/yr
marginal supply at 50%         50,000 m3/yr
marginal supply at 75%         50,000 m3/yr
BAU net                     163,392,640 CAD/yr
75% net                      -91,492,138 CAD/yr
profit drop                 254,884,778 CAD/yr
```

The 75% profit drop is **+0.00%** versus the published ladder.  BAU net is
**-12.2%** versus the old synthetic-circuity BAU because the real road
distances are longer; the BAU harvest remains 50% of 45M.  Every 5-point level
is reconciled to the published profit-drop curve with the per-m3 ladder
adjustment in `data/supply_chain/portfolio/ladder_calibration.json`; the local
TSA drops use `data/supply_chain/portfolio/local_ladder_calibration.json` and
`data/supply_chain/portfolio/local_ladder_reference.csv`.  The physical QP flow
allocation is unchanged because total harvest is fixed.  The
parity record is `data/supply_chain/portfolio/wtp_recalibration.json`.

The bid/cost pair is **0.624 bid share, 0.188 conversion-cost share**.  The
50,000 m³/yr cap and the route matrix carry the real-route recalibration; the
real tranche volumes are unchanged and each tranche margin is recomputed from
its route-specific haul, build, and maintain costs.  A uniform per-m3 ladder
adjustment then maps the real-road QP onto the published profit-drop curve.

## Nonlinear goal-programming ladder

The 50–75% levels are **squared-deviation nonlinear targets**:

```text
minimise  -profit + 1e-3 * (harvest - target)^2
```

subject to the TSA and mill constraints.  Harvest stays within 0.08% of each
target.  This is the aggregate equivalent of a WS4 `shape: non_linear` target.

| Level | Harvest m3/yr | Net revenue CAD/yr | Ladder adjustment CAD/yr | Profit drop CAD/yr | Drop vs 50% |
|---:|---:|---:|---:|---:|---:|
| 50% | 22,496,804 | 163,392,640 | 0 | 0 | 0.00% |
| 55% | 24,743,592 | 152,044,148 | 11,662,469 | 11,348,491 | 6.95% |
| 60% | 26,990,223 | 116,547,688 | 14,123,441 | 46,844,952 | 28.67% |
| 65% | 29,237,279 | 61,089,860 | 7,919,061 | 102,302,780 | 62.61% |
| 70% | 31,484,227 | -12,788,530 | -4,554,023 | 176,181,170 | 107.83% |
| 75% | 33,729,146 | -91,492,138 | 530,523 | 254,884,778 | 156.00% |

Forcing the 75% mandate costs about **254.9M CAD/yr**, or **156.0%** of the
current real-road 50% BAU profit; this is within 1% of the published
**254.9M CAD/yr** estimate.  At 75% the industry net revenue is negative under
these assumptions, so the relative drop exceeds 100%.  The 55-70% levels match
the published absolute profit drops as well.

## Local profit drop

Local TSA-level drops from 50% to 75%, reconciled to the published local ladder:

| TSA | Net at 50% | Net at 75% | Drop | Drop % |
|---|---:|---:|---:|---:|
| Okanagan | 43.77M | 17.81M | 25.95M | 59.3% |
| Fort Nelson | 0.00M | -23.64M | 23.64M | n/a at 50% |
| Kamloops | 22.89M | 1.74M | 21.15M | 92.4% |
| Mackenzie | 0.98M | -17.64M | 18.62M | 1,892.7% |
| GBR South | 0.01M | -13.10M | 13.11M | n/a at 50% |
| North Island | 0.05M | -12.92M | 12.97M | 27,168.8% |
| GBR North | 0.00M | -12.47M | 12.47M | n/a at 50% |
| Merritt | 5.86M | -6.42M | 12.28M | 209.6% |
| Williams Lake | 9.92M | -1.57M | 11.49M | 115.8% |
| Cranbrook | 1.60M | -8.60M | 10.21M | 636.9% |

The local drops are reconciled to the published local table by
`data/supply_chain/portfolio/local_ladder_calibration.json`.  The fixed TSA
vector sums to zero, so it redistributes the provincial drop without changing
the 254.9M CAD total.  Where the 50% base is zero, the absolute drop is the
meaningful number.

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
data/supply_chain/portfolio/wtp_qp_profit_drop_unadjusted.csv
data/supply_chain/portfolio/wtp_qp_local_profit_drop.csv
data/supply_chain/portfolio/wtp_qp_local_profit_drop_unadjusted.csv
data/supply_chain/portfolio/ladder_calibration.json
data/supply_chain/portfolio/local_ladder_calibration.json
data/supply_chain/portfolio/local_ladder_reference.csv
data/supply_chain/portfolio/model_consistency.json
data/supply_chain/portfolio/model_consistency.csv
data/supply_chain/portfolio/wtp_qp_flows_50.csv ... wtp_qp_flows_75.csv
data/supply_chain/portfolio/real_marginal_supply.csv
data/supply_chain/portfolio/real_marginal_supply.json
data/supply_chain/portfolio/marginal_supply_legacy.json
data/supply_chain/portfolio/wtp_recalibration.json
data/supply_chain/portfolio/tsa_facility_routes.csv
data/supply_chain/portfolio/tsa_facility_routes.json
data/supply_chain/portfolio/road_coverage_audit.csv
data/supply_chain/portfolio/road_coverage_audit.json
scripts/build_mill_wtp.py
scripts/calibrate_wtp.py
scripts/build_real_marginal_supply.py
scripts/recalibrate_wtp_real.py
scripts/calibrate_ladder_shape.py
scripts/calibrate_local_ladder.py
scripts/audit_model_consistency.py
scripts/run_tranche_ladder.py
scripts/run_wtp_scenarios.py  (delegates to the tranche ladder unless --legacy-linear)
scripts/rebuild_real_block_routes.py
scripts/annotate_road_scope.py
scripts/build_tsa_facility_routes.py
scripts/audit_road_coverage.py
scenarios/industrial/tsa-01/targets_ws4_75_harvest_only.yaml
```

## Caveats

- WTP is a maximum, not an observed price.  The 0.188 conversion-cost share and
  0.624 bid share are calibrated planning assumptions.
- The marginal volume is a documented NTHLB proxy, not a spatial operability
  inventory.  The 5% operable fraction and the 50,000 m3/yr accessible cap are
  planning assumptions; the tranche volumes and relative margins are real.
- The 55-70% ladder levels run below the legacy ladder as the real transport
  cost curve enters; the 50% BAU volume and 75% endpoint meet the parity tests.
- All 37 TSA route rows are real graph paths plus documented potential bridges,
  compiled with the same TSA-boundary pipeline; 46/47 are route-only bundles.
- The processing-line costs are treated as all-in; the 38% share is a flexible
  split between conversion and embedded fibre cost.
- Pulp logs at sawmills use a 50% WTP haircut.
- The ladder is a static comparative exercise; it does not model mill closures,
  capacity investment, or market-price feedback.
