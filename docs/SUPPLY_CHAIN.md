# Supply-chain and industrial-licensee scenarios

This layer adds processing facilities, road access, log sorts/prices, and
operational constraints to the TSA base-case portal.  It supports two
industrial-licensee questions:

1. **Minimum delivered cost** — meet mill demand at the lowest harvest, haul,
   road, and mill-gate cost.
2. **Maximum net revenue** — choose the harvest and mill allocation that
   maximises product revenue after those costs.

The block-level pilot is TSA 27 Revelstoke because it has a validated base case,
a DRA route graph, and a local mill set.  The portfolio calibration covers all
35 portal TSAs plus the TSA 46/47 Great Bear Rainforest benchmarks.

## Processing facilities

The mill **specifications** come from the national FCM archive in
`clews-c2070-fresh`:

```text
BC facilities          179
BC processing lines    293
classes                SAW 121, PLY 15, PAP 15, PEL 13, BIO 12, OSB 2, NSP 1
```

`scripts/build_supply_chain_facilities.py` aggregates the processing lines into
facility capacities and operating costs, then crosswalks the BC subset to the
current BC Timber Processing Facilities layer (`GSR_TMBR_PRCSSING_FAC_SV`):

```text
exact MILL_ID matches        14
class/capacity-rank proxy   154
unplaced                     11
```

The proxy is documented in `data/supply_chain/facilities/facility_layer_summary.json`.
It preserves the provincial size distribution but is not a name match.  The
current BC layer supplies coordinates and operating status; the CLEWs archive
supplies the capacity, product, and operating-cost specification.

## Roads

The TSA 27 pilot uses the existing DRA graph assembled in
`femic-tsa27-instance` (706,289 vertices, 708,164 segments).  Every pilot block
gets a **potential spur** to its nearest DRA vertex:

```text
pilot blocks            40
potential spur segments 40
route destinations      6 local CLEWs mills
linkages                40
```

Spurs carry the TSA 23 c5 coefficients:

```text
build      CAD 5,000 / km
maintain   CAD 2,000 / km / period
haul       CAD 0.16 / m3 / km
```

The WS4 route config is `scenarios/industrial/tsa27/ws4_route/route.yaml`.
`ws4 simulate` with the pilot schedule produces the route ledger:

```text
route.Total.build       403,111
route.Total.maintain    161,245
route.Total.haul      3,181,292
mill volume             444,539.7 m3  (matches the pilot volume exactly)
```

The FHOPS scenario carries the same spurs in its `roads` and
`block_road_access` tables.

## Log sorts and prices

`data/supply_chain/sorts/` carries:

```text
log_sorts.csv        sawlog, pulp
sort_recovery.csv    conifer 70/30 sawlog/pulp; hardwood 0/100
product_prices.csv   sawlog 95, pulp 45 CAD/m3 (TSA 27 placeholders)
                     lumber 210 CAD/m3, pulp 160 CAD/odt, pellets 140 CAD/odt,
                     bioenergy 18 CAD/GJ (CLEWs diagnostic markets)
                     plywood/panel 350 CAD/m3 (portal placeholder)
```

The sawlog/pulp split is applied per TSA from its validated base-case species
composition, multiplied by a documented 70% conifer sawlog recovery.  The
portfolio aggregate is 29.57M m3/yr sawlog and 14.80M m3/yr pulp.

## Real-road bundles and real marginal supply

The 33 generic industrial bundles now carry documented DRA/FTEN road graphs
instead of the generic strategic lattice.  Of these, 30 use the real DRA/FTEN
graph plus potential spurs and a 10 km lattice; TSA 04 Cassiar, 08 Fort Nelson,
and 43 Nass have no DRA/FTEN road inside their 40-block AOI and use a connected
potential-only 10 km lattice.  The dedicated TSA 23 c5 and TSA 27 DRA networks
remain the reference cases.

| TSA | Existing DRA/FTEN | Potential spur/lattice | Mills |
|---|---:|---:|---:|
| 01 Arrow | 4,640 | 416 | 7 |
| 02 Boundary | 973 | 254 | 1 |
| 03 Bulkley | 641 | 298 | 3 |
| 04 Cassiar | 0 | 2,873 | 7 |
| 05 Cranbrook | 2,879 | 458 | 7 |
| 07 Golden | 508 | 419 | 5 |
| 08 Fort Nelson | 0 | 2,146 | 8 |
| 09 Invermere | 27 | 377 | 1 |
| 10 Kalum | 1,255 | 494 | 4 |
| 11 Kamloops | 4,558 | 759 | 14 |
| 12 Kispiox | 199 | 419 | 1 |
| 13 Kootenay Lake | 4,447 | 409 | 11 |
| 14 Lakes | 930 | 478 | 8 |
| 15 Lillooet | 506 | 363 | 5 |
| 16 Mackenzie | 245 | 1,507 | 2 |
| 17 Robson Valley | 300 | 387 | 2 |
| 18 Merritt | 1,286 | 381 | 5 |
| 20 Morice | 907 | 466 | 8 |
| 22 Okanagan | 13,734 | 732 | 20 |
| 24 Prince George | 6,969 | 1,929 | 26 |
| 25 Haida Gwaii | 281 | 989 | 3 |
| 26 Quesnel | 1,449 | 597 | 8 |
| 29 Williams Lake | 2,947 | 1,210 | 11 |
| 30 Fraser | 48,139 | 522 | 26 |
| 31 Soo | 813 | 352 | 5 |
| 38 Arrowsmith | 12,233 | 584 | 12 |
| 39 Sunshine Coast | 5,093 | 550 | 11 |
| 40 Fort St. John | 1,738 | 1,149 | 3 |
| 41 Dawson Creek | 1,704 | 789 | 4 |
| 43 Nass | 0 | 431 | 9 |
| 44 Pacific | 10,353 | 320 | 21 |
| 45 Cascadia | 19,248 | 189 | 45 |
| 48 North Island | 813 | 661 | 5 |

The generic road networks total **173,723 segments** (existing plus potential);
with the dedicated TSA 23 and TSA 27 networks the provincial route layer is
**1,347,190 segments**.  `scripts/validate_real_road_bundles.py` checks every
block linkage against the reconstructed road graph: **1,284 of 1,284 blocks**
across the 33 bundles reach a destination.  Each bundle's `summary.json` records
its `road_source`, segment counts, mill count, route-method counts, and fixture
path.  Route destinations are the WFS operating-mill layer within 100 km; where
the WFS layer has no local mill (the potential-only TSAs and some northern
bundles), the bundle's CLEWs facility set is used.  `summary.json` `mills` now
counts the bundle facilities used by the LP, while `road_destinations` records
the WFS route destination count.

`scripts/rebuild_real_block_routes.py` replaces the generic `block_routes.csv`
with shortest paths over the real graphs: **12,341 block-facility pairs**,
11,926 real-graph routes and 415 Euclidean fallbacks.  The industrial
min-cost/max-profit LP and dashboard now use those distances.  The Scenario Lab
defaults to the 37 real NTHLB/partial-TSA tranches (1.746M m³ potential,
31.21 CAD/m³ weighted net margin) with a 310,000 m³/yr accessible cap; the
legacy synthetic backstop is retained for comparison.

## TSA 23 c5 lattice scenario

The second road scenario uses the existing c5 lattice from
`fresh-road/examples/tsa23_c5_network` directly:

```text
segments                 465,263
vertices                  72,299
block linkages           102,128
destinations                   3  (100 Mile House mills)
first-period blocks         1,240  (all linked)
route build            29.36M CAD
route haul            235.55M CAD
route maintain         11.88M CAD
delivered volume       16.67M m3  (matches the TSA 23 first-period target)
```

Run details are in `scenarios/industrial/tsa23/README.md`.

## Block-level TSA 27 scenarios

`scenarios/industrial/tsa27/` contains:

```text
scenario.yaml                50%-demand scenario, all products
scenario_min_cost.yaml       sawlog demand only; pulp optional
scenario_max_profit.yaml     no product minimum; maximise net revenue
targets_ws4.yaml             55 active targets, shape: non_linear
ws4_route/                   route tables and WS4 route config
pilot_schedule.csv           40-block first-period schedule
```

The FHOPS tactical-operational runs:

| Run | Harvest m3 | Sawlog m3 | Pulp m3 | Total cost CAD | Revenue CAD | Net CAD |
|---|---:|---:|---:|---:|---:|---:|
| min cost | 189,630 | 184,532 | 5,098 | 13,184,744 | 15,532,077 | 2,347,333 |
| max profit, log gate | 375,420 | 329,507 | 45,913 | 28,098,519 | 32,355,241 | 4,256,722 |
| max profit, mill margin | 411,220 | 357,504 | 53,716 | 31,875,346 | 44,030,593 | 12,155,247 |

The min-cost run meets the 50% sawlog demand and leaves pulp optional.  The
log-gate max-profit run harvests 84% of the 40-block supply.  The mill-margin
variant uses the CLEWs recovery coefficients and finished-product prices:
sawmill gross revenue CAD 149.60/m3 log, operating cost CAD 33.04/m3 log, net
CAD 116.56/m3; plywood net CAD 165.62/m3; pulp net CAD 25/m3.  It harvests
92.5% of the pilot supply and earns CAD 12.16M net.  All are structural pilots,
not calibrated operating plans.

The WS4 target file has 55 active targets with `shape: non_linear`, including:

```text
product.HarvestedVolume.managed.Total.CC   per-period harvest floor
economic.net                              net-revenue floor
route.Total.build                         road-build ceiling
route.Total.maintain                      road-maintenance ceiling
product.mill_<id>.Yield                   mill-volume floors
```

`ws4 optimize` on the 40-block subset completed with status `ok`; the 300-iteration
pilot does not fully converge, but the target report shows the nonlinear penalties
exercised (`report_targets.csv`) and the route cost
report shows build, haul, and maintenance charges (`route_cost_report.csv`).

## Mill-gate WTP and the 50–75% profit ladder

The max-profit accounting now stops at the mill gate.  Per-mill maximum fibre
WTP is derived from CLEWs processing lines and output prices:

```text
raw median WTP: sawmill 116.56  plywood 11.82  OSB 61.51  pulp -118.14 CAD/m3
38% conversion-cost share: sawmill 137.04  plywood 132.83  OSB 151.71  pulp 46.37
```

The realized fibre price is a calibrated share of WTP.  A cost share of 0.38
and bid share of 0.624 put the unconstrained max-profit at 22.39M m3/yr; a
22.5M solution on the same near-optimal face has a profit gap of only 0.009%,
so it is the 50% BAU reference.  Forcing harvest from 50% to 75% lowers industry
net revenue from 186.2M to -68.7M CAD/yr, a **136.9%** drop under the nonlinear
squared-deviation goal program.  The full method, ladder, and local TSA profit
drops are in `docs/WTP_SCENARIOS.md`.

## Per-TSA batch

`scripts/build_all_tsa_supply_chain.py` creates a bundle for every validated
portal TSA (35 total).  Each bundle has 40 first-period blocks and 80 active nonlinear WS4 targets (or fewer when
the geometry limits it), the CLEWs mill set, block-to-mill routes, a strategic
lattice with an existing backbone and potential spurs, a WS4 route config, and
min-cost/max-profit transport-LP results.  When a bundle already carries a
real-road summary (`DRA/FTEN` or `potential-only`), the builder preserves its
road files and `route.yaml` instead of overwriting them with the generic
lattice.

```text
bundles                        35
min-cost harvest       21,369,322 m3/yr  (50.0% of 42.74M portal AAC)
max-profit harvest     16,448,856 m3/yr  (38.5% of portal AAC, independent TSA view)
```

The per-TSA max-profit case (38.5%) is below the integrated portfolio (43.7%)
because the real-road distances are longer than the generic lattice.  The
integrated portfolio remains the calibration case.  Details:
`scenarios/industrial/README.md` and
`data/supply_chain/portfolio/tsa_batch_summary.csv`.

## Portfolio calibration

`scripts/build_portfolio_supply.py` and `scripts/run_portfolio_scenarios.py`
build the provincial transport LP:

```text
TSAs                          37  (35 portal + TSA 46/47 GBR)
measured AAC                  44,372,144 m3/yr
planning AAC                  45,000,000 m3/yr
sawlog / pulp                 29,568,215 / 14,803,929 m3/yr
50%-of-AAC target             22,500,000 m3/yr
```

The 50% target is the reported 30M/60M realized-to-AAC ratio applied to the
44.37M m3/yr sum.  TSA 46/47 use the published 803,000 and 830,500 m3/yr
benchmarks; the legal GBR determinations are not public.

| Scenario | Harvest m3/yr | % AAC | Net revenue CAD/yr | Active TSAs | Active mills |
|---|---:|---:|---:|---:|---:|
| min cost at 50% | 22,500,000 | 50.0% | 68,695,923 | 27 | 65 |
| max profit, unconstrained | 19,665,206 | 43.7% | 71,929,958 | 24 | 57 |
| max profit at 50% | 22,500,000 | 50.0% | 71,086,129 | 25 | 66 |

The unconstrained profit-maximising harvest reproduces **43.7% of the 45M planning AAC**, close
to the observed 30/60 ≈ 50% behaviour.  Forcing the full 50% costs about
CAD 0.65M/yr of net revenue relative to the unconstrained profit optimum.  The
remaining gap between 44.3% and 50% is a calibration parameter: harvest cost,
haul cost, mill-gate prices, or the demand envelope can close it without
changing the model structure.

## Run order

```bash
python scripts/build_supply_chain_facilities.py
python scripts/build_supply_chain_sorts.py
python scripts/build_tsa27_industrial_scenario.py --demand-fraction 0.5 --max-blocks 40
python scripts/build_tsa27_ws4_route.py
python scripts/build_portfolio_supply.py
python scripts/run_portfolio_scenarios.py
```

The FHOPS and WS4 run commands are in
`scenarios/industrial/tsa27/README.md`.

## Limitations

- The CLEWs archive is a legacy 2013 national database; only 14 BC facilities
  have a direct current `MILL_ID` match.  The remaining placements are a
  class/capacity proxy.
- The block-level pilot covers 40 of the 168 first-period TSA 27 blocks with
  geometry; the full 35,683-block MILP is not tractable in the current solver.
- The portfolio LP uses TSA centroid-to-mill distance with a 1.2 circuity
  factor and a flat CAD 3.45/m3 road adder, not a full block-level road
  network for every TSA.
- Sawlog and pulp prices are placeholders.  Finished-product prices are CLEWs
  diagnostic values, not 2026 forecasts.  The portfolio LP uses log-gate prices;
  the TSA 27 mill-margin variant is the finished-product-economics case.
- The TSA 46/47 AACs are the published benchmarks, not the confidential legal
  determinations.
