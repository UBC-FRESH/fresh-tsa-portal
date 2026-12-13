# TSA 41 setup — Dawson Creek

Status: **10-year tactical plan complete** with small-pine and deciduous
partitions. The plan is a volume/route screen, not an even-flow spatial
schedule.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 41 — Dawson Creek |
| Region | North |
| AAC | **1,791,846 m³/yr** |
| Effective date | 2024-06-20 |
| TSA area | 2,989,933 ha |
| AFLB | 1,598,262 ha |
| THLB | 758,335 ha |
| Model status | full |
| Model blocks | 73,981 |
| Base-case schedule | 20 × 10-year periods, **292,902,601 m³** |
| Base-case first-period rate | **1,870,017 m³/yr** |
| Base-case later rate | **1,234,000 m³/yr** |
| Base-case scheduled blocks | 9,766 |
| Base case vs AAC | 1.044× in period 1 |

The base case starts at 1.87M m³/yr and declines to about 1.234M m³/yr.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **Option A**: `BC-SAW-383`, `BC-SAW-609`, `BC-SAW-1171` (conifer) + `BC-OSB-382` (deciduous) |
| Live/dead | **No live/dead partition** in the 2011 DPKG |
| Small-diameter pine | **100,000 m³/yr** |
| Deciduous | **825,200 m³/yr** (46.05% scheduled-pool proxy) |
| Conifer remainder | **866,646 m³/yr** |
| Horizon | **10-year first period**, 2026–2035 |
| AAC | 1,791,846 m³/yr |
| Candidate pool | 7,011 scheduled blocks with geometry |
| Transport | multi-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Product | Target (m³/yr) |
|---|---|---:|
| `BC-SAW-383` | conifer | 306,971 |
| `BC-SAW-609` | conifer | 244,222 |
| `BC-SAW-1171` | conifer | 315,453 |
| `BC-OSB-382` | deciduous | 825,200 |
| `SMALL_PINE_PARTITION` | small pine | 100,000 |
| **Total** | | **1,791,846** |

## Constraint register

`docs/TSA41_CONSTRAINTS.md` and
`runtime/industrial/tsa41_setup/constraint_register.json` record the Dawson
Creek stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 13 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 5 | AAC partitions, option A mills, 10-year plan, native TSR ages, multi-mill route |
| Deferred spatial layers | 8 | VQO, IRM adjacency, UWR, grizzly, old forest/OGMA, WTP, riparian/ESA, wildlife habitat |
| Deferred aspatial constraints | 3 | NRL, 70% pine profile, mixed-wood retention |
| Not modelled | 1 | MPB dead-potential grade recovery |

The deferred layers are documented, not satisfied. The local dataset contains
the model universe and THLB; the VQO/OGMA/riparian/UWR/grizzly/WTP/wildlife
layers are not local.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **7,011** |
| Candidate live volume | **106.78M m³** |
| Candidate area | **386,696 ha** |
| Deciduous blocks / volume | **3,114 / 49.17M m³** |
| Small pine blocks / volume | **281 / 6.54M m³** |
| Conifer blocks / volume | **3,616 / 51.06M m³** |
| Component bridges | **2,003** |
| Bridge length | **733.8 km** (max 3.48 km) |
| Spur length | **4,419 km** |
| Road components | 2,006 |
| Mills | 4 real mills + small-pine partition |

**Route data-quality flag:** 2,003 component bridges / 733.8 km is a
fragmentation artifact. The bridges are straight-line connectors costed as
potential road, not surveyed bridges. Route costs are indicative.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 7,011 |
| Options / transport arcs | 7,011 / 14,243 |
| Conifer | **8,666,460 m³** |
| Deciduous | **8,252,000 m³** |
| Small pine | **1,000,000 m³** |
| Total live | **17,918,460 m³** |
| Average annual | **1,791,846 m³/yr** |
| `BC-SAW-383` | 3,069,710 m³ total |
| `BC-SAW-609` | 2,442,220 m³ total |
| `BC-SAW-1171` | 3,154,530 m³ total |
| `BC-OSB-382` | 8,252,000 m³ total |
| `SMALL_PINE_PARTITION` | 1,000,000 m³ total |
| Objective | **401,982,012 CAD** |
| Termination | **optimal** |
| Solve time | 4.4 s |
| Build time | 94.5 s |

Destination totals over 10 years match the targets exactly. Annual total live
ranges **1,524,193–1,881,438 m³** (85.1–105.0% of AAC). This is a tactical
volume screen, not an even-flow schedule; the 10-year totals are exact.

## Caveats

- The 7,011-block pool excludes 271 scheduled blocks without geometry.
- The deciduous partition is a proxy: 46.05% of the scheduled live volume
  applied to the AAC. The DPKG does not give a current deciduous partition.
- The small-pine proxy is PLI/PL-leading blocks with age ≤60; the DPKG uses
  height class 2.
- The route graph has 2,006 components; the 2,003 component bridges are a
  data-quality flag.
- VQO, IRM adjacency, UWR, grizzly, old forest/OGMA, WTP, riparian/ESA, and
  wildlife habitat constraints are **deferred**, not satisfied.
- NRL, the 70% pine profile, and mixed-wood retention are not applied.
- The 2011 DPKG has no live/dead partition; MPB dead-potential grades are not
  modelled.

## Evidence

- `runtime/industrial/tsa41_setup/verification.json`
- `runtime/industrial/tsa41_setup/constraint_register.json`
- `scenarios/industrial/tsa41_tactical/candidate_blocks.csv`
- `scenarios/industrial/tsa41_tactical/block_routes.csv`
- `scenarios/industrial/tsa41_tactical/route_summary.json`
- `scenarios/industrial/tsa41_tactical/scenario.yaml`
- `tsa-instances-consistent/tsa-41/ws4/build/tsa41_tactical/summary.json`
- `tsa-instances-consistent/tsa-41/ws4/build/tsa41_tactical/out/result.json`

## Next steps

1. Rebuild the TSA 41 road graph; the component-bridge count is a data-quality
   flag.
2. Fetch the deferred spatial payloads and apply the constraints.
3. Add NRL, the 70% pine profile, and mixed-wood retention to a full
   NDY/strategic run.
4. Start the next available TSA using the same runbook.
