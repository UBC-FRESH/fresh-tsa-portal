# TSA 22 setup — Okanagan

Status: **10-year tactical plan complete**. The January 2022 AAC rationale is
local; the AAC is 2,462,800 m³/yr, 20% below the previous 3,078,405 m³/yr and
7% below the 2006 pre-MPB AAC. There are no partitions.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 22 — Okanagan |
| Region | South |
| AAC from 2022-01-27 | **2,462,800 m³/yr** |
| Current AAC before determination | 3,078,405 m³/yr |
| 2006 pre-MPB AAC | 2,650,000 m³/yr |
| Partitions | None |
| TSA area | 2,449,151 ha |
| AFLB | 1,505,437 ha |
| THLB | 760,781 ha |
| Model blocks | 329,943 |
| Base-case scheduled blocks | 22,998 |
| Candidate pool | 22,989 blocks |

The corrected base case is 2.62M m³/yr in the first decade, 2.43M in the second
and 2.26M thereafter. The AAC reflects reductions for Syilx forestry principles,
community watersheds, Birch Creek, cultural heritage, Williamson's sapsucker
habitat and the proposed South Okanagan-Similkameen national park reserve.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-74** (Coldstream), **BC-SAW-178** (Armstrong), **BC-PLY-1434** (Armstrong), **BC-PLY-473** (Lumby) |
| Live/dead | No live/dead partition |
| AAC | **2,462,800 m³/yr** |
| Partitions | None |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | all 22,989 scheduled blocks with positive live volume and geometry |
| Transport | four-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-SAW-74` | 817,129 |
| `BC-SAW-178` | 653,046 |
| `BC-PLY-1434` | 632,828 |
| `BC-PLY-473` | 359,797 |
| **Total** | **2,462,800** |

## Constraint register

`docs/TSA22_CONSTRAINTS.md` and
`runtime/industrial/tsa22_setup/constraint_register.json` record the Okanagan
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 13 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 5 | AAC, four mills, 10-year plan, native TSR ages/utilization, multi-mill route |
| Deferred spatial layers | 10 | OGMA, WHA/UWR, caribou/grizzly, community watersheds, Peachland, Birch Creek, cultural heritage, sapsucker, national park reserve, very dry sites |
| Deferred aspatial constraints | 6 | NRL, roads, root rot, research areas, waste/grade 4, cedar utilization |
| Not modelled | 4 | climate, partial harvesting/Syilx standards, range practices, carbon |

The **community-watershed (2%)**, **cultural heritage (>2.27%)**, **Birch Creek
(0.46%)**, **roads (0.22%)**, **root rot (0.74%)**, **research (0.1%)** and
**NPR (0.1%)** adjustments are already embedded in the AAC; the tactical plan
does not reapply them.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **22,989** |
| Candidate live volume | **122.92M m³** |
| Candidate area | **529,878 ha** |
| Component bridges | **2,486** |
| Bridge length | **492.2 km** (max 3.27 km) |
| Spur length | **11,291.8 km** |
| Road components | 2,489 |
| Mills | 4 |

The **492 km of component bridges** is severe; bridges are straight-line
connectors costed as potential road, not surveyed bridges. Transport is 26% of
the objective.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 22,989 |
| Options / transport arcs | 22,989 / 91,956 |
| Sawlog production | **24,628,000 m³** |
| Annual production | **2,462,800 m³/yr** (exact every year) |
| `BC-SAW-74` | 8,171,290 m³ total |
| `BC-SAW-178` | 6,530,460 m³ total |
| `BC-PLY-1434` | 6,328,280 m³ total |
| `BC-PLY-473` | 3,597,970 m³ total |
| Objective | **555,727,671 CAD** |
| Termination | **optimal** |
| Solve time | 20.8 s |
| Build time | 399.0 s |

Mill consumption and destination totals match exactly every year, with zero
inventory carryover.

## Caveats

- The AAC reflects a **net overestimation of almost 6%** across community
  watersheds, cultural heritage, Birch Creek, roads, root rot, research and the
  national park reserve; those adjustments are not reapplied to the tactical
  plan.
- **OGMA, WHA/UWR, caribou/grizzly, community watersheds, Peachland, Birch
  Creek, cultural heritage, sapsucker, NPR and very dry sites are deferred**,
  not satisfied.
- The plan is a **22,989-block screen**, not a full spatial schedule; 9
  scheduled blocks have zero live volume at current age.
- The **492.2 km of component bridges** and 11,292 km of spurs are severe; route
  costs are indicative.
- NRL (28,663 m³/yr), waste/grade 4 and cedar utilization adjustments are not
  applied.
- Climate, broad partial harvesting/Syilx standards, range practices and carbon
  are **not modelled**.

## Evidence

- `runtime/industrial/tsa22_setup/verification.json`
- `runtime/industrial/tsa22_setup/constraint_register.json`
- `data/tsr_reference/tsa-22/22tsra_2022.pdf`
- `data/tsr_reference/tsa-22/22ts_dp_2017_Dec_22.pdf`
- `scenarios/industrial/tsa22_tactical/route_summary.json`
- `tsa-instances-consistent/tsa-22/ws4/build/tsa22_tactical/summary.json`

## Next steps

1. Fetch the OGMA/WHA/UWR/caribou/grizzly/watershed/Peachland/Birch Creek/
   cultural/sapsucker/NPR/very-dry payloads.
2. Add NRL, roads, root rot, research, waste/grade 4 and cedar utilization
   adjustments to a full NDY/strategic run.
3. Confirm the four-mill set and the 492 km bridge estimate.
4. Start the next available TSA using the same runbook.
