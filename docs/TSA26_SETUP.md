# TSA 26 setup — Quesnel

Status: **10-year live conifer tactical plan complete**. The June 2017 AAC
rationale and 2015 data package are local. The current AAC is 2,537,081 m³/yr
from 2024-09-01 after the Three Rivers Community Forest Agreement (CFA); the
2017 AAC was 2,607,000 m³/yr with live conifer, dead and deciduous-leading
partitions.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 26 — Quesnel |
| Region | South |
| AAC from 2024-09-01 | **2,537,081 m³/yr** |
| 2017 AAC | 2,607,000 m³/yr |
| 2017 live conifer | 1,250,000 m³/yr |
| 2017 dead | 1,230,000 m³/yr |
| 2017 deciduous-leading | 127,000 m³/yr |
| Three Rivers CFA conifer | 42,850 m³/yr |
| Three Rivers CFA deciduous | 10,000 m³/yr |
| Residual dead reduction | 17,069 m³/yr |
| Adopted live conifer | **1,207,150 m³/yr** |
| Adopted dead | 1,212,931 m³/yr |
| Adopted deciduous-leading | 117,000 m³/yr |
| TSA area | 2,077,293 ha (rationale); 2,079,408 ha (instance) |
| CFMLB/AFLB | 1,375,613 ha |
| THLB | 1,020,699 ha |
| Model blocks | 247,448 |
| Model universe rows | 134,955 |
| Scheduled blocks (TSR) | 34,566 |
| Candidate sample | 20,000 blocks |

The 2024 CFA reduced the TSA AAC by 69,919 m³/yr. The CFA carries 42,850
m³/yr conifer and 10,000 m³/yr deciduous; the residual 17,069 m³/yr is
attributed to the dead-tree partition. That gives live conifer
1,250,000 − 42,850 = **1,207,150**, deciduous 127,000 − 10,000 = **117,000**
and dead 1,230,000 − 17,069 = **1,212,931**, which sum to 2,537,081. The
partition-level split is **inferred**, not published.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-1253** (Quesnel, West Fraser), **BC-SAW-1387** (Hixon, Dunkley Lumber) |
| Live/dead | Live conifer plan only; dead conifer and deciduous-leading partitions deferred |
| AAC | **1,207,150 m³/yr** live conifer |
| Dead partition | 1,212,931 m³/yr (deferred) |
| Deciduous partition | 117,000 m³/yr (deferred) |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | 20,000-block random sample of 28,463 scheduled conifer-leading blocks with positive live volume |
| Transport | two-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-SAW-1253` | 601,777 |
| `BC-SAW-1387` | 605,373 |
| **Total** | **1,207,150** |

Targets are proportional to the two mills' capacities (1,811,424 and
1,822,248 m³/yr).

## Constraint register

`docs/TSA26_CONSTRAINTS.md` and
`runtime/industrial/tsa26_setup/constraint_register.json` record the Quesnel
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 13 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 5 | live conifer AAC, two mills, 10-year plan, native TSR ages/utilization, multi-mill route |
| Deferred spatial layers | 10 | dead partition, deciduous partition, OGMA/old-seral, VQO, mule deer, caribou, other wildlife, riparian/community watersheds, trails/cultural heritage, adjacency |
| Deferred aspatial constraints | 7 | non-pine partition, MPB unsalvaged losses, spruce beetle, grade 4/waste, genetic gain, climate/cumulative effects, harvest performance |
| Not modelled | 4 | partial harvesting, future forest health, carbon, community-watershed ECA |

The **dead and deciduous partitions** are the main deferred constraints. The
compiled-tsr is a live-volume model, so dead volume is not separately
attributed; deciduous-leading stands are excluded from the live conifer
candidate pool.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **20,000** |
| Candidate live volume | **51.66M m³** |
| Candidate area | **372,215 ha** |
| Full pool | 28,463 blocks / 74.57M m³ / 529,229 ha |
| Component bridges | **2,159** |
| Bridge length | **548.5 km** (max 4.44 km) |
| Spur length | **16,782.9 km** |
| Road components | 2,162 |
| Mills | 2 |

The **548.5 km of component bridges** and 16,783 km of spurs are severe. The
bridges are straight-line connectors costed as potential road, not surveyed
bridges. Transport is **28.5%** of the objective.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 20,000 |
| Options / transport arcs | 20,000 / 40,000 |
| Sawlog production | **12,071,500 m³** |
| Annual production | **1,207,150 m³/yr** (exact every year) |
| `BC-SAW-1253` | 6,017,770 m³ total |
| `BC-SAW-1387` | 6,053,730 m³ total |
| Objective | **284,657,619 CAD** |
| Termination | **optimal** |
| Solve time | 11.8 s |
| Build time | 269.7 s |

Mill consumption and destination totals match exactly every year, with zero
inventory carryover.

## Caveats

- **The partition-level CFA split is inferred.** The published facts are the
  2,537,081 total AAC, the 69,919 reduction and the CFA's 42,850 conifer +
  10,000 deciduous allocation. The 17,069 dead residual is arithmetic, not a
  published partition order.
- **The dead partition is not planned.** It is 1,212,931 m³/yr with a
  five-year commercial shelf life; dead pine is assumed to fall over 15 years.
- **The deciduous partition is not planned.** It is 117,000 m³/yr;
  deciduous-leading stands (AT/AC/ACT/EP) are excluded from the live conifer
  pool.
- **OGMA/old-seral** (83,881 ha) is embedded; Transition OGMA salvage until
  2030 and the 16 landscape-unit/BEC mature-plus-old deficits are not modelled.
- **VQO** (66,144 ha / 6.5% of THLB) is embedded; disturbance limits were
  exceeded for about 40% of retention/partial-retention areas and 19% of
  modification areas during MPB salvage.
- Mule deer winter range (1.2% of THLB), caribou WHAs, other wildlife,
  riparian/community watersheds, trails and cultural heritage are **deferred**,
  not satisfied.
- MPB unsalvaged losses (128,526 m³/yr), spruce beetle, grade 4/waste (100,000
  m³/yr cap), genetic gain, climate/cumulative effects and harvest performance
  are embedded in the AAC but not applied.
- The candidate pool is a 20,000-block sample of 28,463 conifer-leading blocks,
  not the full 34,566-block TSR schedule.
- **1,824 sample blocks had no species match** in the model universe and were
  retained as non-deciduous; this could misclassify a small number of
  deciduous-leading blocks.
- The **548.5 km of component bridges** and 16,783 km of spurs are severe;
  route costs are indicative.

## Evidence

- `runtime/industrial/tsa26_setup/verification.json`
- `runtime/industrial/tsa26_setup/constraint_register.json`
- `data/tsr_reference/tsa-26/quesnel_tsa_rationale.pdf`
- `data/tsr_reference/tsa-26/26ts15dp.pdf`
- `scenarios/industrial/tsa26_tactical/route_summary.json`
- `tsa-instances-consistent/tsa-26/ws4/build/tsa26_tactical/summary.json`

## Next steps

1. Fetch the CFA AAC/partition order to confirm the live/dead/deciduous split.
2. Fetch the OGMA/old-seral, VQO, mule deer, caribou, other wildlife,
   riparian/watershed, trail and cultural heritage payloads.
3. Add the dead partition (1,212,931 m³/yr, five-year shelf life) and the
   deciduous partition (117,000 m³/yr) to a full strategic run.
4. Add MPB unsalvaged losses (128,526 m³/yr), spruce beetle, grade 4/waste
   (100,000 m³/yr cap), genetic gain, climate/cumulative effects and harvest
   performance to a full NDY/strategic run.
5. Confirm the two-mill set and the 16,783 km spur estimate.
6. Start the next available TSA using the same runbook.
