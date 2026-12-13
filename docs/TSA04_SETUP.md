# TSA 04 setup — Cassiar

Status: **10-year tactical plan complete for the current 119,791 m³/yr Iskut-block AAC**. The Dease-Liard and Atlin supply blocks are deferred. The plan is a volume/route screen, not a spatial harvest schedule.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 04 — Cassiar |
| Region | North |
| Current AAC | **119,791 m³/yr** (2020) |
| 2002 TSA AAC | 305,000 m³/yr |
| Iskut / Dease-Liard / Atlin | 120,000 / 150,000 / 32,000 m³/yr |
| Effective date | 2020-02-01 |
| TSA area | 13,131,880 ha |
| AFLB | 2,504,089 ha |
| THLB | 207,581 ha |
| Model blocks | 106,033 |
| Base-case scheduled blocks | 2,400 |
| Base-case harvest target | 119,791 m³/yr |

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-1437** (Kitwanga), **BC-SAW-987** (Terrace) |
| Live/dead | No live/dead partition; dead potential separate |
| AAC | **119,791 m³/yr** (Iskut block) |
| Supply blocks | Dease-Liard and Atlin deferred |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | all 2,394 scheduled blocks with geometry |
| Transport | two-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-SAW-1437` | 49,297 |
| `BC-SAW-987` | 70,494 |
| **Total** | **119,791** |

## Constraint register

`docs/TSA04_CONSTRAINTS.md` and
`runtime/industrial/tsa04_setup/constraint_register.json` record the Cassiar
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 13 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 5 | Iskut AAC, two mills, 10-year plan, native TSR ages, multi-mill route |
| Deferred spatial layers | 7 | supply-block partitions, pulp priority, VQO, seral, patch size, watersheds/grizzly, riparian/WTR/OGMA |
| Deferred aspatial constraints | 3 | NRL 41,546 m³/yr, dead potential, deciduous |
| Not modelled | 1 | sawlog/pulp harvest priority |

The deferred layers are documented, not satisfied. The local dataset contains
the data package, model universe and THLB; the VQO/OGMA/riparian/UWR/WTR/
watershed/stand-quality/supply-block layers are not local.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **2,394** |
| Candidate live volume | **15.29M m³** |
| Candidate area | **110,756 ha** |
| Component bridges | **115** |
| Bridge length | **57.1 km** (max 3.67 km) |
| Spur length | **7,575.2 km** |
| Road components | 118 |
| Mills | 2 |

The 7,575 km of spurs reflects the remote, low-density block pattern. The 115
component bridges are straight-line connectors costed as potential road, not
surveyed bridges; route costs are indicative.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 2,394 |
| Options / transport arcs | 2,394 / 4,788 |
| Sawlog production | **1,197,910 m³** |
| Annual live | **119,791 m³/yr** (exact every year) |
| `BC-SAW-1437` | 492,970 m³ total |
| `BC-SAW-987` | 704,940 m³ total |
| Objective | **68,666,874 CAD** |
| Termination | **optimal** |
| Solve time | 1.1 s |
| Build time | 3.7 s |

Destination totals over 10 years match the targets exactly.

## Caveats

- The plan covers the **Iskut-block AAC only**. Dease-Liard and Atlin are not
  modelled.
- The 2,394-block pool is the full scheduled block set, but the model is not a
  spatial harvest schedule.
- Pulp-quality classification and the sawlog/pulp priority are deferred.
- VQO, seral, patch size, watersheds/grizzly, riparian/WTR/OGMA are
  **deferred**, not satisfied.
- NRL (41,546 m³/yr), dead potential, and deciduous are not applied.
- The plan uses one sawlog product; species and grade mix are aggregated.

## Evidence

- `runtime/industrial/tsa04_setup/verification.json`
- `runtime/industrial/tsa04_setup/constraint_register.json`
- `data/tsr_reference/tsa-04/04tsdp13.pdf`
- `scenarios/industrial/tsa04_tactical/route_summary.json`
- `tsa-instances-consistent/tsa-04/ws4/build/tsa04_tactical/summary.json`

## Next steps

1. Resolve Iskut/Dease-Liard/Atlin supply-block membership and model the
   remaining blocks if apportioned.
2. Assign pulp-quality classes and apply the sawlog/pulp priority.
3. Fetch the deferred spatial payloads and apply the constraints.
4. Add NRL and dead potential to a full NDY/strategic run.
5. Start the next available TSA using the same runbook.
