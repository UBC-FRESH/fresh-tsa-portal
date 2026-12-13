# TSA 23 — Phase A implementation

## A.1 Live-partition-compliant two-mill max-net

### What changed

- Added `product.HarvestedVolume.managed.All.CC` = live + dead volume to the
  matrix.
- Routed both live and dead products to both mills; the route ledger now
  reports live, dead, and total delivered volume per mill.
- Capped live harvest at **477,707 m³** and total harvest at **967,805 m³**.
- Rebuilt the scenario on all **136,401 model-universe blocks**, because the
  1,240 first-period blocks do not contain enough high dead/live-ratio volume
  to satisfy the live partition and the total AAC at the same time.
- Added **1,188 short component bridges** (154.3 km total) so every block
  reaches the two mills. No 10 km lattice.

### Max-net result

| Metric | Value |
|---|---:|
| Blocks harvested | 497 |
| Total harvest | **508,799.13 m³** (52.6% of AAC) |
| Live harvest | **477,299.34 m³** (99.9% of live partition) |
| Dead harvest | **31,499.79 m³** |
| `BC-SAW-697` logs | **299,243.24 m³** (277,184 live + 22,059 dead) |
| `BC-SAW-810` logs | **209,555.89 m³** (200,115 live + 9,441 dead) |
| Revenue | **40,703,930.36 CAD** |
| Total cost | **35,828,679.66 CAD** |
| **Net revenue** | **4,875,250.70 CAD** |
| Net per m³ | **9.58 CAD/m³** |
| Route cost | 1,230,338.86 CAD |

The live partition is fully used, both mills receive logs, and every cubic metre
is delivered. The total AAC is not fully used because the remaining AAC can only
be filled with high-dead, high-haul-cost blocks.

After the full FWA/DEM bridge reroute and the targeted resolution (A.2), the
same schedule on the resolved network yields **4,851,115.36 CAD** net (down
24,135 CAD, 0.50%). The resolved result is the recommended final Phase A number;
the original-network number is retained here for comparison.

### Full-AAC partition comparison

A greedy full-AAC partition schedule (780 blocks) meets both caps:

| Metric | Max-net | Full-AAC partition |
|---|---:|---:|
| Total harvest | 508,799 m³ | **960,035 m³** (99.2% AAC) |
| Live harvest | 477,299 m³ | 474,580 m³ (99.3% partition) |
| Dead harvest | 31,500 m³ | **485,455 m³** |
| Mills | 299,243 / 209,556 | 479,854 / 480,181 |
| Net revenue | **+4,875,251 CAD** | **-7,071,532 CAD** |
| Route cost | 1,230,339 CAD | 18,591,954 CAD |

The full AAC is physically achievable under the live partition, but at $80/m³
revenue and $68/m³ harvest cost it loses money because the high-dead blocks are
far from the mills. The max-net solution deliberately stops at 52.6% of AAC.

This is consistent with recent actual harvest: 2019–2024 averaged 681,020 m³
(70.4% of AAC), with live volume averaging 387,010 m³ (81% of the live
partition). See `docs/TSA23_HARVEST_PERFORMANCE.md`.

## A.2 Component-bridge validation and rerouting

Full data:
- **17,969 FWA lakes** and **125,153 FWA streams** for the TSA 23 bbox.
- **9 Copernicus GLO-30 DEM tiles** covering N50–N52, W121–W123.

### Pass 1 — full-network reroute

The 1,188 original bridges (154.3 km) were replaced by a slope-aware,
lake-aware, road-aware reroute over the 50 nearest main-component vertices.
That reduced the flags from 46 lake crossings / 365 road-proximate bridges /
615 steep bridges to 17 / 7 / 78. The remaining 96 flagged bridges were then
resolved individually.

### Pass 2 — targeted resolution of the 96 flagged bridges

Each flagged bridge was re-searched over the **500 nearest main vertices** and
the nearest points on main road **segments**, with lake, DEM slope, and
existing-road screening. Results:

| Outcome | Count |
|---|---:|
| Flagged bridges processed | **96** |
| Resolved to a cleaner connection | **59** |
| Formal exceptions | **37** |

The final 1,188-bridge network has **52 formally documented exception bridges**:
17 FWA lake crossings, 26 bridges with DEM slope >30%, and 17 within 50 m of an
existing road (the categories overlap). Each exception records why no
water-free / ≤30% / non-road alternative exists within the search envelope.

### Final max-net bridge use

The max-net schedule uses **11 bridges** (2.62 km). Of those 11:

- **0** cross an FWA lake;
- **0** have DEM slope >30%;
- **0** are within 50 m of an existing road.

The remaining 52 exception bridges are not used by the max-net schedule.

Bridge build-cost sensitivity (±50%, schedule fixed):

| Case | Net revenue |
|---|---:|
| −50% | 4,857,674.67 CAD |
| Base | **4,851,115.36 CAD** |
| +50% | 4,844,556.05 CAD |

The ±50% bridge-cost swing is **±6,559 CAD** (0.14% of net).

The resolved network is in
`scenarios/industrial/tsa23_two_mill_full_resolved/`; the exception table is
`component_bridges_formal_exceptions.csv`, and the audit trail is in
`bridge_resolution/flag_resolution.csv`.

## A.3 Yield-curve provenance

`scenarios/industrial/tsa23_two_mill_full/curve_provenance.json`

| Source | Initial managed stock | Curve set |
|---|---:|---|
| `compiled-tsr` | **91,159,504.39 m³** | TSR-calibrated decision matrix |
| XML rebuild `compiled-tsr-live-dead` | 61,935,602.00 m³ | FEMIC/BTC ForestModelXML export |
| Difference | 29,223,902.39 m³ | compiled is 1.472× the XML |

Sample curve: `compiled-tsr` curve 3151 is 53.0 m³/ha at age 90; the XML curve
for the same AU is 44.1 m³/ha; the best-matching BTC `04_output` curve is
85.0 m³/ha. The `compiled-tsr` curve set is not the XML set and is not a direct
copy of the BTC output. The exact TSR yield-table mapping is not in the
repository.

**Decision: `compiled-tsr` is formally frozen as the accepted TSA 23 curve set**
for Phase A and subsequent runs. The freeze record is in
`scenarios/industrial/tsa23_two_mill_full/curve_provenance.json`:

```text
curves_sha256   8010e9286d208ac5afb19acfd895ae707934bbad772470d39987b6591ad79e5e
products_sha256 bdb3e0c7762025fc292457d13175e31c318bdefc504582356d75204103d49433
manifest_sha256 4669088beaa53a0353ae836d732861d756d9a17e00a6d3167d07c9223e4c6984
```

The XML rebuild remains a non-decision dataset until the TSR yield tables are
recovered.

## A.4 Scenario definitions

| Scenario | Harvest | Live | Dead | Net | Purpose |
|---|---:|---:|---:|---:|---|
| TSR base case | 1.60M m³/yr long-term (150 years) | — | — | — | forest-planning base case |
| Current AAC | 967,805 m³/yr | ≤477,707 | residual | — | legal cap |
| Two-mill max-net (resolved) | 508,799 m³ (52.6% AAC) | 477,299 | 31,500 | +4.851M | tactical max net under partition |
| Two-mill full-AAC | 960,035 m³ (99.2% AAC) | 474,580 | 485,455 | -7.072M | partition-compliant full-AAC test |
| Recent actual 2019–2024 | 681,020 m³/yr (70.4%) | 387,010 | 294,009 | — | observed |

## Files

| Path | Purpose |
|---|---|
| `ws4/build/compiled-two-mill-full/` | 136,401-block live/dead matrix with All product |
| `scenarios/industrial/tsa23_two_mill_full/` | full two-mill scenario, route config, targets |
| `scenarios/industrial/tsa23_two_mill_full_rerouted/` | full FWA/DEM rerouted network |
| `scenarios/industrial/tsa23_two_mill_full_resolved/` | final resolved network and exception table |
| `runtime/industrial/tsa23_partition_max_net/` | original-network max-net schedule |
| `runtime/industrial/tsa23_partition_max_net_rerouted/` | rerouted max-net result |
| `runtime/industrial/tsa23_partition_max_net_resolved/` | **final resolved max-net result** |
| `runtime/industrial/tsa23_partition_full_aac/` | full-AAC partition test |
| `scenarios/industrial/tsa23_two_mill_full/bridge_reroute/` | pass-1 bridge audit |
| `scenarios/industrial/tsa23_two_mill_full_rerouted/bridge_resolution/` | pass-2 resolution audit |
| `scenarios/industrial/tsa23_two_mill_full/fwa/` | full FWA lakes and streams |
| `scenarios/industrial/tsa23_two_mill_full/dem/` | Copernicus DEM tiles |
| `scripts/build_tsa23_two_mill_full_scenario.py` | full scenario builder |
| `scripts/reroute_tsa23_component_bridges.py` | slope/water/road-aware bridge reroute |
