# TSA 01 setup — Arrow

Status: **10-year tactical plan complete**. The 2016 data package and 2017 AAC
rationale were obtained and saved. The plan is a volume/route screen, not a
spatial harvest schedule.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 01 — Arrow |
| Region | South |
| AAC | **500,000 m³/yr** (November 2017) |
| Effective date | 2017-11-16 |
| TSA area | 1,285,628 ha |
| AFLB | 501,246 ha |
| THLB | 186,466 ha |
| Model blocks | 51,396 |
| Base-case scheduled blocks | 11,165 |
| Base-case harvest target | 506,000 m³/yr |

The base case is near the AAC.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-1383**, **BC-SAW-920**, **BC-PAP-957** |
| Live/dead | No live/dead partition; dead potential reported separately |
| AAC | **500,000 m³/yr** |
| Partitions | None |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | all 10,416 scheduled blocks with geometry |
| Transport | three-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-SAW-1383` | 153,200 |
| `BC-SAW-920` | 106,600 |
| `BC-PAP-957` | 240,200 |
| **Total** | **500,000** |

## Constraint register

`docs/TSA01_CONSTRAINTS.md` and
`runtime/industrial/tsa01_setup/constraint_register.json` record the Arrow
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 14 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 5 | AAC, three mills, 10-year plan, native TSR ages, multi-mill route |
| Deferred spatial layers | 7 | adjacency, watersheds, VQO, old/mature seral, UWR/caribou/grizzly, WTP, riparian/ESA |
| Deferred aspatial constraints | 3 | NRL 35,449 m³/yr, dead potential, mixed deciduous |
| Not modelled | 1 | steep-slope partition (not established) |

The deferred layers are documented, not satisfied. The local dataset contains
the data package, AAC rationale, model universe and THLB; the VQO/OGMA/
riparian/UWR/WTP/watershed layers are not local.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **10,416** |
| Candidate live volume | **51.78M m³** |
| Candidate area | **139,426 ha** |
| Component bridges | **482** |
| Bridge length | **156.9 km** (max 4.16 km) |
| Spur length | **3,579.1 km** |
| Road components | 485 |
| Mills | 3 |

The 482 component bridges are straight-line connectors costed as potential
road, not surveyed bridges. Route costs are indicative.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 10,416 |
| Options / transport arcs | 10,416 / 31,248 |
| Sawlog production | **5,000,000 m³** |
| Annual live | **500,000 m³/yr** |
| `BC-SAW-1383` | 1,532,000 m³ total |
| `BC-SAW-920` | 1,066,000 m³ total |
| `BC-PAP-957` | 2,402,000 m³ total |
| Objective | **102,795,541 CAD** |
| Termination | **optimal** |
| Solve time | 5.9 s |
| Build time | 75.9 s |

Destination totals over 10 years match the targets exactly. Annual total live
ranges **475,000–525,000 m³** (95–105% of AAC); eight of ten years are exactly
500,000 m³.

## Caveats

- The 10,416-block pool is the full scheduled block set, but the model is not
  a spatial harvest schedule.
- The route graph has 485 components; the 482 component bridges are
  indicative.
- Adjacency, watersheds, VQO, old/mature seral, UWR/caribou/grizzly, WTP, and
  riparian/ESA constraints are **deferred**, not satisfied.
- NRL (35,449 m³/yr), dead potential, and mixed deciduous are not applied.
- The plan uses one sawlog product; species and grade mix are aggregated.

## Evidence

- `runtime/industrial/tsa01_setup/verification.json`
- `runtime/industrial/tsa01_setup/constraint_register.json`
- `data/tsr_reference/tsa-01/01tsdp16.pdf`
- `data/tsr_reference/tsa-01/arrow_tsa_rationale_2017.pdf`
- `scenarios/industrial/tsa01_tactical/route_summary.json`
- `tsa-instances-consistent/tsa-01/ws4/build/tsa01_tactical/summary.json`

## Next steps

1. Fetch the deferred spatial payloads and apply the constraints.
2. Add NRL, dead potential, and mixed deciduous to a full NDY/strategic run.
3. Start the next available TSA using the same runbook.
