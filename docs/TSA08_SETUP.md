# TSA 08 setup — Fort Nelson

Status: **10-year tactical plan complete**. The 2017 data package is local and was
used for the constraint register; the 2019 AAC determination rationale is not in
the document index. The plan is a volume/route screen, not a spatial harvest
schedule.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 08 — Fort Nelson |
| Region | North |
| AAC | **2,582,350 m³/yr** (effective 2019-07-16) |
| TSA area | 9,860,869 ha |
| AFLB | 5,741,212 ha |
| THLB | 1,432,269 ha |
| Model blocks | 1,131,884 fragment rows / 565,942 unique blocks |
| Base-case scheduled blocks | 170,385 |
| Base-case harvest target | 3,163,000 m³/yr (20-period TSR base case) |

The official 2022 THLB-factor grid covers only **44%** of the published THLB;
the remainder is VRI-derived. This is the main land-base caveat for TSA 08.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-1171** (Fort St. John), **BC-SAW-383** (Chetwynd), **BC-SAW-609** (Chetwynd) |
| Live/dead | No live/dead partition; no dead-potential partition reported |
| AAC | **2,582,350 m³/yr** |
| Partitions | None |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | 15,000-block random sample of the 170,385 scheduled blocks with geometry |
| Transport | three-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-SAW-1171` | 939,957 |
| `BC-SAW-383` | 914,684 |
| `BC-SAW-609` | 727,709 |
| **Total** | **2,582,350** |

## Constraint register

`docs/TSA08_CONSTRAINTS.md` and
`runtime/industrial/tsa08_setup/constraint_register.json` record the Fort Nelson
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 19 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 5 | AAC, three mills, 10-year plan, native TSR ages/utilization, multi-mill route |
| Deferred spatial layers | 6 | VQO, adjacency/green-up, old-forest retention, caribou WHA/UWR, riparian/WTR, western operability |
| Deferred aspatial constraints | 3 | NRL 82,835 m³/yr, deciduous/conifer separation, dead potential |
| Not modelled | 1 | patch size |

The deferred layers are documented, not satisfied. The local dataset contains
the data package, model universe and THLB; the VQO/old-forest/caribou/riparian/
WTR/western-operability layers are not local.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **15,000** |
| Candidate live volume | **26.44M m³** |
| Candidate area | **102,858 ha** |
| Component bridges | **480** |
| Bridge length | **291.0 km** (max 4.81 km) |
| Spur length | **24,079.4 km** |
| Road components | 483 |
| Mills | 3 |

The 24,079 km of spurs reflects the remote, dispersed block pattern. The 480
component bridges are straight-line connectors costed as potential road, not
surveyed bridges; route costs are indicative and dominate the objective.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 15,000 |
| Options / transport arcs | 15,000 / 45,000 |
| Sawlog production | **25,823,500 m³** |
| Annual live | **2,582,350 m³/yr** (exact every year) |
| `BC-SAW-1171` | 9,399,570 m³ total |
| `BC-SAW-383` | 9,146,840 m³ total |
| `BC-SAW-609` | 7,277,090 m³ total |
| Objective | **1,893,849,543 CAD** |
| Termination | **optimal** |
| Solve time | 9.9 s |
| Build time | 158.4 s |

Destination totals over 10 years match the targets exactly. Annual production is
exactly 2,582,350 m³ in all ten years.

## Caveats

- The 15,000-block sample is a tactical screen, not the full 170,385-block
  scheduled universe.
- The official THLB layer is **partial (44% coverage)**; the remainder is
  VRI-derived.
- The route graph has 483 components; the 480 component bridges are
  indicative, and transport is 77% of the objective.
- **No Fort Nelson sawmill is in the facility list.** The nearest sawmill is
  `BC-SAW-1171` at Fort St. John (402 km straight-line); the other two are at
  Chetwynd (434–435 km). The mill set and haul distances need confirmation.
- VQO, adjacency/green-up, old-forest retention, caribou, riparian/WTR, and
  western operability are **deferred**, not satisfied.
- NRL (82,835 m³/yr), deciduous/conifer separation, and dead potential are not
  applied.
- The plan uses one sawlog product; species and grade mix are aggregated.
- The 2019 AAC rationale was not fetched (guessed URL returned 404); the AAC is
  adopted from the published TSA list.

## Evidence

- `runtime/industrial/tsa08_setup/verification.json`
- `runtime/industrial/tsa08_setup/constraint_register.json`
- `data/tsr_reference/tsa-08/08tsdp_17.pdf`
- `data/tsr_reference/tsa-08/08ts06ra.pdf`
- `scenarios/industrial/tsa08_tactical/route_summary.json`
- `tsa-instances-consistent/tsa-08/ws4/build/tsa08_tactical/summary.json`

## Next steps

1. Fetch the TSA 08 VQO/adjacency/old-forest/caribou/riparian/WTR/western-
   operability payloads and apply the deferred constraints.
2. Add NRL 82,835 m³/yr to a full NDY/strategic run.
3. Resolve the partial official THLB coverage (44%).
4. Start the next available TSA using the same runbook.

## Ending-inventory scenario (stock NDY) — left as is

The stock-NDY scenario (`ws4/targets/base_case_ndy_stock.yaml`,
`ws4/runs/base_case_ndy_stock`) runs on the default `state-sa` engine, seeded from the
published base-case schedule and re-verified with the exact incremental objective.

| Item | Value |
|---|---:|
| Iterations | 471,963 (1 h search; largest instance, 565,942 blocks) |
| Objective | 13.3495 (exact-match verified) |
| `flow.ndy` rows | 2 / 5 met |
| Final / initial managed stock | 0.539 |

The closing window is not fully non-declining under the published flat
31.6M m³/period profile: the level aspirations and the dominant ±5% even-flow band
pull against a non-declining stock. The scenario reports that trade-off; the
ending-inventory constraint is not a gate, and this instance is left as it is.

**Why this is not being chased.** There has been effectively no harvesting in the
Fort Nelson area for roughly fifteen years and the mills closed long ago, so the TSA
contributes essentially nothing to current BC harvest levels regardless of its AAC.
The area is interesting for future bioenergy feedstock projects rather than for
near-term sawlog supply, so more search time on the closing-window trade-off is not
a priority. Recorded 2026-12-12 on the maintainer's instruction.

Evidence: `runtime/industrial/tsa08_setup/ndy_stock_rollout.json`,
`runtime/industrial/tsa08_setup/ndy_stock_note.md`, `docs/NDY_STOCK_ROLLOUT.md`.
