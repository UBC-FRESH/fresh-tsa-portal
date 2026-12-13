# TSA 02 setup — Boundary

Status: **10-year tactical plan complete**. The 2011 data package was used; the
plan is a volume/route screen, not a spatial harvest schedule.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 02 — Boundary |
| Region | South |
| AAC | **619,746 m³/yr** |
| Effective date | 2018-03-14 |
| TSA area | 659,000 ha |
| AFLB | 406,433 ha |
| THLB | 272,286 ha |
| Model blocks | 72,190 |
| Base-case scheduled blocks | 20,273 |
| Base-case harvest target | 619,746 m³/yr |

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-1383**, **BC-SAW-1287**, **BC-PAP-679** |
| Live/dead | No live/dead partition; dead potential reported separately |
| AAC | **619,746 m³/yr** |
| Partitions | None |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | all 18,056 scheduled blocks with geometry |
| Transport | three-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-SAW-1383` | 253,161 |
| `BC-SAW-1287` | 200,418 |
| `BC-PAP-679` | 166,167 |
| **Total** | **619,746** |

## Constraint register

`docs/TSA02_CONSTRAINTS.md` and
`runtime/industrial/tsa02_setup/constraint_register.json` record the Boundary
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 14 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 5 | AAC, three mills, 10-year plan, native TSR ages, multi-mill route |
| Deferred spatial layers | 7 | adjacency, community watersheds, VQO, old/mature seral, UWR/grizzly, WTP, riparian/ESA |
| Deferred aspatial constraints | 3 | NRL 29,572 m³/yr, dead potential, mixed deciduous |
| Not modelled | 1 | grizzly bear GWM |

The deferred layers are documented, not satisfied. The local dataset contains
the data package, model universe and THLB; the VQO/OGMA/riparian/UWR/WTP/
watershed layers are not local.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **18,056** |
| Candidate live volume | **31.44M m³** |
| Candidate area | **169,490 ha** |
| Component bridges | **626** |
| Bridge length | **114.8 km** (max 2.99 km) |
| Spur length | **10,719.8 km** |
| Road components | 629 |
| Mills | 3 |

The 626 component bridges are straight-line connectors costed as potential
road, not surveyed bridges. Route costs are indicative.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 18,056 |
| Options / transport arcs | 18,056 / 54,168 |
| Sawlog production | **6,197,460 m³** |
| Annual live | **619,746 m³/yr** (exact every year) |
| `BC-SAW-1383` | 2,531,610 m³ total |
| `BC-SAW-1287` | 2,004,180 m³ total |
| `BC-PAP-679` | 1,661,670 m³ total |
| Objective | **153,685,800 CAD** |
| Termination | **optimal** |
| Solve time | 11.6 s |
| Build time | 220.8 s |

Destination totals over 10 years match the targets exactly.

## Caveats

- The 18,056-block pool is the full scheduled block set, but the model is not
  a spatial harvest schedule.
- The route graph has 629 components; the 626 component bridges are
  indicative.
- Adjacency, community watersheds, VQO, old/mature seral, UWR/grizzly, WTP,
  and riparian/ESA constraints are **deferred**, not satisfied.
- NRL (29,572 m³/yr), dead potential, and mixed deciduous are not applied.
- The plan uses one sawlog product; species and grade mix are aggregated.

## Evidence

- `runtime/industrial/tsa02_setup/verification.json`
- `runtime/industrial/tsa02_setup/constraint_register.json`
- `data/tsr_reference/tsa-02/02ts11dp.pdf`
- `scenarios/industrial/tsa02_tactical/route_summary.json`
- `tsa-instances-consistent/tsa-02/ws4/build/tsa02_tactical/summary.json`

## Next steps

1. Fetch the deferred spatial payloads and apply the constraints.
2. Add NRL, dead potential, and mixed deciduous to a full NDY/strategic run.
3. Start the next available TSA using the same runbook.
