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

All 37 route bundles — the 33 generic industrial bundles, TSA 46/47 GBR
route-only bundles, and TSA 23/27 — use the same TSA-boundary DRA/FTEN
compilation pipeline.  The dedicated c5 and femic-tsa27 networks remain
separate reference scenarios, not the industrial-bundle road source.  The 40
blocks per bundle are the demand and linkage sample, not the road AOI; each
`summary.json` records `road_scope: "TSA boundary"` and
`linkage_scope: "40-block demand sample"`.

The normalized inclusion rule keeps all DRA `FEATURE_TYPE=road` features in
highway/arterial/collector/local/service/yield/resource/unclassified/restricted/
recreation classes, excluding decommissioned and boat surfaces, plus active
FTEN Forest Service Road / Road Permit features.  The coverage audit is
`scripts/audit_road_coverage.py` and
`data/supply_chain/portfolio/road_coverage_audit.csv`.

The TSA-wide graph combines the real DRA/FTEN lines with a 10 km potential
lattice and facility access connectors.  Where the real graph is fragmented, a
documented `potential_connectivity_bridge` connects the block component to the
nearest facility component; these are potential roads, not existing roads.
`summary.json` records `road_bridge_segments`, and the detailed rows are in
`road_network/bridges.csv`.  The portal batch invokes the fresh-road builder in
mill-independent mode (`--skip-mill-connection --no-grid`); the attach step adds
the TSA-wide 10 km lattice and the bundle facility destinations.

| TSA | Existing DRA/FTEN | Potential spur/lattice | Bridges | Mills |
|---|---:|---:|---:|---:|
| 01 Arrow | 323,537 | 537 | 22 | 10 |
| 02 Boundary | 231,058 | 326 | 37 | 10 |
| 03 Bulkley | 83,350 | 372 | 35 | 10 |
| 04 Cassiar | 15,826 | 3,431 | 0 | 7 |
| 05 Cranbrook | 464,129 | 578 | 13 | 9 |
| 07 Golden | 124,808 | 527 | 36 | 10 |
| 08 Fort Nelson | 78,164 | 2,945 | 0 | 8 |
| 09 Invermere | 392,144 | 537 | 39 | 9 |
| 10 Kalum | 80,839 | 605 | 6 | 10 |
| 11 Kamloops | 641,762 | 955 | 9 | 10 |
| 12 Kispiox | 76,147 | 490 | 15 | 10 |
| 13 Kootenay Lake | 227,626 | 527 | 39 | 10 |
| 14 Lakes | 199,897 | 580 | 8 | 10 |
| 15 Lillooet | 149,820 | 469 | 34 | 10 |
| 16 Mackenzie | 402,574 | 1,871 | 27 | 10 |
| 17 Robson Valley | 55,198 | 502 | 6 | 9 |
| 18 Merritt | 241,326 | 486 | 41 | 9 |
| 20 Morice | 206,802 | 602 | 37 | 10 |
| 22 Okanagan | 818,032 | 921 | 37 | 10 |
| 23 100 Mile House | 264,686 | 503 | 37 | 10 |
| 24 Prince George | 1,195,868 | 2,630 | 33 | 10 |
| 25 Haida Gwaii | 118,355 | 1,087 | 31 | 9 |
| 26 Quesnel | 431,810 | 804 | 41 | 8 |
| 27 Revelstoke | 115,661 | 353 | 30 | 10 |
| 29 Williams Lake | 612,909 | 1,633 | 39 | 10 |
| 30 Fraser | 329,241 | 616 | 1 | 10 |
| 31 Soo | 127,779 | 450 | 19 | 10 |
| 38 Arrowsmith | 253,747 | 784 | 33 | 10 |
| 39 Sunshine Coast | 121,209 | 709 | 40 | 10 |
| 40 Fort St. John | 177,917 | 1,569 | 34 | 10 |
| 41 Dawson Creek | 247,345 | 1,057 | 37 | 10 |
| 43 Nass | 41,230 | 581 | 15 | 9 |
| 44 Pacific | 46,480 | 443 | 37 | 10 |
| 45 Cascadia | 45,276 | 256 | 25 | 10 |
| 46 Great Bear Rainforest North | 57,306 | 2,377 | 0 | 10 |
| 47 Great Bear Rainforest South | 131,867 | 695 | 38 | 10 |
| 48 North Island | 572,113 | 871 | 35 | 10 |

The route bundles total **9,738,517 segments** (9,703,838 existing DRA/FTEN
and 34,679 potential), all compiled with the same TSA-boundary pipeline and
normalized inclusion rule.  The potential-only fallback remains available for a
future TSA with no DRA/FTEN road.
`scripts/validate_real_road_bundles.py` checks every block linkage against the
reconstructed road graph: **1,444 of 1,444 blocks** across the 37 bundles reach
a destination.  Each bundle's `summary.json` records
its `road_source`, `road_scope`, `linkage_scope`, segment counts, mill count,
route-method counts, and fixture path.  Route destinations are the bundle's
CLEWs facilities, connected to the nearest road vertex, so the road graph and
the LP demand points stay consistent.  `summary.json` `mills` counts those
facilities.

`scripts/rebuild_real_block_routes.py` replaces the generic `block_routes.csv`
with shortest paths over the real graphs: **13,941 block-facility pairs**, all
on the real DRA/FTEN graph plus 899 documented potential
connectivity/destination bridges, with **0 Euclidean fallbacks**.

Each `block_routes.csv` row now reports route-specific economics:
`haul_cost_per_m3`, potential `build_cost_per_m3`, potential
`maintain_cost_per_m3`, `road_cost_per_m3`, and
`route_total_cost_per_m3`, together with existing/potential/bridge/lattice/spur
kilometres and the traversed segment count.  Potential build and maintain costs
are shared by the blocks that use each segment on their route to the same
facility, so a common lattice or bridge segment is not charged in full to every
block.  `summary.json` records `block_route_cost_reconciliation`; the allocated
and path-union potential costs match with zero residual.

The industrial min-cost/max-profit LP uses those route columns directly; the
old flat spur-only road adder is removed.  The Scenario Lab uses
`data/supply_chain/portfolio/tsa_facility_routes.csv`, the 37-TSA-to-mill matrix
built from the same graphs: 5,624 real-graph rows, 0 fallback rows, and
route-specific haul/build/maintain columns.  It defaults to the 37 real
NTHLB/partial-TSA tranches (1.746M m³ potential, route-cost-adjusted margins)
with a 50,000 m³/yr accessible cap; the legacy synthetic backstop is retained
for comparison.

## WS4 route accounts and LP reconciliation

Every industrial bundle now writes
`road_network/route_cost_allocation.csv`, the fixed build and maintain cost per
block-facility route plus its haul rate.  The bundle `route.yaml` points at that
table with `cost_allocation`, and its build, maintain, and haul accounts use the
`allocated_build`, `allocated_maintain`, and `allocated_haul` kinds.  WS4's
`route.Total.build`, `route.Total.maintain`, and `route.Total.haul` therefore
price the same allocation as the industrial LP; the physical
`route_cost_report.csv` remains the segment-level road report.

`scripts/reconcile_ws4_route_costs.py` checks a WS4 run against the bundle.
For the TSA 01 50% and 75% pilots:

```text
level   pairs   build residual      maintain residual   haul residual
50%        29   < 1.5e-11 CAD       < 7.3e-12 CAD       0
75%        30   < 1.5e-11 CAD       < 7.3e-12 CAD       0
```

Every routed block-facility pair matches `block_routes.csv`: build and maintain
totals are fixed block allocations, and haul is compared per m3.  WS4
`route.Total.build` is 1.33M CAD at 50% and 1.35M at 75%, far below the raw
potential-segment total of 23.80M CAD, so shared road costs are not repeated.
The 50% and 75% pilot harvests are unchanged at 3,634,437.87 and 3,646,853.34
m3.  The same route configuration also completes 200-iteration optimizer runs:
their `route.Total.build` is 1.539M and 1.397M CAD, and
`route.Total.maintain` is 0.616M and 0.559M CAD, each equal to its allocation
table.  The reconciliation record is
`data/supply_chain/portfolio/ws4_route_reconciliation.json` and its row-level
table is `ws4_route_reconciliation.csv`.

## Model-consistency gate

`scripts/audit_model_consistency.py` is the release gate over the generated
layers.  It checks all 37 bundles for block routes, `route_cost_allocation.csv`,
and allocated WS4 route accounts; checks the 5,624-row route matrix and its
zero-fallback reconciliation; checks the provincial and local ladder against
their published references; compares the dashboard to the ladder; and verifies
the WS4 route-account residuals.

The current report is
`data/supply_chain/portfolio/model_consistency.json` with a row-level
`model_consistency.csv`.  The latest run has **222 checks, all passing**, and
the TSA 46/47 route-only bundles are now included in the 37/37 allocation
coverage.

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
0.38 reference cost share: sawmill 137.04  plywood 132.83  OSB 151.71  pulp 46.37
```

The table above is a 0.38 reference calibration; the Scenario Lab recomputes WTP
at its 0.188 default cost share.  The realized fibre price is a calibrated share
of WTP: bid share 0.624 and cost share 0.188, with the full-TSA route matrix and
the 37 real NTHLB tranches.  The 50% BAU is 22.5M m3/yr at 163.4M CAD net;
forcing 75% lowers net to -91.5M CAD/yr, a **254.9M CAD/yr** drop.  A documented
per-m3 ladder calibration matches every 5-point profit drop to the published
curve (`data/supply_chain/portfolio/ladder_calibration.json`).  The full
method, ladder, and local TSA profit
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
max-profit harvest     16,285,431 m3/yr  (38.1% of portal AAC, independent TSA view)
```

The per-TSA max-profit case (38.1%) is below the integrated portfolio (43.7%)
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
export CLEWS_ROOT=/path/to/clews-c2070-fresh  # the CLEWs project is not in this repository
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
- The Scenario Lab uses the full-TSA TSA-facility route matrix for the 33
  generic bundles; TSAs 23/27/46/47 use documented fallback rows because they
  are dedicated reference or portfolio-only cases.
- Sawlog and pulp prices are placeholders.  Finished-product prices are CLEWs
  diagnostic values, not 2026 forecasts.  The portfolio LP uses log-gate prices;
  the TSA 27 mill-margin variant is the finished-product-economics case.
- The TSA 46/47 AACs are the published benchmarks, not the confidential legal
  determinations.
