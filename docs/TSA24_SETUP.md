# TSA 24 setup — Prince George

Status: **10-year tactical plan complete**. The October 2017 rationale and 2015
data package are local. The current AAC is 6,917,231 m³/yr from 2025-08-28 after
the Community Forest K1N expansion; the 2017 two-tier AAC was 8,350,000 m³/yr
for five years and 7,350,000 m³/yr thereafter, with supply-block, bioenergy and
deciduous partitions.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 24 — Prince George |
| Region | North |
| AAC from 2025-08-28 | **6,917,231 m³/yr** |
| 2017 AAC first five years | 8,350,000 m³/yr |
| 2017 AAC next five years | 7,350,000 m³/yr |
| Supply blocks A/B maximum | 1,500,000 m³/yr |
| Other supply blocks maximum | 5,100,000 m³/yr |
| Deciduous maximum | 62,000 m³/yr |
| Bioenergy maximum | 750,000 m³/yr |
| TSA area | 7,965,555 ha |
| AFLB | 4,762,224 ha |
| THLB | 3,070,301 ha |
| Model blocks | 530,080 |
| Base-case scheduled blocks | 118,519 |
| Candidate sample | 20,000 blocks |

The base case is 10.1M m³/yr in the first decade (including 400,000 m³/yr
deciduous), 6.1M for 55 years, and 9.8M long-term. The current AAC is below the
base-case initial level.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-1472** (Fort St. James), **BC-SAW-210** (Mackenzie), **BC-SAW-1014** (Burns Lake), **BC-SAW-389** (Prince George), **BC-SAW-1387** (Hixon), **BC-SAW-1253** (Quesnel) |
| Live/dead | No live/dead partition; supply-block, bioenergy and deciduous partitions instead |
| AAC | **6,917,231 m³/yr** |
| Partitions | A/B 1.5M, other supply blocks 5.1M (incl. 62k deciduous), bioenergy 750k — all deferred |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | 20,000-block random sample of 94,684 scheduled blocks with positive live volume |
| Transport | six-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-SAW-1472` | 452,140 |
| `BC-SAW-210` | 764,315 |
| `BC-SAW-1014` | 799,732 |
| `BC-SAW-389` | 1,217,301 |
| `BC-SAW-1387` | 1,847,358 |
| `BC-SAW-1253` | 1,836,385 |
| **Total** | **6,917,231** |

## Constraint register

`docs/TSA24_CONSTRAINTS.md` and
`runtime/industrial/tsa24_setup/constraint_register.json` record the Prince
George stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 13 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 5 | AAC, six mills, 10-year plan, native TSR ages/utilization, multi-mill route |
| Deferred spatial layers | 10 | A/B partition, C-H partition, bioenergy partition, UWR-7-026, proposed FSWs, Tl'oba WHA, OGMA/seral, VQO, caribou/grizzly, area-based tenure undercount |
| Deferred aspatial constraints | 6 | balsam decline, MPB/spruce beetle, managed-stand yield, NRL, grade 4, climate/cumulative effects |
| Not modelled | 4 | spatial block patterns, partial harvesting, future forest health, carbon |

The **supply-block, bioenergy and deciduous partitions** are the main deferred
constraints. Their post-2025 levels are not documented, and the spatial
boundaries/attributes are not local.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **20,000** |
| Candidate live volume | **109.47M m³** |
| Candidate area | **368,960 ha** |
| Component bridges | **3,775** |
| Bridge length | **722.4 km** (max 4.85 km) |
| Spur length | **26,077.1 km** |
| Road components | 3,778 |
| Mills | 6 |

The **722.4 km of component bridges** and 26,077 km of spurs are severe. The
bridges are straight-line connectors costed as potential road, not surveyed
bridges; transport is 17% of the objective.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 20,000 |
| Options / transport arcs | 20,000 / 120,000 |
| Sawlog production | **69,172,310 m³** |
| Annual production | **6,917,231 m³/yr** (exact every year) |
| `BC-SAW-1472` | 4,521,400 m³ total |
| `BC-SAW-210` | 7,643,150 m³ total |
| `BC-SAW-1014` | 7,997,320 m³ total |
| `BC-SAW-389` | 12,173,010 m³ total |
| `BC-SAW-1387` | 18,473,580 m³ total |
| `BC-SAW-1253` | 18,363,850 m³ total |
| Objective | **2,713,775,722 CAD** |
| Termination | **optimal** |
| Solve time | 20.4 s |
| Build time | 313.0 s |

Mill consumption and destination totals match exactly every year, with zero
inventory carryover.

## Caveats

- **The A/B, C-H, bioenergy and deciduous partitions are not enforced.** The
  post-2025 partition levels are not documented, and the supply-block/bioenergy
  boundaries and attributes are not local.
- **UWR-7-026** (40,000 ha caribou core + 100,000 ha conditional moose) was
  established after the data package and is not in the base case.
- **17 proposed FSWs** (1% mid-term impact) and the **Tl'oba grizzly WHA** are
  not established/loaded.
- **New area-based tenures remove 72,720 ha (2.3%)** from the THLB beyond the
  base case.
- Balsam-leading stands in A/B have a **23% volume reduction**; MPB/spruce beetle,
  managed-stand yield, NRL and grade 4 are embedded in the AAC but not applied.
- The candidate pool is a 20,000-block sample of 94,684 blocks with positive live
  volume, not the full 118,519-block scheduled universe.
- The **722.4 km of component bridges** and 26,077 km of spurs are severe; route
  costs are indicative.

## Evidence

- `runtime/industrial/tsa24_setup/verification.json`
- `runtime/industrial/tsa24_setup/constraint_register.json`
- `data/tsr_reference/tsa-24/prince_george_tsa_rationale_2017.pdf`
- `data/tsr_reference/tsa-24/24tsdp_2015.pdf`
- `scenarios/industrial/tsa24_tactical/route_summary.json`
- `tsa-instances-consistent/tsa-24/ws4/build/tsa24_tactical/summary.json`

## Next steps

1. Fetch the spatial supply-block A/B and C-H boundaries, bioenergy
   classification and deciduous attribute to enforce the partitions.
2. Fetch UWR-7-026, the 17 proposed FSWs, Tl'oba WHA, OGMA/seral, VQO,
   caribou/grizzly and current area-based tenure layers.
3. Add balsam decline, MPB/spruce beetle, managed-stand yield, NRL and grade 4
   adjustments to a full NDY/strategic run.
4. Confirm the six-mill set and the 722 km bridge estimate.
5. Start the next available TSA using the same runbook.
