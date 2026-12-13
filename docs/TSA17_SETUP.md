# TSA 17 setup — Robson Valley

Status: **10-year tactical plan complete**. The May 2014 AAC rationale and 2012
data package are local; the current AAC is the 2021 FNWL N3C-adjusted 337,574
m³/yr. The 2014 AAC included a 355,000 m³/yr accessible-area partition; the
accessibility boundary is not local, so the partition is deferred.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 17 — Robson Valley |
| Region | North |
| AAC from 2021-02-01 | **337,574 m³/yr** |
| 2014 AAC | 400,000 m³/yr |
| Accessible-area partition (2014) | **355,000 m³/yr** |
| Pro-rata accessible equivalent | 299,597 m³/yr |
| Effective date | 2021-02-01 |
| TSA area | 1,458,550 ha |
| AFLB | 462,280 ha |
| THLB | 132,497 ha |
| Model blocks | 53,778 |
| Base-case scheduled blocks | 721 |
| Candidate pool | 661 blocks |

The 2021 reduction is an FNWL N3C adjustment, not a new TSR. A new TSR is in
progress (2025 data package), but the current AAC remains 337,574 m³/yr.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-754** (Valemount), **BC-SAW-994** (McBride), **BC-SAW-1253** (Quesnel), **BC-SAW-1387** (Hixon) |
| Live/dead | No live/dead partition |
| AAC | **337,574 m³/yr** |
| Accessible partition | 355,000 m³/yr in 2014; ~299,600 m³/yr pro-rata, deferred |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | all 661 scheduled blocks with positive live volume and geometry |
| Transport | four-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-SAW-754` | 3,772 |
| `BC-SAW-994` | 905 |
| `BC-SAW-1253` | 165,953 |
| `BC-SAW-1387` | 166,944 |
| **Total** | **337,574** |

## Constraint register

`docs/TSA17_CONSTRAINTS.md` and
`runtime/industrial/tsa17_setup/constraint_register.json` record the Robson
Valley stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 13 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 5 | AAC, four mills, 10-year plan, native TSR ages/utilization, multi-mill route |
| Deferred spatial layers | 7 | accessible partition, OGMA/riparian/WTR/UWR, VQO/watersheds/FSW, aspen, old-growth cedar-hemlock, grizzly buffers, MPB dead pine |
| Deferred aspatial constraints | 6 | stand-level retention, inventory age, dead potential, aspen, FNWL adjustment, uneconomic areas |
| Not modelled | 4 | partial harvesting, climate, community-watershed ECA, aspen markets |

The **accessible-area partition** is the main deferred constraint. A pro-rata
equivalent of the 2014 355,000 m³/yr partition is about 299,600 m³/yr.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **661** |
| Candidate live volume | **34.08M m³** |
| Candidate area | **39,457 ha** |
| Component bridges | **227** |
| Bridge length | **57.2 km** (max 2.94 km) |
| Spur length | **632.0 km** |
| Road components | 230 |
| Mills | 4 |

The 661 blocks are the scheduled cutblocks; 60 scheduled blocks have zero live
volume at current age. The 227 component bridges are straight-line connectors
costed as potential road, not surveyed bridges.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 661 |
| Options / transport arcs | 661 / 2,644 |
| Sawlog production | **3,375,740 m³** |
| Annual production | **337,574 m³/yr** (exact every year) |
| `BC-SAW-754` | 37,720 m³ total |
| `BC-SAW-994` | 9,050 m³ total |
| `BC-SAW-1253` | 1,659,530 m³ total |
| `BC-SAW-1387` | 1,669,440 m³ total |
| Objective | **122,616,186 CAD** |
| Termination | **optimal** |
| Solve time | 0.3 s |
| Build time | 0.2 s |

Mill consumption and destination totals match exactly every year, with zero
inventory carryover.

## Caveats

- **The accessible-area partition is not enforced.** The 2014 partition was
  355,000 m³/yr; the current pro-rata equivalent is ~299,600 m³/yr.
- **The facility list lacks a major McBride mill**, so 98.6% of the plan hauls
  to Quesnel/Hixon; `BC-SAW-754` and `BC-SAW-994` take only 4,677 m³/yr combined.
- The plan is a **coarse 661-block screen**, not a full spatial schedule; 60
  scheduled blocks have zero live volume at current age.
- The 2014 rationale is the last full determination; a new TSR is in progress
  (2025 data package), so the constraint register may change.
- The post-2021 FNWL accessible partition level is not documented; the pro-rata
  value is an assumption.
- OGMA, riparian/wildlife corridors (6,931 ha), WTR 7%, UWR U-7-003/U-7-010,
  VQO, community watersheds, Goat/Milk FSWs, grizzly buffers, old-growth
  cedar-hemlock (39,000 ha) and MPB dead pine (1.5M m³) are **deferred**.
- Stand-level retention (+4%/29,000 m³/yr), inventory age (+9,000 m³/yr), dead
  potential and aspen are embedded in the AAC but not applied.
- Partial harvesting, climate, community-watershed ECA and aspen markets are
  **not modelled**.

## Evidence

- `runtime/industrial/tsa17_setup/verification.json`
- `runtime/industrial/tsa17_setup/constraint_register.json`
- `data/tsr_reference/tsa-17/17tsra14.pdf`
- `data/tsr_reference/tsa-17/robson_valley_tsa_data_package.pdf`
- `scenarios/industrial/tsa17_tactical/route_summary.json`
- `tsa-instances-consistent/tsa-17/ws4/build/tsa17_tactical/summary.json`

## Next steps

1. Fetch the Accessibility 2014 boundary and rebuild with the accessible
   partition (~299,600 m³/yr pro-rata).
2. Confirm the post-2021 FNWL partition level from the N3C rationale.
3. Fetch the OGMA/riparian/WTR/UWR/VQO/watershed/FSW/grizzly/cultural payloads.
4. Add stand-level retention, inventory age, dead potential and aspen
   adjustments to a full NDY/strategic run.
5. Confirm the mill set and the 98.6% Quesnel/Hixon haul.
6. Start the next available TSA using the same runbook.
