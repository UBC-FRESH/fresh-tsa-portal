# Per-TSA industrial bundles

`scripts/build_all_tsa_supply_chain.py` builds one bundle for every validated
portal TSA (35 total; TSA 46/47 remain in the provincial portfolio only).

Each bundle contains:

```text
blocks.csv                 first-period blocks with geometry and allocated volume
facilities.csv             CLEWs mills selected for the TSA
block_routes.csv           block-to-mill distance and haul cost
road_network/              strategic lattice, existing backbone, potential spurs
route.yaml                 WS4 route config
min_cost_flows.csv         block-to-mill min-cost allocation
max_profit_flows.csv       block-to-mill profit-maximising allocation
summary.json               network, mill, and scenario summary
```

## Network method

The batch uses a consistent strategic network where a full DRA rebuild is not
available:

- 10 km lattice over the selected block extent;
- one zero-build existing backbone from the TSA centroid to the nearest mill;
- potential lattice segments at CAD 5,000/km build, CAD 2,000/km maintenance,
  CAD 0.16/m3/km haul;
- one potential spur from every selected block to its nearest lattice node;
- mills attached at their nearest lattice node;
- block-to-mill shortest paths over the resulting graph.

TSA 23 and TSA 27 keep their dedicated DRA/c5 networks.  The batch networks are
a strategic screening layer, not a DRA reconstruction.

## Mill selection

For each TSA the bundle keeps the five nearest CLEWs mills plus the five largest
mills within 600 km, then adds capacity-ranked mills until the 50%-of-AAC
target is coverable.  This avoids infeasible bundles where the nearest mills are
too small.

## Results

```text
bundles                         35
min-cost harvest        21,369,322 m3/yr  (50.0% of 42.74M portal AAC)
max-profit harvest      17,843,137 m3/yr  (41.7% of portal AAC, independent TSA view)
```

The per-TSA max-profit case is higher than the provincial integrated portfolio
(19.67M m3/yr, 43.7% of the 45M planning AAC) because each TSA is optimised in
isolation with no shared mill-demand competition.  The integrated portfolio is
the calibration case; the per-TSA batch is the operational screening layer.

## Run

```bash
python scripts/build_all_tsa_supply_chain.py
```

The batch writes `data/supply_chain/portfolio/tsa_batch_summary.csv`.
