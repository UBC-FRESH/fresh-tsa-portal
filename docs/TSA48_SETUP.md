# TSA 48 setup — North Island

Status: **10-year tactical plan complete**. The plan is a volume/route screen,
not a spatial harvest schedule.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 48 — North Island |
| Region | Coast |
| AAC | **1,096,000 m³/yr** (2024 instance) |
| 2020 DPKG AAC | 1,248,100 m³/yr, no partitions |
| Effective date | 2024-06-26 |
| TSA area | 2,441,931 ha |
| AFLB | 522,557 ha |
| THLB | 172,388 ha |
| Model status | full |
| Model blocks | 270,013 |
| Base-case first-period rate | 1,323,734 m³/yr |
| Base-case later rate | 1,170,000 m³/yr |
| Base-case scheduled blocks | 100,138 |

The base case is above the current AAC; it is a diagnostic, not an
AAC-compliant plan.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-488** (Harmac), **BC-SAW-1153**, **BC-SAW-711**, **BC-SAW-1706** |
| Live/dead | No live/dead partition; dead potential reported separately |
| AAC | **1,096,000 m³/yr** |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | 20,000-block random sample of the 91,628 scheduled blocks with geometry |
| Transport | four-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-SAW-488` | 1,044,628 |
| `BC-SAW-1153` | 39,694 |
| `BC-SAW-711` | 8,385 |
| `BC-SAW-1706` | 3,293 |
| **Total** | **1,096,000** |

## Constraint register

`docs/TSA48_CONSTRAINTS.md` and
`runtime/industrial/tsa48_setup/constraint_register.json` record the North
Island stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 13 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 5 | AAC, four mills, 10-year plan, native TSR ages, multi-mill route |
| Deferred spatial layers | 8 | OGMA/seral, VQO, adjacency, community/FSW watersheds, UWR/elk, WTR, riparian/ESA, WHA |
| Deferred aspatial constraints | 3 | NRL 2,921 m³/yr, dead potential, deciduous demand |
| Not modelled | 1 | district harvest-flow split |

The deferred layers are documented, not satisfied. The local dataset contains
the model universe and THLB; the VQO/OGMA/riparian/UWR/WTR/watershed/FSW/WHA
layers are not local.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **20,000** |
| Candidate live volume | **15.58M m³** |
| Candidate area | **28,526 ha** |
| Component bridges | **3,001** |
| Bridge length | **368.0 km** (max 4.46 km) |
| Spur length | **3,823.5 km** |
| Road components | 3,004 |
| Mills | 4 |

The 3,001 component bridges are straight-line connectors costed as potential
road, not surveyed bridges. Route costs are indicative.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 20,000 |
| Options / transport arcs | 20,000 / 80,000 |
| Sawlog production | **10,960,000 m³** |
| Annual live | **1,096,000 m³/yr** |
| `BC-SAW-488` | 10,446,280 m³ total |
| `BC-SAW-1153` | 396,940 m³ total |
| `BC-SAW-711` | 83,850 m³ total |
| `BC-SAW-1706` | 32,930 m³ total |
| Objective | **552,383,305 CAD** |
| Termination | **optimal** |
| Solve time | 14.7 s |
| Build time | 275.5 s |

Destination totals over 10 years match the targets exactly. Annual total live
ranges **1,041,936–1,150,064 m³** (95.1–104.9% of AAC).

## Caveats

- The 20,000-block sample is a tactical screen, not the full 270,013-block
  model universe.
- The route graph has 3,004 components; the 3,001 component bridges are
  indicative.
- OGMA/seral, VQO, adjacency, community/FSW watersheds, UWR/elk, WTR,
  riparian/ESA, and WHA constraints are **deferred**, not satisfied.
- NRL (2,921 m³/yr), dead potential, and deciduous demand are not applied.
- The plan uses one sawlog product; species and grade mix are aggregated.

## Evidence

- `runtime/industrial/tsa48_setup/verification.json`
- `runtime/industrial/tsa48_setup/constraint_register.json`
- `scenarios/industrial/tsa48_tactical/candidate_blocks.csv`
- `scenarios/industrial/tsa48_tactical/block_routes.csv`
- `scenarios/industrial/tsa48_tactical/route_summary.json`
- `scenarios/industrial/tsa48_tactical/scenario.yaml`
- `tsa-instances-consistent/tsa-48/ws4/build/tsa48_tactical/summary.json`
- `tsa-instances-consistent/tsa-48/ws4/build/tsa48_tactical/out/result.json`

## Next steps

1. Fetch the deferred spatial payloads and apply the constraints.
2. Add NRL, dead potential, and deciduous demand to a full NDY/strategic run.
3. Run a larger sample or the full model universe.
4. Start the next available TSA using the same runbook.
