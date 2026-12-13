# TSA 10 setup — Kalum

Status: **10-year tactical plan complete**. The 2009 data package, 2011 AAC
rationale, 2018 Part 13 reduction rationale, and 2023 order are local. Note: the
bundle's TSA 10 is **Kalum**, not Arrow Lakes; the previous next-step label was
wrong.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 10 — Kalum |
| Region | North |
| AAC from 2018-06-12 | **329,024 m³/yr** |
| 2011 TSR AAC | 424,000 m³/yr |
| 2018 Part 13 reduction | 94,976 m³/yr |
| Effective date | 2018-06-12 |
| TSA area | 1,760,035 ha |
| TSR core area | 522,700 ha |
| AFLB | 158,318 ha |
| THLB | 80,820 ha |
| Model blocks | 11,735 |
| Base-case scheduled blocks | 6,362 |
| Base-case harvest profile | 436,884 / 393,196 / 353,876 / 421,226 m³/yr over 20 periods |

The 2018 reduction is a temporary Part 13 order for the Kitsumkalum-Kitselas
Designated Area No. 1, not a new TSR land base.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-987** (Terrace), **BC-SAW-1437** (Kitwanga), **BC-SAW-1736** (Terrace) |
| Live/dead | No live/dead partition; dead potential about 3.2% of harvested volume, embedded in the AAC |
| AAC | **329,024 m³/yr** |
| Partitions | None |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | 5,887 of 6,362 scheduled blocks with positive live volume |
| Transport | three-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-SAW-987` | 191,355 |
| `BC-SAW-1437` | 133,815 |
| `BC-SAW-1736` | 3,854 |
| **Total** | **329,024** |

## Constraint register

`docs/TSA10_CONSTRAINTS.md` and
`runtime/industrial/tsa10_setup/constraint_register.json` record the Kalum
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 13 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 5 | AAC, three mills, 10-year plan, native TSR ages/utilization, multi-mill route |
| Deferred spatial layers | 7 | VQO, patch size/adjacency, community watersheds, grizzly mid-seral, seral distribution, designated area, riparian/WTR/UWR/WHA |
| Deferred aspatial constraints | 2 | NRL, dead potential/log grade |
| Not modelled | 3 | sawlog/pulplog partition, harvest sequence, proposed grizzly WHAs |

The deferred layers are documented, not satisfied. The local dataset contains
the data package, rationales, model universe and THLB; the VQO/patch-size/
watershed/grizzly/seral/designated-area/riparian/WHA layers are not local.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **5,887** |
| Candidate live volume | **27.56M m³** |
| Candidate area | **70,779 ha** |
| Component bridges | **289** |
| Bridge length | **102.3 km** (max 14.14 km) |
| Spur length | **3,535.9 km** |
| Road components | 292 |
| Mills | 3 |

The maximum single component bridge is **14.14 km**, a severe straight-line
connector; route costs are indicative. Transport is 27% of the objective.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 5,887 |
| Options / transport arcs | 5,887 / 17,661 |
| Sawlog production | **3,290,240 m³** |
| Annual live | **329,024 m³/yr** (exact every year) |
| `BC-SAW-987` | 1,913,550 m³ total |
| `BC-SAW-1437` | 1,338,150 m³ total |
| `BC-SAW-1736` | 38,540 m³ total |
| Objective | **76,472,302 CAD** |
| Termination | **optimal** |
| Solve time | 3.2 s |
| Build time | 25.0 s |

Mill consumption and destination totals match the targets exactly every year.
Fleet capacity was set to the AAC rather than AAC × 1.05; this eliminated mill
inventory carryover and forced the exact annual harvest. With the looser
capacity the model carried about 16,451 m³ at BC-SAW-1437 and annual harvest
ranged 93.3–105.0% of AAC.

## Caveats

- The 5,887-block pool excludes **475 scheduled blocks with zero live volume** at
  current age.
- The **Kitsumkalum-Kitselas Designated Area No. 1 boundary is not local**, so the
  plan cannot verify that every selected block lies outside the suspended area.
- The NRL table is internally inconsistent: components sum to 17,200 m³/yr in the
  first period, while the published total range is 14,800–894,200 m³/yr.
- The maximum component bridge is 14.14 km; the 289 bridges are straight-line
  connectors, not surveyed roads.
- The 3,854 m³/yr allocation to `BC-SAW-1736` is small and should be confirmed.
- VQO, patch size/adjacency, community watersheds, grizzly mid-seral, seral
  distribution, and riparian/WTR/UWR/WHA verification are **deferred**, not
  satisfied.
- NRL and dead potential/log grade are not applied.
- The sawlog/pulplog partition, harvest sequence, and proposed grizzly WHAs are
  **not modelled**.
- The plan uses one sawlog product; species and grade mix are aggregated.

## Evidence

- `runtime/industrial/tsa10_setup/verification.json`
- `runtime/industrial/tsa10_setup/constraint_register.json`
- `data/tsr_reference/tsa-10/10ts09dp.pdf`
- `data/tsr_reference/tsa-10/10ts11ra.pdf`
- `data/tsr_reference/tsa-10/designated_area_rationale.pdf`
- `data/tsr_reference/tsa-10/10ts_part_13_2023.pdf`
- `scenarios/industrial/tsa10_tactical/route_summary.json`
- `tsa-instances-consistent/tsa-10/ws4/build/tsa10_tactical/summary.json`

## Next steps

1. Fetch the TSA 10 VQO/patch-size/watershed/grizzly/seral/riparian/WTR/UWR/WHA
   payloads and apply the deferred constraints.
2. Fetch the Kitsumkalum-Kitselas designated-area boundary and verify spatial
   exclusion.
3. Add the first-period NRL (17,200 m³/yr component sum) and dead potential to a
   full NDY/strategic run.
4. Confirm the mill set and the small `BC-SAW-1736` allocation.
5. Start the next available TSA using the same runbook.
