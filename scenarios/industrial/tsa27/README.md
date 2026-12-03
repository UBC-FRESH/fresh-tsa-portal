# TSA 27 industrial-licensee pilot

Structural pilot generated from the validated TSA 27 base case.  Mill
specifications come from the CLEWs national facility archive; roads come from
the TSA 27 DRA graph plus per-block potential spurs; sorts and prices are the
TSA 27 two-sort assumptions.

## Files

| File | Purpose |
|---|---|
| `scenario.yaml` | 50%-demand scenario with sawlog and pulp demand |
| `scenario_min_cost.yaml` | Sawlog demand only; pulp optional |
| `scenario_max_profit.yaml` | No product minimum; maximise net revenue at log-gate prices |
| `scenario_max_profit_mill_margin.yaml` | Same, with CLEWs mill recovery and finished-product prices |
| `targets_ws4.yaml` | 55 active nonlinear WS4 targets |
| `ws4_route/route.yaml` | WS4 route config with six CLEWs mills |
| `ws4_route/spurs.csv` | 40 potential block-access spur segments |
| `ws4_route/route_manifest.json` | Source and row counts for the route tables |
| `ws4_route/segments.csv`, `vertices.csv`, `destinations.csv`, `linkages.csv` | Route tables |
| `pilot_schedule.csv` | 40-block first-period WS4 schedule |
| `facility_specs.csv` | CLEWs mill capacities and costs used here |
| `facility_demand.csv` | Per-period mill demand allocation |
| `route_costs.csv` | Block-to-mill DRA and spur costs |
| `cost_assumptions.csv` | Harvest, road, and price assumptions |
| `../../data/supply_chain/facilities/mill_economics.csv` | Net mill-gate values per facility |

## FHOPS runs

```bash
fhops plan tactical-operational scenario_min_cost.yaml \
  --demand-basis minimum --enable-roads --time-limit 180 \
  --out-json min_cost.json \
  --out-harvest-csv min_cost_harvest.csv \
  --out-production-csv min_cost_production.csv \
  --out-flows-csv min_cost_flows.csv \
  --out-roads-csv min_cost_roads.csv

fhops plan tactical-operational scenario_max_profit.yaml \
  --demand-basis minimum --enable-roads \
  --objective-profile max_discounted_profit --time-limit 180 \
  --out-json max_profit.json \
  --out-harvest-csv max_profit_harvest.csv \
  --out-production-csv max_profit_production.csv \
  --out-flows-csv max_profit_flows.csv \
  --out-roads-csv max_profit_roads.csv
```

## WS4 route simulation

Run `python scripts/build_tsa27_ws4_route.py` first; it materializes the large
`segments.csv` and `vertices.csv` tables from the TSA 27 DRA network.  The
small route config, spurs, destinations, and linkages are committed.

Use the 40-block subset dataset built from the portal TSA 27 dataset:

```bash
ws4 simulate \
  --dataset ../../../runtime/industrial/tsa27/ws4_dataset \
  --schedule pilot_schedule.csv \
  --years 10 \
  --route-config ws4_route/route.yaml \
  --out ../../../runtime/industrial/tsa27/ws4_sim
```

The route ledger reconciles to the pilot volume (444,539.7 m3):
`route.Total.build` 403,111; `route.Total.maintain` 161,245;
`route.Total.haul` 3,181,292.

## WS4 nonlinear-target optimization

```bash
ws4 optimize \
  --dataset ../../../runtime/industrial/tsa27/ws4_dataset \
  --targets targets_ws4.yaml \
  --route-config ws4_route/route.yaml \
  --years 10 --time-limit 00:03:00 --iterations 300 \
  --out ../../../runtime/industrial/tsa27/ws4_opt
```

`report_targets.csv` lists the active penalties; `route_cost_report.csv` lists
the build, haul, and maintenance charges.

## Caveats

This is a structural pilot, not an operating plan.  Sawlog and pulp prices are
placeholders; the CLEWs mill layer is a legacy archive with a documented
capacity-rank crosswalk; the 40-block subset omits 128 first-period blocks
without portal geometry.
