# TSA 18 setup — Merritt

Status: **10-year tactical plan complete**. The March 2016 AAC rationale is the
last full determination; it set 1,500,000 m³/yr for 2016–2021 and 1,200,000
m³/yr from 2021-03-30. There are no AAC partitions.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 18 — Merritt |
| Region | South |
| AAC from 2021-03-30 | **1,200,000 m³/yr** |
| AAC 2016–2021 | 1,500,000 m³/yr |
| AAC before 2016 | 2,400,000 m³/yr |
| Partitions | None |
| TSA area | 1,131,166 ha |
| AFLB | 805,857 ha |
| THLB | 592,687 ha |
| Model blocks | 100,446 |
| Base-case scheduled blocks | 43,387 |
| Candidate sample | 20,000 blocks |

The base case is 1.16M m³/yr for five decades, rising to 1.34M in 2064 and 1.5M
in 2094. The current 1.2M AAC is slightly above the base-case initial level.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-535** (Merritt), **BC-SAW-309** (Princeton), **BC-SAW-1335** (West Kelowna) |
| Live/dead | No live/dead partition; dead pine salvage is additional to the live AAC |
| AAC | **1,200,000 m³/yr** |
| Partitions | None |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | 20,000-block random sample of 36,023 scheduled blocks with positive live volume |
| Transport | three-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-SAW-535` | 420,140 |
| `BC-SAW-309` | 500,167 |
| `BC-SAW-1335` | 279,693 |
| **Total** | **1,200,000** |

## Constraint register

`docs/TSA18_CONSTRAINTS.md` and
`runtime/industrial/tsa18_setup/constraint_register.json` record the Merritt
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 14 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 5 | AAC, three mills, 10-year plan, native TSR ages/utilization, multi-mill route |
| Deferred spatial layers | 9 | Stoyoma/XeXe, OGMA/WHA/UWR/riparian/WTR, VQO, community watersheds, draft FSWs, grizzly WHAs, low-volume/dry-belt stands, adjacency, MPB dead pine |
| Deferred aspatial constraints | 7 | NRL, WTR error, regenerating stand volume, genetic gain, riparian, UWR, community-watershed adjustments |
| Not modelled | 3 | climate, cumulative effects, partial harvesting |

The **low-volume/dry-belt harvest profile** is the main operational dependency:
the AAC assumes about 200,000 m³/yr from UWR planning cells and continued
harvest of 150–200 m³/ha and dry-belt fir stands.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **20,000** |
| Candidate live volume | **50.19M m³** |
| Candidate area | **239,174 ha** |
| Component bridges | **1,313** |
| Bridge length | **361.4 km** (max 4.77 km) |
| Spur length | **9,287.8 km** |
| Road components | 1,316 |
| Mills | 3 |

The 1,313 component bridges are straight-line connectors costed as potential
road, not surveyed bridges; the 361.4 km total is severe. Transport is 26% of
the objective.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 20,000 |
| Options / transport arcs | 20,000 / 60,000 |
| Sawlog production | **12,000,000 m³** |
| Annual production | **1,200,000 m³/yr** (exact every year) |
| `BC-SAW-535` | 4,201,400 m³ total |
| `BC-SAW-309` | 5,001,670 m³ total |
| `BC-SAW-1335` | 2,796,930 m³ total |
| Objective | **273,455,199 CAD** |
| Termination | **optimal** |
| Solve time | 12.7 s |
| Build time | 278.0 s |

Mill consumption and destination totals match exactly every year, with zero
inventory carryover.

## Caveats

- The 2016 rationale is the last full determination; no newer TSR exists for the
  current AAC.
- **Stoyoma Mountain (6,969 ha; 1.25% of THLB) and Missezula XeXe (619 ha) are
  included** in the plan; excluding Stoyoma would reduce short/mid-term supply
  1.25%/2.25%.
- The AAC depends on harvesting **low-volume (150–200 m³/ha) and dry-belt fir**
  stands and about **200,000 m³/yr from UWR planning cells**; no such profile is
  enforced in the plan.
- NRL 47,000 m³/yr (4%), the WTR +30,000 m³/yr correction, regenerating stand
  +6%, genetic gain +2–5%, and the riparian/UWR/watershed adjustments are
  embedded in the AAC but not applied.
- OGMA, WHA, UWR, riparian/WTR, VQO, community watersheds, draft FSWs, grizzly
  WHAs and cultural layers are **deferred**, not satisfied.
- MPB dead pine (about 1.5M m³; 50,000 m³/yr for five years) is deferred.
- The candidate pool is a 20,000-block sample of 36,023 blocks with positive live
  volume, not the full 43,387-block scheduled universe.
- Climate, cumulative effects and partial harvesting are **not modelled**.

## Evidence

- `runtime/industrial/tsa18_setup/verification.json`
- `runtime/industrial/tsa18_setup/constraint_register.json`
- `data/tsr_reference/tsa-18/merritt_tsa_rationale.pdf`
- `data/tsr_reference/tsa-18/Merritt_Draft_Data_Package_Final_2009Apr07.pdf`
- `scenarios/industrial/tsa18_tactical/route_summary.json`
- `tsa-instances-consistent/tsa-18/ws4/build/tsa18_tactical/summary.json`

## Next steps

1. Fetch the Stoyoma/XeXe, OGMA/WHA/UWR/riparian/WTR, VQO, community-watershed,
   draft FSW, grizzly and cultural payloads.
2. Add NRL, WTR, regenerating stand, genetic gain, riparian/UWR/watershed
   adjustments to a full NDY/strategic run.
3. Add per-block dead pine volume for the short-term salvage.
4. Enforce the low-volume/dry-belt profile and the 200,000 m³/yr UWR-cell
   contribution.
5. Confirm the mill set and the 361 km bridge estimate.
6. Start the next available TSA using the same runbook.
