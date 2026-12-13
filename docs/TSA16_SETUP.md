# TSA 16 setup — Mackenzie

Status: **10-year tactical plan complete**. The May 2023 AAC rationale and June
2024 Klinse-za / Twin Sisters Park AAC reduction rationale are local. The 2024
AAC is 2,321,476 m³/yr, with a 1.17 million m³/yr southwestern geographic
partition. The partition boundary is not local, so the plan covers the full AAC
and documents the geographic cap as deferred.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 16 — Mackenzie |
| Region | North |
| AAC from 2024-06-20 | **2,321,476 m³/yr** |
| 2023 AAC | 2,390,000 m³/yr |
| Klinse-za park reduction | 68,524 m³/yr |
| Southwestern partition maximum | **1,170,000 m³/yr** |
| Effective date | 2024-06-20 |
| TSA area | 6,410,665 ha |
| AFLB | 3,312,997 ha |
| THLB (instance) | 1,500,726 ha |
| THLB (2023 rationale) | 1,228,612 ha |
| Model blocks | 387,170 |
| Base-case scheduled blocks | 53,751 |
| Candidate sample | 20,000 blocks |

The 2023 base case is 2.97M m³/yr in the first decade, declining to 2.47M and
then rising to 3.13M long-term. The 2024 park expansion removed 25,310 ha of
THLB (2.1%) and 3.0% of coniferous merchantable stock.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-210** (Mackenzie), **BC-SAW-1472** (Fort St. James), **BC-SAW-383** (Chetwynd), **BC-SAW-389** (Prince George) |
| Live/dead | No live/dead partition; southwestern geographic partition instead |
| AAC | **2,321,476 m³/yr** |
| SW partition | 1,170,000 m³/yr maximum, deferred |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | 20,000-block random sample of 47,638 scheduled blocks with positive live volume |
| Transport | four-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-SAW-210` | 509,436 |
| `BC-SAW-1472` | 301,363 |
| `BC-SAW-383` | 699,314 |
| `BC-SAW-389` | 811,363 |
| **Total** | **2,321,476** |

## Constraint register

`docs/TSA16_CONSTRAINTS.md` and
`runtime/industrial/tsa16_setup/constraint_register.json` record the Mackenzie
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 12 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 6 | AAC, four mills, 10-year plan, native TSR ages/utilization, multi-mill route, Klinse-za park reduction |
| Deferred spatial layers | 9 | SW partition, TAP old growth, M-KMA/Ingenika/Chuyaza, caribou/fisher/grizzly, FSW, UWR/VQO/watersheds, riparian/WTR, cable/mixed operability, aspen |
| Deferred aspatial constraints | 6 | rust, site productivity, net adjustment, genetic worth, climate, harvest concentration |
| Not modelled | 4 | partial harvesting, carbon, community-watershed ECA, grade 4 |

The **1.17 million m³/yr southwestern partition** is the main deferred
constraint. Historically 72% of the harvest came from this zone, and licensees
exceeded the prior partition limit by about 65%.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **20,000** |
| Candidate live volume | **92.03M m³** |
| Candidate area | **410,021 ha** |
| Component bridges | **1,068** |
| Bridge length | **180.1 km** (max 2.97 km) |
| Spur length | **34,505.3 km** |
| Road components | 1,071 |
| Mills | 4 |

The **34,505 km of spurs** reflects the very large, dispersed TSA. The 1,068
component bridges are straight-line connectors costed as potential road, not
surveyed bridges.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 20,000 |
| Options / transport arcs | 20,000 / 80,000 |
| Sawlog production | **23,214,760 m³** |
| Annual production | **2,321,476 m³/yr** (exact every year) |
| `BC-SAW-210` | 5,094,360 m³ total |
| `BC-SAW-1472` | 3,013,630 m³ total |
| `BC-SAW-383` | 6,993,140 m³ total |
| `BC-SAW-389` | 8,113,630 m³ total |
| Objective | **818,723,493 CAD** |
| Termination | **optimal** |
| Solve time | 15.8 s |
| Build time | 271.5 s |

Mill consumption and destination totals match exactly every year, with zero
inventory carryover.

## Caveats

- **The 1.17 million m³/yr southwestern partition is not enforced.** The
  boundary is not local, and the cost-minimizing plan is likely to
  overconcentrate harvest in the southwest.
- **The instance THLB is 1,500,726 ha versus 1,228,612 ha in the 2023
  rationale** — 22% higher, reflecting the partial official layer and
  VRI-derived additions. The plan may be easier than the AAC land base implies.
- The candidate pool is a 20,000-block sample of 47,638 blocks with positive
  live volume, not the full 53,751-block scheduled universe.
- The 34,505 km spur estimate is very high and suggests the economically
  accessible pool may be smaller.
- TAP old growth, M-KMA, Ingenika IPCA, Chuyaza conservancy, caribou, fisher,
  grizzly, 44 draft FSWs, UWR/VQO, community watersheds, riparian/WTR, cable/
  mixed operability and aspen are **deferred**, not satisfied.
- Rust (−3.5% mid-term), site productivity (+3% short / +14% long), genetic
  worth, climate and harvest concentration are embedded in the AAC but not
  applied to the tactical plan.
- Partial harvesting, carbon, community-watershed ECA and grade 4 are **not
  modelled**.

## Evidence

- `runtime/industrial/tsa16_setup/verification.json`
- `runtime/industrial/tsa16_setup/constraint_register.json`
- `data/tsr_reference/tsa-16/16ts_ra_2023.pdf`
- `data/tsr_reference/tsa-16/klinse_za_aac.pdf`
- `data/tsr_reference/tsa-16/tsa16_DP_DMK_September_2012_final.pdf`
- `scenarios/industrial/tsa16_tactical/route_summary.json`
- `tsa-instances-consistent/tsa-16/ws4/build/tsa16_tactical/summary.json`

## Next steps

1. Fetch the southwestern partition boundary and rebuild with the 1.17M m³/yr
   cap.
2. Resolve the THLB discrepancy (1,500,726 vs 1,228,612 ha).
3. Fetch the TAP/OGMA/M-KMA/Ingenika/Chuyaza/caribou/fisher/grizzly/FSW/UWR/
   VQO/watershed/riparian/WTR/cultural payloads.
4. Add rust, site productivity, genetic worth, climate and harvest-concentration
   adjustments to a full NDY/strategic run.
5. Confirm the mill set and the 34,505 km spur estimate.
6. Start the next available TSA using the same runbook.
