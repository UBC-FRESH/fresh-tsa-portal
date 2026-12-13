# TSA 07 setup — Golden

Status: **10-year tactical plan complete**. The 2008 data package and 2010 AAC
rationale were obtained and saved. The plan is a volume/route screen, not a
spatial harvest schedule.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 07 — Golden |
| Region | South |
| AAC | **485,000 m³/yr** (June 2010) |
| Effective date | 2021-11-18 |
| TSA area | 1,310,865 ha |
| AFLB | 432,677 ha |
| THLB | 141,530 ha |
| Model blocks | 67,528 |
| Base-case scheduled blocks | 16,316 |
| Base-case harvest target | 513,000 m³/yr |

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-PLY-1690** (Golden), **BC-SAW-1704** (Revelstoke), **BC-SAW-163** (Golden) |
| Live/dead | No live/dead partition; dead potential separate |
| AAC | **485,000 m³/yr** |
| Partitions | None |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | all 13,973 scheduled blocks with geometry |
| Transport | three-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-PLY-1690` | 389,865 |
| `BC-SAW-1704` | 75,700 |
| `BC-SAW-163` | 19,435 |
| **Total** | **485,000** |

## Constraint register

`docs/TSA07_CONSTRAINTS.md` and
`runtime/industrial/tsa07_setup/constraint_register.json` record the Golden
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 14 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 5 | AAC, three mills, 10-year plan, native TSR ages, multi-mill route |
| Deferred spatial layers | 6 | VQO, green-up/adjacency, old/mature seral, caribou, riparian/WTR, UWR |
| Deferred aspatial constraints | 3 | NRL 7,627 m³/yr, dead potential, deciduous |
| Not modelled | 0 | — |

The deferred layers are documented, not satisfied. The local dataset contains
the data package, AAC rationale, model universe and THLB; the VQO/OGMA/
riparian/UWR/WTR/caribou layers are not local.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **13,973** |
| Candidate live volume | **23.15M m³** |
| Candidate area | **100,395 ha** |
| Component bridges | **229** |
| Bridge length | **51.8 km** (max 4.23 km) |
| Spur length | **10,598.5 km** |
| Road components | 232 |
| Mills | 3 |

The 10,598 km of spurs reflects the dispersed block pattern. The 229 component
bridges are straight-line connectors costed as potential road, not surveyed
bridges; route costs are indicative.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 13,973 |
| Options / transport arcs | 13,973 / 41,919 |
| Sawlog production | **4,850,000 m³** |
| Annual live | **485,000 m³/yr** |
| `BC-PLY-1690` | 3,898,650 m³ total |
| `BC-SAW-1704` | 757,000 m³ total |
| `BC-SAW-163` | 194,350 m³ total |
| Objective | **109,018,620 CAD** |
| Termination | **optimal** |
| Solve time | 8.3 s |
| Build time | 132.3 s |

Destination totals over 10 years match the targets exactly. Annual total live
ranges **468,662–499,235 m³** (96.6–102.9% of AAC).

## Caveats

- The 13,973-block pool excludes 630 scheduled blocks without geometry.
- The route graph has 232 components; the 229 component bridges are
  indicative.
- VQO, green-up/adjacency, old/mature seral, caribou, riparian/WTR, and UWR
  constraints are **deferred**, not satisfied.
- NRL (7,627 m³/yr), dead potential, and deciduous are not applied.
- The plan uses one sawlog product; species and grade mix are aggregated.

## Evidence

- `runtime/industrial/tsa07_setup/verification.json`
- `runtime/industrial/tsa07_setup/constraint_register.json`
- `data/tsr_reference/tsa-07/07ts10ra.pdf`
- `data/tsr_reference/tsa-07/Golden_TSR4_Data_Pack_Nov22_2008.pdf`
- `scenarios/industrial/tsa07_tactical/route_summary.json`
- `tsa-instances-consistent/tsa-07/ws4/build/tsa07_tactical/summary.json`

## Next steps

1. Fetch the deferred spatial payloads and apply the constraints.
2. Add NRL and dead potential to a full NDY/strategic run.
3. Start the next available TSA using the same runbook.
