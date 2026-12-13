# TSA 23 — two-mill max net revenue scenario (WS4)

## Scope

The scenario delivers logs from the **1,144 routable first-period TSA 23 blocks**
(the 1,240 portal first-period blocks minus 96 blocks with no route in the real
DRA/FTEN graph) to the **two sawmills** selected by the earlier industrial
bundle:

| Mill | Company | Locality |
|---|---|---|
| `BC-SAW-697` | Calija Log & Timber Homes Ltd. | 100 Mile House |
| `BC-SAW-810` | West Fraser Mills Ltd. | 100 Mile House |

Both mills are in the real TSA 23 road network. Each block gets one short access
spur to its nearest real-road vertex. No 10 km lattice is used.

## WS4 inputs

- dataset: `tsa-instances-consistent/tsa-23/ws4/build/compiled-two-mill`
- route config: `fresh-tsa-portal/scenarios/industrial/tsa23_two_mill/route.yaml`
- targets: `fresh-tsa-portal/scenarios/industrial/tsa23_two_mill/targets.yaml`
- harvest ceiling: **967,805 m³** (portal AAC)
- delivered log price: **80 CAD/m³**
- harvest cost: **68 CAD/m³**
- road costs: the real DRA/FTEN segment haul, build, and annual maintenance
  charges computed by WS4's route ledger
- delivery floors: **200,000 m³ to each mill**
- route eligibility: only `product.HarvestedVolume.managed.Total.CC` is routed,
  so the route ledger does not double-count species, area, or dead products

The max-net search used WS4's optimizer with the route config, then trimmed the
three loss-making blocks (net variable margin) from the best schedule. The trim
is a deterministic post-pass, not a new optimization model; the resulting
schedule was replayed with WS4.

## Result

| Metric | Value |
|---|---:|
| Blocks harvested | 76 |
| Harvest volume | **966,740.86 m³** |
| AAC utilisation | **99.89%** |
| `BC-SAW-697` logs | **516,985.23 m³** |
| `BC-SAW-810` logs | **449,755.63 m³** |
| Revenue | **77,339,268.58 CAD** |
| Total cost | **72,698,401.06 CAD** |
| **Net revenue** | **4,640,867.51 CAD** |
| Net per m³ | **4.80 CAD/m³** |
| Road cost | 6,960,022.77 CAD |
| Road cost per m³ | 7.20 CAD/m³ |

Both mills receive logs, every harvested cubic metre is delivered, and the
harvest is within the AAC.

### Cost detail

| Account | `BC-SAW-697` | `BC-SAW-810` | Total |
|---|---:|---:|---:|
| Haul | 3,153,462.27 | 1,940,597.98 | 5,094,060.24 |
| Build | 52,430.44 | 51,909.59 | 104,340.03 |
| Maintain | 1,031,993.27 | 729,629.22 | 1,761,622.50 |
| **Route cost** | **4,237,885.98** | **2,722,136.79** | **6,960,022.77** |

## Comparison with recent actual harvest

The 2026 TSR Data Package reports the following recent harvest performance
(2019–2024 AAC = 967,805 m³; live partition = 477,707 m³):

| Period | Harvest (m³/yr) | % of AAC | Live (m³/yr) | Live % of partition |
|---|---:|---:|---:|---:|
| 2014–2018 | 1,356,414 | 70.4% | 511,813 | 102.4% |
| 2019–2024 | 681,020 | 70.7% | 387,010 | 81.0% |
| 2014–2024 | 988,017 | 70.5% | 443,739 | 90.7% |

The 966,741 m³ simulation harvest is **99.89% of total AAC**, but **202.4% of
the live-tree partition** and **42% above** the 2019–2024 average actual
harvest. Recent actual live harvest averaged 443,739 m³/yr (90.7% of the
partition); the simulation’s live harvest is more than twice the partition.

This is a maximum-net-revenue run at the full AAC, not a recent-operations
forecast. A partition-compliant version would need to route and price dead
volume, or cap live at 477,707 m³ and fill the rest of the AAC with dead
volume. See `docs/TSA23_HARVEST_PERFORMANCE.md` for the full table and sources.

## Comparison with the earlier bundle LP

The old 40-block, 10-mill bundle LP reported a max-profit net of
**4,433,521 CAD** at 967,805 m³. This WS4 run is **4,640,868 CAD** at
966,741 m³, about **207k CAD higher**, using the full first-period block set,
the real road network, both selected mills, and the live/dead matrix.

## Files

| Path | Purpose |
|---|---|
| `scenarios/industrial/tsa23_two_mill/route.yaml` | two-mill WS4 route config |
| `scenarios/industrial/tsa23_two_mill/targets.yaml` | AAC, mill floors, net target |
| `scenarios/industrial/tsa23_two_mill/blocks.csv` | 1,144 routable block records |
| `scenarios/industrial/tsa23_two_mill/road_network/` | real graph, linkages, eligibility |
| `runtime/industrial/tsa23_two_mill_max_net/schedule.csv` | final WS4 schedule |
| `runtime/industrial/tsa23_two_mill_max_net/verification.json` | metrics and checks |
| `runtime/industrial/tsa23_two_mill_max_net/account_values.csv` | WS4 replay accounts |
| `runtime/industrial/tsa23_two_mill_max_net/route_values.csv` | block-to-mill routing |

## Caveats

- The 96 excluded blocks have no route in the real DRA/FTEN graph; they were
  removed rather than assigned invented connectors. The route network has since
  been repaired with 96 short component bridges, so all 1,240 first-period
  blocks now have a route; the max-net schedule in this report still uses the
  1,144-block routable set.
- The result is a deterministic one-year tactical scenario, not a multi-decade
  forest plan.
- The $80/m³ log price and $68/m³ harvest cost are the industrial-scenario
  assumptions, not a market forecast.
- The run harvests live volume only and is **not live-partition compliant**:
  966,741 m³ is 202% of the 477,707 m³ live partition. See
  `docs/TSA23_HARVEST_PERFORMANCE.md`.
